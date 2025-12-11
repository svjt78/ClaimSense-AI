"""
Train Litigation Probability prediction model using LightGBM.
Includes SHAP explainability for model interpretability.
"""

import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import pickle
import shap
import json

# Feature engineering
def encode_features(df):
    """Encode categorical features"""
    df = df.copy()

    # One-hot encode loss_type
    df = pd.get_dummies(df, columns=['loss_type'], prefix='loss')

    # Ordinal encode severity and complexity
    severity_map = {'Low': 0, 'Medium': 1, 'High': 2}
    complexity_map = {'Low': 0, 'Medium': 1, 'High': 2}

    df['severity_encoded'] = df['severity'].map(severity_map)
    df['complexity_encoded'] = df['complexity'].map(complexity_map)

    # Drop original categorical columns
    df = df.drop(['severity', 'complexity'], axis=1)

    return df


def train_litigation_model():
    """Train LightGBM model for litigation probability prediction"""

    print("=" * 60)
    print("LITIGATION PROBABILITY MODEL - TRAINING")
    print("=" * 60)

    # Load data
    print("\n1. Loading training data...")
    df = pd.read_csv('ml/data/claims_training_data.csv')
    print(f"   Loaded {len(df)} claims")

    # Separate features and target
    feature_cols = [
        'claim_value', 'injury_severity', 'attorney_involved', 'coverage_disputed',
        'liability_clarity', 'multiple_parties', 'evidence_quality', 'witness_count',
        'prior_claims', 'policy_age_months', 'severity', 'complexity', 'loss_type'
    ]

    X = df[feature_cols].copy()
    y = df['litigation_probability']

    # Encode categorical features
    print("\n2. Encoding features...")
    X = encode_features(X)
    feature_names = list(X.columns)
    print(f"   Total features: {len(feature_names)}")

    # Train/test split
    print("\n3. Splitting data (80/20 train/test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"   Train: {len(X_train)} | Test: {len(X_test)}")

    # Train LightGBM model
    print("\n4. Training LightGBM model...")
    params = {
        'objective': 'regression',
        'metric': 'mae',
        'boosting_type': 'gbdt',
        'num_leaves': 31,
        'learning_rate': 0.05,
        'feature_fraction': 0.9,
        'bagging_fraction': 0.8,
        'bagging_freq': 5,
        'verbose': -1,
        'random_state': 42
    }

    train_data = lgb.Dataset(X_train, label=y_train)
    val_data = lgb.Dataset(X_test, label=y_test, reference=train_data)

    model = lgb.train(
        params,
        train_data,
        num_boost_round=200,
        valid_sets=[train_data, val_data],
        valid_names=['train', 'valid'],
        callbacks=[lgb.early_stopping(stopping_rounds=20, verbose=False)]
    )

    print(f"   Best iteration: {model.best_iteration}")

    # Evaluate model
    print("\n5. Evaluating model performance...")
    y_pred_train = model.predict(X_train, num_iteration=model.best_iteration)
    y_pred_test = model.predict(X_test, num_iteration=model.best_iteration)

    train_mae = mean_absolute_error(y_train, y_pred_train)
    test_mae = mean_absolute_error(y_test, y_pred_test)
    train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
    test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
    train_r2 = r2_score(y_train, y_pred_train)
    test_r2 = r2_score(y_test, y_pred_test)

    print(f"\n   Train Metrics:")
    print(f"   - MAE:  {train_mae:.2f}")
    print(f"   - RMSE: {train_rmse:.2f}")
    print(f"   - R²:   {train_r2:.3f}")

    print(f"\n   Test Metrics:")
    print(f"   - MAE:  {test_mae:.2f}")
    print(f"   - RMSE: {test_rmse:.2f}")
    print(f"   - R²:   {test_r2:.3f}")

    # Feature importance
    print("\n6. Calculating feature importance...")
    importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': model.feature_importance(importance_type='gain')
    }).sort_values('importance', ascending=False)

    print("\n   Top 10 Most Important Features:")
    for idx, row in importance_df.head(10).iterrows():
        print(f"   {row['feature']:25s}: {row['importance']:8.0f}")

    # SHAP values
    print("\n7. Computing SHAP values for explainability...")
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test)

    # Get mean absolute SHAP values for global importance
    mean_shap = np.abs(shap_values).mean(axis=0)
    shap_importance = pd.DataFrame({
        'feature': feature_names,
        'mean_shap_value': mean_shap
    }).sort_values('mean_shap_value', ascending=False)

    print("\n   Top 10 Features by SHAP Importance:")
    for idx, row in shap_importance.head(10).iterrows():
        print(f"   {row['feature']:25s}: {row['mean_shap_value']:8.3f}")

    # Save model
    print("\n8. Saving model and metadata...")
    model_path = 'ml/models/litigation_probability_model.pkl'

    model_package = {
        'model': model,
        'feature_names': feature_names,
        'feature_importance': importance_df.to_dict('records'),
        'shap_importance': shap_importance.to_dict('records'),
        'metrics': {
            'train_mae': float(train_mae),
            'test_mae': float(test_mae),
            'train_rmse': float(train_rmse),
            'test_rmse': float(test_rmse),
            'train_r2': float(train_r2),
            'test_r2': float(test_r2)
        },
        'params': params
    }

    with open(model_path, 'wb') as f:
        pickle.dump(model_package, f)

    print(f"   ✓ Model saved to: {model_path}")

    # Save metadata as JSON for easy reference
    metadata = {
        'model_type': 'LightGBM Regressor',
        'target': 'litigation_probability',
        'n_features': len(feature_names),
        'n_train_samples': len(X_train),
        'n_test_samples': len(X_test),
        'metrics': model_package['metrics'],
        'top_features': shap_importance.head(10).to_dict('records')
    }

    with open('ml/models/litigation_probability_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"   ✓ Metadata saved to: ml/models/litigation_probability_metadata.json")

    print("\n" + "=" * 60)
    print("LITIGATION PROBABILITY MODEL TRAINING COMPLETE!")
    print("=" * 60)

    return model_package


if __name__ == '__main__':
    model_package = train_litigation_model()
