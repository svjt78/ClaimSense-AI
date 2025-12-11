"""
ML Prediction Service for Fraud Risk and Litigation Probability.
Loads pre-trained models and provides predictions with explainability.
"""

import pickle
import pandas as pd
import numpy as np
from typing import Dict, List
import os

class MLPredictor:
    """Service for ML model predictions with explainability"""

    def __init__(self):
        """Load pre-trained models"""
        self.fraud_model_package = None
        self.litigation_model_package = None
        self.load_models()

    def load_models(self):
        """Load pickled models"""
        try:
            fraud_path = 'ml/models/fraud_risk_model.pkl'
            litigation_path = 'ml/models/litigation_probability_model.pkl'

            if os.path.exists(fraud_path):
                with open(fraud_path, 'rb') as f:
                    self.fraud_model_package = pickle.load(f)
                print("[MLPredictor] Fraud Risk model loaded successfully")
            else:
                print(f"[MLPredictor] Warning: Fraud model not found at {fraud_path}")

            if os.path.exists(litigation_path):
                with open(litigation_path, 'rb') as f:
                    self.litigation_model_package = pickle.load(f)
                print("[MLPredictor] Litigation Probability model loaded successfully")
            else:
                print(f"[MLPredictor] Warning: Litigation model not found at {litigation_path}")

        except Exception as e:
            print(f"[MLPredictor] Error loading models: {e}")

    def encode_features(self, df: pd.DataFrame, feature_names: List[str]) -> pd.DataFrame:
        """Encode categorical features to match training data"""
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

        # Ensure all expected columns exist (add missing with 0)
        for col in feature_names:
            if col not in df.columns:
                df[col] = 0

        # Reorder columns to match training
        df = df[feature_names]

        return df

    def extract_claim_features(self, claim_data: Dict, feature_list: List[str]) -> pd.DataFrame:
        """Extract relevant features from claim context for prediction"""

        # Extract from agent outputs
        intake = claim_data.get('intake', {})
        coverage = claim_data.get('coverage', {})
        evidence = claim_data.get('evidence', {})
        triage = claim_data.get('triage', {})

        # Build feature dict
        features = {}

        # Claim value - estimate from severity
        severity = intake.get('structured_claim', {}).get('estimated_severity', 'Medium')
        base_values = {'Low': 8000, 'Medium': 20000, 'High': 50000}
        features['claim_value'] = base_values.get(severity, 20000)

        # Severity and complexity
        features['severity'] = severity
        features['complexity'] = triage.get('complexity', 'Medium')

        # Loss type
        features['loss_type'] = intake.get('structured_claim', {}).get('loss_type', 'Unknown')

        # Fraud-related features
        features['time_to_report'] = 2.0  # Default assumption
        features['evidence_quality'] = min(10, len(evidence.get('key_facts', [])))
        features['prior_claims'] = 0  # Default
        features['witness_count'] = 1  # Default
        features['doc_completeness'] = 7.0  # Default
        features['policy_age_months'] = 24.0  # Default 2 years

        # Injury-related
        has_injury = 'injury' in intake.get('summary', '').lower()
        features['injury_severity'] = 5.0 if has_injury else 0.0

        # Litigation-related
        features['attorney_involved'] = 0  # Default
        features['coverage_disputed'] = 1 if coverage.get('coverage_applicability') == 'Unclear' else 0
        features['liability_clarity'] = 7.0  # Default assumption

        # Multiple parties
        features['multiple_parties'] = 1 if 'multi' in features['loss_type'].lower() else 0

        # Create DataFrame with all features
        df = pd.DataFrame([features])

        # Return all features - encode_features will handle encoding and column ordering
        return df

    def predict_fraud_risk(self, claim_data: Dict) -> Dict:
        """Predict fraud risk with explainability"""

        if not self.fraud_model_package:
            return {'error': 'Fraud model not loaded'}

        try:
            model = self.fraud_model_package['model']
            feature_names = self.fraud_model_package['feature_names']
            top_features = self.fraud_model_package['shap_importance'][:5]

            # Extract and encode features
            X = self.extract_claim_features(claim_data, feature_names)
            X_encoded = self.encode_features(X, feature_names)

            # Predict
            prediction = model.predict(X_encoded)[0]
            prediction = max(0, min(100, prediction))  # Clip to 0-100

            # Build explainability
            explainability = {
                'top_contributing_features': [
                    {
                        'feature': self.format_feature_name(f['feature']),
                        'importance': round(f['mean_shap_value'], 2),
                        'value': self.get_feature_value(X_encoded, f['feature'])
                    }
                    for f in top_features
                ],
                'model_confidence': 'High' if self.fraud_model_package['metrics']['test_r2'] > 0.7 else 'Medium',
                'model_accuracy': f"MAE: {self.fraud_model_package['metrics']['test_mae']:.1f}%"
            }

            return {
                'prediction': round(prediction, 1),
                'explainability': explainability
            }

        except Exception as e:
            return {'error': f'Prediction failed: {str(e)}'}

    def predict_litigation_probability(self, claim_data: Dict) -> Dict:
        """Predict litigation probability with explainability"""

        if not self.litigation_model_package:
            return {'error': 'Litigation model not loaded'}

        try:
            model = self.litigation_model_package['model']
            feature_names = self.litigation_model_package['feature_names']
            top_features = self.litigation_model_package['shap_importance'][:5]

            # Extract and encode features
            X = self.extract_claim_features(claim_data, feature_names)
            X_encoded = self.encode_features(X, feature_names)

            # Predict
            prediction = model.predict(X_encoded)[0]
            prediction = max(0, min(100, prediction))  # Clip to 0-100

            # Build explainability
            explainability = {
                'top_contributing_features': [
                    {
                        'feature': self.format_feature_name(f['feature']),
                        'importance': round(f['mean_shap_value'], 2),
                        'value': self.get_feature_value(X_encoded, f['feature'])
                    }
                    for f in top_features
                ],
                'model_confidence': 'High' if self.litigation_model_package['metrics']['test_r2'] > 0.7 else 'Medium',
                'model_accuracy': f"MAE: {self.litigation_model_package['metrics']['test_mae']:.1f}%"
            }

            return {
                'prediction': round(prediction, 1),
                'explainability': explainability
            }

        except Exception as e:
            return {'error': f'Prediction failed: {str(e)}'}

    def format_feature_name(self, feature: str) -> str:
        """Convert feature name to human-readable format"""
        name_map = {
            'claim_value': 'Claim Value',
            'time_to_report': 'Time to Report',
            'prior_claims': 'Prior Claims History',
            'evidence_quality': 'Evidence Quality',
            'policy_age_months': 'Policy Age',
            'doc_completeness': 'Documentation Completeness',
            'witness_count': 'Number of Witnesses',
            'injury_severity': 'Injury Severity',
            'attorney_involved': 'Attorney Involvement',
            'coverage_disputed': 'Coverage Dispute',
            'liability_clarity': 'Liability Clarity',
            'multiple_parties': 'Multiple Parties Involved',
            'severity_encoded': 'Claim Severity',
            'complexity_encoded': 'Claim Complexity'
        }
        return name_map.get(feature, feature.replace('_', ' ').title())

    def get_feature_value(self, X: pd.DataFrame, feature: str) -> str:
        """Get human-readable feature value"""
        if feature not in X.columns:
            return 'N/A'

        value = X[feature].iloc[0]

        if feature.endswith('_encoded'):
            mapping = {0: 'Low', 1: 'Medium', 2: 'High'}
            return mapping.get(int(value), str(value))
        elif feature in ['attorney_involved', 'coverage_disputed', 'multiple_parties']:
            return 'Yes' if value == 1 else 'No'
        elif 'loss_' in feature:
            return 'Yes' if value == 1 else 'No'
        else:
            return f"{value:.1f}"


# Global instance
ml_predictor = MLPredictor()
