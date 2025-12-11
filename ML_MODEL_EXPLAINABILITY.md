# ML Model Explainability Guide

## Overview

ClaimSense AI uses two machine learning models to assess claims risk:
1. **Fraud Risk Model** - Predicts likelihood of fraudulent activity (0-100%)
2. **Litigation Probability Model** - Predicts likelihood of legal action (0-100%)

Both models are Gradient Boosting Regressors trained on 500 synthetic claims with SHAP (SHapley Additive exPlanations) for interpretability.

---

## Understanding Model Output

When viewing Claim Analytics, each ML prediction shows:

```
Fraud Risk: 20.6%

• ML Model (Medium confidence, MAE: 8.2%)
• Time to Report: 2.0 (importance: 4.6)
• Prior Claims History: 0.0 (importance: 3.1)
• Claim Value: 20000.0 (importance: 2.2)
• Policy Age: 24.0 (importance: 1.9)
• Documentation Completeness: 7.0 (importance: 1.4)
```

---

## Model Metrics Explained

### 1. Model Confidence Level

**What it means:**
- Indicates overall reliability of the model based on training performance
- Derived from R² (coefficient of determination) score on test data

**Confidence Levels:**
- **High**: R² > 0.7 → Model explains >70% of variance in predictions
- **Medium**: R² 0.5-0.7 → Model explains 50-70% of variance
- **Low**: R² < 0.5 → Model explains <50% of variance

**Current Models:**
- Fraud Risk: R² = 0.548 → **Medium confidence**
- Litigation Probability: R² = 0.649 → **Medium confidence**

**Interpretation:**
- Medium confidence means the models are reasonably reliable but not perfect
- Predictions should be used as decision support, not sole determinants
- Consider human judgment alongside model predictions

---

### 2. MAE (Mean Absolute Error)

**What it means:**
- Average prediction error in percentage points
- Measures how far off predictions typically are from actual values

**Current Models:**
- Fraud Risk: MAE = 8.2%
- Litigation Probability: MAE = 8.3%

**Interpretation:**

If the model predicts **25% fraud risk**, the true risk is likely between:
- Lower bound: 25% - 8.2% = **16.8%**
- Upper bound: 25% + 8.2% = **33.2%**

**Rule of Thumb:**
- MAE < 5%: Excellent accuracy
- MAE 5-10%: Good accuracy (our models are here)
- MAE 10-15%: Moderate accuracy
- MAE > 15%: Poor accuracy

---

## Feature Importance Explained

### What You See

Each prediction shows top contributing features in this format:

```
Feature Name: Current Value (importance: SHAP value)
```

**Example:**
```
Time to Report: 2.0 (importance: 4.6)
```

### Breaking It Down

#### **Feature Name**
- The claim characteristic being evaluated
- Examples: Time to Report, Prior Claims, Attorney Involvement

#### **Current Value**
- The **actual value** for this specific claim
- Can be numeric (2.0 days) or categorical (Yes/No)

#### **Importance (SHAP Value)**
- Measures average impact on predictions across all claims
- Higher number = more influential in determining risk
- Represents approximate percentage point contribution to risk score

---

## SHAP Importance Deep Dive

### What is SHAP?

SHAP (SHapley Additive exPlanations) uses game theory to fairly distribute prediction "credit" among features.

### How to Interpret SHAP Values

**High SHAP Importance (>5.0)**
- Feature is a major driver of risk predictions
- Small changes in this feature significantly impact scores
- Examples: Attorney Involvement (8.4), Time to Report (4.6)

**Medium SHAP Importance (2.0-5.0)**
- Feature has moderate influence on predictions
- Changes affect scores but less dramatically
- Examples: Prior Claims (3.1), Claim Value (2.2)

**Low SHAP Importance (<2.0)**
- Feature has minor influence on predictions
- Changes have small impact on overall scores
- Still included as part of comprehensive assessment

### Feature Interaction

SHAP values show **average** importance. In specific claims:
- Multiple moderate features can combine for high impact
- Context matters: $50K claim with 0 prior claims differs from $50K with 3 prior claims
- Model considers all features together, not in isolation

---

## Fraud Risk Model

### Top Features (by SHAP importance)

| Feature | SHAP Importance | What It Measures |
|---------|-----------------|------------------|
| Time to Report | 4.64 | Days between incident and report |
| Prior Claims | 3.13 | Number of previous claims filed |
| Claim Value | 2.23 | Dollar amount of claim |
| Policy Age | 1.89 | Months since policy started |
| Documentation Completeness | 1.35 | Quality/completeness of evidence |
| Evidence Quality | 1.17 | Reliability of supporting evidence |
| Witness Count | 0.91 | Number of witnesses present |
| Claim Complexity | 0.88 | Overall complexity level |

### Fraud Risk Interpretation Examples

**Low Risk (0-30%)**
```
Fraud Risk: 15%
• Time to Report: 1.0 days (reported immediately)
• Prior Claims: 0 (clean history)
• Evidence Quality: 9/10 (strong documentation)
```
→ **Interpretation:** Quick reporting, no history, strong evidence = low fraud risk

**High Risk (60-100%)**
```
Fraud Risk: 75%
• Time to Report: 15.0 days (delayed reporting)
• Prior Claims: 4 (frequent claimant)
• Evidence Quality: 2/10 (poor documentation)
```
→ **Interpretation:** Delayed reporting, multiple claims, weak evidence = high fraud risk

---

## Litigation Probability Model

### Top Features (by SHAP importance)

