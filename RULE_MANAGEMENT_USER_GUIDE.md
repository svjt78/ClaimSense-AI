# Rule Management User Guide

## 📘 Introduction

Welcome to the Configurable Risk Metrics system! This guide will help you create and manage rules that customize how **Settlement Likelihood** and **Customer Satisfaction** metrics are calculated in the Risk Analytics tab.

## 🎯 What Are Configurable Metrics?

Configurable metrics allow you to define business rules that adjust risk scores based on claim characteristics. Unlike ML-powered metrics (Fraud Risk and Litigation Probability), these metrics use static rules that you can customize.

### Available Configurable Metrics

| Metric | Default Score | Description |
|--------|---------------|-------------|
| **Settlement Likelihood** | 75% | Probability that the claim will settle |
| **Customer Satisfaction** | 80% | Expected customer satisfaction level |

### Non-Configurable Metrics (ML-Powered)

- **Fraud Risk** - Uses machine learning models
- **Litigation Probability** - Uses machine learning models

---

## 🚀 Getting Started

### Accessing the Rule Management UI

1. Navigate to the Rules page: `/rules`
2. You'll see the Rule Configuration Dashboard with all configurable metrics

### Understanding the Dashboard

The dashboard shows:
- **Metric Cards**: Display current configuration for each metric
  - Status (Enabled/Disabled)
  - Base Score
  - Number of active rules
  - Valid score range (0-100)
- **Import/Export**: Backup and restore configurations

---

## ✏️ Creating Your First Rule

### Step 1: Select a Metric

1. Click **"Edit Rules"** on the metric you want to configure
2. You'll see the Metric Rule Editor

### Step 2: Configure Base Settings

- **Status Toggle**: Enable or disable the metric
- **Base Score**: Set the starting score (0-100) using the slider

### Step 3: Add a Rule

1. Click **"+ Add Rule"**
2. Fill in the rule details:

#### Rule Name
Give your rule a descriptive name (e.g., "Clear Coverage Boost")

#### Priority
- Lower numbers = higher priority
- Rules execute in priority order (1, 2, 3, ...)

#### Conditions
Define when the rule should apply:

**Available Fields:**
- `intake.structured_claim.estimated_severity` - Low, Medium, High
- `intake.structured_claim.loss_type` - Auto Accident, Fire, etc.
- `triage.complexity` - Low, Medium, High
- `coverage.coverage_applicability` - Applicable, Unclear, Not Applicable
- `evidence.key_facts.length` - Number of key facts
- `evidence.evidence_quality` - Score 0-10

**Operators:**
- `equals (=)` - Exact match
- `not_equals (≠)` - Not equal to
- `greater_than (>)` - Numeric greater than
- `less_than (<)` - Numeric less than
- `greater_than_or_equal (≥)` - Numeric ≥
- `less_than_or_equal (≤)` - Numeric ≤
- `contains` - Text contains substring
- `in_array` - Value is in list

**Logical Operators:**
- `AND` - All conditions must match
- `OR` - At least one condition must match

#### Adjustment
How should the score change when conditions match?

- **Add (+)**: Increase score by X (e.g., +10)
- **Subtract (-)**: Decrease score by X (e.g., -5)
- **Multiply (×)**: Multiply score by X (e.g., ×1.2 = 20% increase)
- **Set (=)**: Set score to absolute value (e.g., =50)
- **Percentage (%)**: Adjust by percentage (e.g., 10% = score × 1.1)

### Step 4: Test Your Rule

Use the **Rule Tester** to verify your rule works correctly:

1. Load a sample claim or paste custom JSON
2. Click **"▶️ Test Rules"**
3. Review the results:
   - Base score
   - Which rules matched
   - Adjustments applied
   - Final score

### Step 5: Save

Click **"Save Changes"** to activate your rule configuration.

---

## 📝 Example Rules

### Example 1: Boost Settlement for Clear Coverage

**Scenario**: Increase Settlement Likelihood when coverage is clearly applicable

```json
{
  "name": "Clear Coverage Boost",
  "priority": 1,
  "conditions": {
    "operator": "AND",
    "criteria": [
      {
        "field": "coverage.coverage_applicability",
        "operator": "equals",
        "value": "Applicable"
      }
    ]
  },
  "adjustment": {
    "type": "add",
    "value": 10
  }
}
```

