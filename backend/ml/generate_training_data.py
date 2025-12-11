"""
Generate synthetic training data for ML models.
Creates 500 realistic claim records for Fraud Risk and Litigation Probability models.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_claim_data(n_claims=500):
    """Generate synthetic claim data with realistic patterns"""

    claims = []

    loss_types = ['Auto Accident', 'Property Damage', 'Water Damage', 'Fire', 'Theft', 'Liability']
    severity_levels = ['Low', 'Medium', 'High']
    complexity_levels = ['Low', 'Medium', 'High']

    for i in range(n_claims):
        # Basic claim characteristics
        loss_type = random.choice(loss_types)
        severity = random.choice(severity_levels)
        complexity = random.choice(complexity_levels)

        # Claim value (influenced by severity)
        base_value = {'Low': 5000, 'Medium': 20000, 'High': 60000}[severity]
        claim_value = base_value + np.random.normal(0, base_value * 0.3)
        claim_value = max(1000, claim_value)  # Min $1k

        # Time to report (days) - fraud indicator
        # Fraudulent claims often reported later
        avg_days = 2 if random.random() > 0.3 else 15  # 70% report quickly
        time_to_report = max(0, np.random.exponential(avg_days))

        # Evidence quality (0-10 scale)
        evidence_quality = np.random.beta(7, 3) * 10  # Skewed toward good evidence

        # Prior claims count (fraud indicator)
        # Most people have 0-1 prior claims
        if random.random() < 0.8:
            prior_claims = np.random.poisson(0.5)
        else:
            prior_claims = np.random.poisson(3)  # Some frequent claimants

        # Injury severity (0-10 scale, 0 = no injury)
        injury_prob = {'Auto Accident': 0.6, 'Liability': 0.4}.get(loss_type, 0.1)
        has_injury = random.random() < injury_prob
        injury_severity = np.random.beta(2, 5) * 10 if has_injury else 0

        # Multiple parties involved
        multiple_parties = random.random() < 0.3  # 30% have multiple parties

        # Witness count
        if multiple_parties or loss_type in ['Auto Accident', 'Liability']:
            witness_count = np.random.poisson(2)
        else:
            witness_count = np.random.poisson(0.5)

        # Documentation completeness (0-10 scale)
        doc_completeness = np.random.beta(6, 3) * 10

        # Attorney involved
        attorney_involved = random.random() < (0.05 if severity == 'Low' else 0.2 if severity == 'Medium' else 0.4)

        # Coverage disputed
        coverage_disputed = random.random() < 0.15  # 15% have coverage disputes

        # Liability clarity (0-10 scale, higher = clearer)
        if loss_type in ['Theft', 'Fire']:
            liability_clarity = np.random.beta(7, 2) * 10  # Usually clear
        else:
            liability_clarity = np.random.beta(4, 4) * 10  # More mixed

        # Policy age (months)
        policy_age = np.random.exponential(36)  # Avg 3 years

        # FRAUD RISK TARGET
        # Generate fraud risk based on suspicious patterns
        fraud_score = 0.0

        # High claim value relative to policy age
        if claim_value > 50000 and policy_age < 6:
            fraud_score += 30

        # Late reporting
        if time_to_report > 10:
            fraud_score += 20

        # Multiple prior claims
        if prior_claims > 3:
            fraud_score += 25

        # Poor evidence quality
        if evidence_quality < 4:
            fraud_score += 15

        # Few witnesses despite complex claim
        if complexity == 'High' and witness_count == 0:
            fraud_score += 10

        # Poor documentation
        if doc_completeness < 5:
            fraud_score += 10

        # Add noise and cap at 100
        fraud_risk = min(100, max(0, fraud_score + np.random.normal(0, 10)))

        # LITIGATION PROBABILITY TARGET
        # Generate litigation probability based on conflict indicators
        litigation_score = 0.0

        # High severity injuries
        if injury_severity > 7:
            litigation_score += 35

        # Attorney involved
        if attorney_involved:
            litigation_score += 30

        # Coverage disputed
        if coverage_disputed:
            litigation_score += 25

        # Unclear liability
        if liability_clarity < 4:
            litigation_score += 20

        # Multiple parties
        if multiple_parties:
            litigation_score += 15

        # High claim value
        if claim_value > 50000:
            litigation_score += 10

        # Add noise and cap at 100
        litigation_probability = min(100, max(0, litigation_score + np.random.normal(0, 12)))

        # Build claim record
        claim = {
            'claim_id': f'CLM-{i+1:05d}',
            'loss_type': loss_type,
            'severity': severity,
            'complexity': complexity,
            'claim_value': round(claim_value, 2),
            'time_to_report': round(time_to_report, 1),
            'evidence_quality': round(evidence_quality, 1),
            'prior_claims': int(prior_claims),
            'injury_severity': round(injury_severity, 1),
            'multiple_parties': int(multiple_parties),
            'witness_count': int(witness_count),
            'doc_completeness': round(doc_completeness, 1),
            'attorney_involved': int(attorney_involved),
            'coverage_disputed': int(coverage_disputed),
            'liability_clarity': round(liability_clarity, 1),
            'policy_age_months': round(policy_age, 1),
            'fraud_risk': round(fraud_risk, 1),
            'litigation_probability': round(litigation_probability, 1)
        }

        claims.append(claim)

    return pd.DataFrame(claims)


def main():
    """Generate and save training data"""
    print("Generating 500 synthetic claim records...")
    df = generate_claim_data(500)

    print(f"\nDataset shape: {df.shape}")
    print(f"\nDataset info:")
    print(df.info())

    print(f"\nTarget variable distributions:")
    print(f"Fraud Risk - Mean: {df['fraud_risk'].mean():.1f}, Std: {df['fraud_risk'].std():.1f}")
    print(f"Litigation Probability - Mean: {df['litigation_probability'].mean():.1f}, Std: {df['litigation_probability'].std():.1f}")

    # Save to CSV
    output_path = 'ml/data/claims_training_data.csv'
    df.to_csv(output_path, index=False)
    print(f"\n✓ Training data saved to: {output_path}")

    # Display sample
    print(f"\nSample records:")
    print(df.head(3))


if __name__ == '__main__':
    main()