| Feature | SHAP Importance | What It Measures |
|---------|-----------------|------------------|
| Attorney Involved | 8.36 | Whether claimant has legal representation |
| Liability Clarity | 5.15 | How clear fault/liability is (0-10 scale) |
| Multiple Parties | 4.39 | Whether multiple parties are involved |
| Coverage Disputed | 3.95 | Whether coverage is under dispute |
| Claim Value | 2.38 | Dollar amount of claim |
| Witness Count | 1.02 | Number of witnesses |
| Policy Age | 0.99 | Months since policy started |
| Evidence Quality | 0.96 | Quality of supporting evidence |

### Litigation Probability Interpretation Examples

**Low Probability (0-30%)**
```
Litigation Probability: 10%
• Attorney Involved: No
• Liability Clarity: 9/10 (very clear)
• Coverage Disputed: No
```
→ **Interpretation:** No attorney, clear liability, no disputes = low litigation risk

**High Probability (60-100%)**
```
Litigation Probability: 85%
• Attorney Involved: Yes (strongly increases risk)
• Liability Clarity: 2/10 (disputed fault)
• Coverage Disputed: Yes
• Multiple Parties: Yes
```
→ **Interpretation:** Attorney involved, disputed liability, coverage issues = high litigation risk

---

## Using ML Predictions Effectively

### Best Practices

1. **Combine with Human Judgment**
   - Models provide quantitative risk assessment
   - Human adjusters add contextual understanding
   - Use predictions as one input in decision-making

2. **Consider Confidence Intervals**
   - Remember the MAE (±8%)
   - Don't treat predictions as exact percentages
   - Think in ranges: 20% ± 8% = 12-28% risk range

3. **Review Top Features**
   - Examine why model predicted a certain level
   - Verify feature values are accurate
   - Question predictions that seem inconsistent with facts

4. **Monitor Thresholds**
   - **Fraud Risk >50%**: Recommend SIU referral
   - **Litigation Probability >60%**: Consider legal counsel early
   - Adjust thresholds based on your organization's risk tolerance

### Red Flags to Investigate

**High Fraud Risk (>60%) - Investigate:**
- Delayed reporting (>7 days)
- Multiple prior claims in short period
- Inconsistent statements
- Poor documentation quality
- High claim value on new policy

**High Litigation Probability (>70%) - Prepare for:**
- Attorney already involved
- Disputed liability or coverage
- Multiple parties with conflicting accounts
- Severe injuries
- High claim values

---

## Model Limitations

### What the Models DON'T Know

The models use **default values** for features not extractable from claim data:

- **Time to Report**: Defaults to 2.0 days (models assume typical reporting)
- **Prior Claims**: Defaults to 0 (no historical data integrated yet)
- **Witness Count**: Defaults to 1
- **Policy Age**: Defaults to 24 months
- **Attorney Involvement**: Defaults to No

**Implication:** Predictions may be less accurate when actual values differ significantly from defaults. Future enhancement would integrate real historical data.

### Model Uncertainties

1. **Training Data**
   - Models trained on 500 synthetic claims
   - Real-world patterns may differ from synthetic patterns
   - Need retraining on production data for optimal accuracy

2. **Feature Completeness**
   - Some relevant fraud indicators not yet captured
   - Social network analysis, external data sources not integrated
   - Medical examination results not included

3. **Temporal Changes**
   - Fraud patterns evolve over time
   - Models need periodic retraining (recommend quarterly)
   - New fraud schemes won't be detected until retraining

---

## Technical Details

### Model Architecture

**Gradient Boosting Regressor**
- Ensemble of 200 decision trees
- Learning rate: 0.05
- Max depth: 5 levels
- Min samples per leaf: 10

### Training Data

- **Dataset Size**: 500 synthetic claims
- **Train/Test Split**: 80/20 (400 train, 100 test)
- **Features**: 17 features for fraud, 18 for litigation
- **Encoding**: One-hot for categorical, ordinal for severity/complexity

### Performance Metrics

**Fraud Risk Model:**
- Test R² = 0.548
- Test MAE = 8.19%
- Test RMSE = 10.92%

**Litigation Probability Model:**
- Test R² = 0.649
- Test MAE = 8.31%
- Test RMSE = 10.84%

### Files and Locations

- **Models**: `backend/ml/models/fraud_risk_model.pkl`, `litigation_probability_model.pkl`
- **Metadata**: `backend/ml/models/*_metadata.json`
- **Training Script**: `backend/ml/train_models.py`
- **Prediction Service**: `backend/ml_predictor.py`
- **API Endpoint**: `POST /ml/predictions`

---

## FAQ

**Q: Why is my fraud risk higher than expected?**
A: Check the top contributing features. Often, delayed reporting or high claim values on new policies trigger higher scores even when other indicators are normal.

**Q: Can I trust a prediction with "Medium confidence"?**
A: Yes, but with caution. Medium confidence (R² ~0.55-0.65) means the model is reasonably accurate but has room for error. Always review the case details yourself.

**Q: What if the feature values shown are wrong?**
A: The model uses default values for data not extracted from claim text. If actual values differ significantly (e.g., claim was reported 14 days later, not 2 days), the prediction may be inaccurate. Future versions will integrate more data sources.

**Q: How often should models be retrained?**
A: Recommend retraining quarterly on real production claims data to capture evolving fraud patterns and improve accuracy.

**Q: Can I adjust the importance weights?**
A: No, SHAP importance values are calculated from the trained model and reflect actual patterns in training data. To change them, you'd need to retrain the model with different data or features.

---

## Support and Updates

For questions about ML model predictions or to report unexpected behavior:
1. Review this explainability guide
2. Check the feature values and verify they match the claim facts
3. Consult with data science team for unusual patterns
4. Document cases where predictions seem significantly off for model improvement

**Model Version**: 1.0 (December 2024)
**Next Scheduled Retrain**: TBD based on production data availability