**Result**: When coverage is "Applicable", Settlement Likelihood increases from 75% to 85%

---

### Example 2: Reduce Satisfaction for High Complexity

**Scenario**: Lower Customer Satisfaction for complex claims

```json
{
  "name": "High Complexity Penalty",
  "priority": 2,
  "conditions": {
    "operator": "AND",
    "criteria": [
      {
        "field": "triage.complexity",
        "operator": "equals",
        "value": "High"
      }
    ]
  },
  "adjustment": {
    "type": "subtract",
    "value": 5
  }
}
```

**Result**: When complexity is "High", Customer Satisfaction decreases from 80% to 75%

---

### Example 3: Multiple Conditions with OR

**Scenario**: Boost Settlement if coverage is good OR evidence is strong

```json
{
  "name": "Good Coverage or Strong Evidence",
  "priority": 1,
  "conditions": {
    "operator": "OR",
    "criteria": [
      {
        "field": "coverage.coverage_applicability",
        "operator": "equals",
        "value": "Applicable"
      },
      {
        "field": "evidence.evidence_quality",
        "operator": "greater_than",
        "value": 7
      }
    ]
  },
  "adjustment": {
    "type": "add",
    "value": 10
  }
}
```

**Result**: +10 if **either** coverage is applicable **OR** evidence quality > 7

---

### Example 4: Combined Rules (Multiple Adjustments)

You can chain multiple rules together. They execute in priority order:

**Rule 1 (Priority 1)**: Clear Coverage → +10
**Rule 2 (Priority 2)**: High Evidence Quality → +5
**Rule 3 (Priority 3)**: Low Complexity → +3

If all three match:
- Base: 75%
- After Rule 1: 85% (75 + 10)
- After Rule 2: 90% (85 + 5)
- After Rule 3: 93% (90 + 3)
- **Final Score**: 93%

---

## 🔧 Advanced Features

### Managing Rule Priority

Rules execute in priority order (1 → 2 → 3 → ...). To change priority:

1. Use the **↑** and **↓** arrows to move rules up/down
2. Priorities automatically renumber

### Enabling/Disabling Rules

- Toggle the **✓** button to enable/disable individual rules
- Disabled rules are skipped during evaluation
- Useful for testing without deleting rules

### Import/Export Configurations

**Export:**
1. Click **"📤 Export"** on the dashboard
2. JSON file downloads with timestamp

**Import:**
1. Click **"📥 Import"**
2. Select a previously exported JSON file
3. Configuration is validated and applied

### Score Clamping

Scores are automatically clamped to the valid range (0-100):
- If adjustments push score above 100 → clamped to 100
- If adjustments push score below 0 → clamped to 0

---

## 🧪 Testing Best Practices

### 1. Always Test Before Saving

Use the Rule Tester with multiple sample claims:
- High complexity claims
- Low complexity claims
- Edge cases (unclear coverage, missing evidence)

### 2. Verify Rule Logic

Check that:
- Conditions match expected claims
- Adjustments produce reasonable scores
- Multiple rules interact correctly

### 3. Use Sample Claims

The Rule Tester provides pre-configured samples:
- **Auto Accident - High Complexity**
- **Fire - Medium Complexity**
- **Water Damage - Low Complexity**

---

## ⚠️ Common Mistakes

### ❌ Mistake 1: Zero Adjustment Value

```json
{
  "adjustment": {
    "type": "add",
    "value": 0  // ← This has no effect!
  }
}
```

**Solution**: Use a non-zero value

---

### ❌ Mistake 2: No Conditions

```json
{
  "conditions": {
    "operator": "AND",
    "criteria": []  // ← Rule will be rejected
  }
}
```

**Solution**: Add at least one condition

---

### ❌ Mistake 3: Conflicting Priorities

Two rules with the same priority may execute in unpredictable order.

**Solution**: Ensure each rule has a unique priority

---

### ❌ Mistake 4: Forgetting Score Range

Setting a score to 150 with "set" adjustment won't work—it's clamped to 100.

**Solution**: Remember the 0-100 range limit

---

## 📊 Understanding Results

When you evaluate a claim, you'll see:

### Score Breakdown

```
Settlement Likelihood: 85%
  Base Score: 75
  + Clear Coverage Boost: +10
  Final Score: 85
```

### Factors

Human-readable explanations of why the score changed:
- "Clear Coverage Boost (+10)"
- "High Evidence Quality (+5)"
- "Base score (no rules applied)"

