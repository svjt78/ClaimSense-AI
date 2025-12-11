"""
Train both Fraud Risk and Litigation Probability models using Gradient Boosting.
Includes SHAP explainability for model interpretability.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import pickle
import shap
import json

def encode_features(df, feature_cols):
    """Encode categorical features"""
    df = df[feature_cols].copy()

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


def train_model(target_name, feature_cols):
    """Train a Gradient Boosting model for the given target"""

    print("=" * 70)
    print(f"{target_name.upper().replace('_', ' ')} MODEL - TRAINING")
    print("=" * 70)

    # Load data
    print("\n1. Loading training data...")
    df = pd.read_csv('ml/data/claims_training_data.csv')
    print(f"   Loaded {len(df)} claims")

    # Encode features
    print("\n2. Encoding features...")
    X = encode_features(df, feature_cols)
    y = df[target_name]
    feature_names = list(X.columns)
    print(f"   Total features: {len(feature_names)}")

    # Train/test split
    print("\n3. Splitting data (80/20 train/test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"   Train: {len(X_train)} | Test: {len(X_test)}")

    # Train Gradient Boosting model
    print("\n4. Training Gradient Boosting model...")
    model = GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=5,
        min_samples_split=20,
        min_samples_leaf=10,
        subsample=0.8,
        random_state=42,
        verbose=0
    )

    model.fit(X_train, y_train)
    print(f"   ✓ Model trained with {model.n_estimators} trees")

    # Evaluate model
    print("\n5. Evaluating model performance...")
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)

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
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\n   Top 10 Most Important Features:")
    for idx, row in importance_df.head(10).iterrows():
        print(f"   {row['feature']:30s}: {row['importance']:.4f}")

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
        print(f"   {row['feature']:30s}: {row['mean_shap_value']:.4f}")

    # Save model
    print("\n8. Saving model and metadata...")
    model_path = f'ml/models/{target_name}_model.pkl'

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
        }
    }

    with open(model_path, 'wb') as f:
        pickle.dump(model_package, f)

    print(f"   ✓ Model saved to: {model_path}")

    # Save metadata as JSON
    metadata = {
        'model_type': 'Gradient Boosting Regressor',
        'target': target_name,
        'n_features': len(feature_names),
        'n_train_samples': len(X_train),
        'n_test_samples': len(X_test),
        'metrics': model_package['metrics'],
        'top_features': shap_importance.head(10).to_dict('records')
    }

    with open(f'ml/models/{target_name}_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"   ✓ Metadata saved to: ml/models/{target_name}_metadata.json")

    print("\n" + "=" * 70)
    print(f"{target_name.upper().replace('_', ' ')} MODEL TRAINING COMPLETE!")
    print("=" * 70)

    return model_package


def main():
    """Train both models"""

    # Fraud Risk Model
    fraud_features = [
        'claim_value', 'time_to_report', 'evidence_quality', 'prior_claims',
        'injury_severity', 'multiple_parties', 'witness_count', 'doc_completeness',
        'policy_age_months', 'severity', 'complexity', 'loss_type'
    ]
    fraud_model = train_model('fraud_risk', fraud_features)

    print("\n\n")

    # Litigation Probability Model
    litigation_features = [
        'claim_value', 'injury_severity', 'attorney_involved', 'coverage_disputed',
        'liability_clarity', 'multiple_parties', 'evidence_quality', 'witness_count',
        'prior_claims', 'policy_age_months', 'severity', 'complexity', 'loss_type'
    ]
    litigation_model = train_model('litigation_probability', litigation_features)

    print("\n\n" + "=" * 70)
    print("ALL MODELS TRAINED SUCCESSFULLY!")
    print("=" * 70)
    print(f"\nFraud Risk Model Test MAE: {fraud_model['metrics']['test_mae']:.2f}")
    print(f"Litigation Probability Model Test MAE: {litigation_model['metrics']['test_mae']:.2f}")


if __name__ == '__main__':
    main()