---

## 🔒 Safety Features

### Automatic Backups

Every time you save configuration changes:
- Previous config is backed up with timestamp
- Stored in `/backend/config/backups/`
- Can restore from backups if needed

### Validation

Before saving, the system validates:
- Required fields are present
- Field paths exist in claim data
- Operators are valid for field types
- No duplicate rule IDs

### Rollback

If a new configuration causes issues:
1. Use **Import** to restore a previous export
2. Or manually edit `/backend/config/metric_rules.json`

---

## 💡 Tips & Tricks

### Tip 1: Start Simple

Begin with 1-2 rules and test thoroughly before adding more.

### Tip 2: Use Descriptive Names

Good: "Clear Coverage Boost"
Bad: "Rule 1"

### Tip 3: Document Your Intent

Use rule names to explain the business logic clearly.

### Tip 4: Test Edge Cases

What happens when:
- Evidence is missing?
- Coverage is unclear?
- Multiple rules conflict?

### Tip 5: Monitor Impact

After deploying new rules, monitor how scores change across real claims.

---

## 🆘 Troubleshooting

### Problem: My rule isn't firing

**Checklist:**
1. Is the rule enabled? (Check the ✓ toggle)
2. Are the conditions matching? (Use Rule Tester)
3. Is the field path correct? (Check `/rules/available-fields`)
4. Is the metric enabled?

### Problem: Score isn't changing

**Possible causes:**
- Adjustment value is 0
- Conditions don't match the claim data
- Rule is disabled
- Metric is disabled

### Problem: Unexpected score

**Debug steps:**
1. Check which rules matched (use Rule Tester)
2. Verify rule priority order
3. Check for multiple rules affecting the same score

### Problem: Can't save configuration

**Validation errors:**
- Read the error message carefully
- Check for duplicate rule IDs
- Ensure all required fields are filled
- Verify field paths are valid

---

## 📚 Additional Resources

### API Documentation

See [CONFIGURABLE_METRICS_IMPLEMENTATION_PLAN.md](CONFIGURABLE_METRICS_IMPLEMENTATION_PLAN.md) for technical details.

### Configuration File

Direct access: `/backend/config/metric_rules.json`

Format:
```json
{
  "version": "1.0",
  "last_updated": "2025-12-10T12:00:00Z",
  "metrics": {
    "settlement_likelihood": {...},
    "customer_satisfaction": {...}
  }
}
```

### Available Fields Reference

View in UI: Navigate to Rule Builder → Field dropdown

Or query API:
```bash
curl http://localhost:8008/rules/available-fields
```

---

## 🎓 Workflow Summary

```
1. Access Dashboard (/rules)
   ↓
2. Click "Edit Rules" on metric
   ↓
3. Adjust base score if needed
   ↓
4. Click "+ Add Rule"
   ↓
5. Configure rule:
   - Name
   - Priority
   - Conditions (AND/OR)
   - Adjustment
   ↓
6. Test with Rule Tester
   ↓
7. Save Rule
   ↓
8. Save Metric Configuration
   ↓
9. Rules are now active!
```

---

## ✨ Quick Reference Card

### Operators Cheat Sheet

| Operator | Symbol | Example |
|----------|--------|---------|
| Equals | = | `severity = "High"` |
| Not Equals | ≠ | `severity ≠ "Low"` |
| Greater Than | > | `evidence_quality > 5` |
| Less Than | < | `processing_days < 10` |
| Greater or Equal | ≥ | `key_facts.length ≥ 3` |
| Less or Equal | ≤ | `complexity_score ≤ 7` |
| Contains | ~ | `loss_type contains "Fire"` |
| In Array | ∈ | `severity in [High, Medium]` |

### Adjustment Types

| Type | Formula | Example Input | Example Output |
|------|---------|---------------|----------------|
| Add | score + value | 75 + 10 | 85 |
| Subtract | score - value | 80 - 5 | 75 |
| Multiply | score × value | 75 × 1.2 | 90 |
| Set | value | = 50 | 50 |
| Percentage | score × (1 + value%) | 100 × 1.1 | 110 → 100 |

---

## 📞 Support

For questions or issues:
- Check this guide first
- Review the implementation plan
- Test with the Rule Tester
- Check validation error messages

---

**Happy Rule Building!** 🎉
