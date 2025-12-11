# Configured Rules Summary

## Overview

The Settlement Likelihood and Customer Satisfaction metrics now have **11 active configurable rules** based on the adjustments documented in CLAIM_ANALYTICS_DOCUMENTATION.md.

## Settlement Likelihood Rules

**Base Score:** 75%
**Active Rules:** 5

| Priority | Rule ID | Rule Name | Condition | Adjustment | Status |
|----------|---------|-----------|-----------|------------|--------|
| 1 | sl-001 | Clear Coverage Boost | `coverage.coverage_applicability = "Applicable"` | +10 | ✅ Enabled |
| 2 | sl-002 | Adequate Documentation | `evidence.evidence_quality > 6` | +5 | ✅ Enabled |
| 3 | sl-003 | Disputed Liability | `coverage.coverage_applicability = "Not Applicable"` | -15 | ✅ Enabled |
| 4 | sl-004 | Coverage Unclear (Multiple Parties) | `coverage.coverage_applicability = "Unclear"` | -10 | ✅ Enabled |
| 5 | sl-005 | High Emotional Distress | `intake.structured_claim.estimated_severity = "High"` | -5 | ✅ Enabled |

### Example Evaluations

**Scenario 1: High Complexity with Clear Coverage**
- Base: 75%
- Clear Coverage Boost: +10
- Adequate Documentation (quality=8): +5
- High Emotional Distress (severity=High): -5
- **Final Score: 85%**

**Scenario 2: Unclear Coverage**
- Base: 75%
- Coverage Unclear: -10
- **Final Score: 65%**

**Scenario 3: Disputed Liability**
- Base: 75%
- Disputed Liability: -15
- **Final Score: 60%**

---

## Customer Satisfaction Rules

**Base Score:** 80%
**Active Rules:** 6

| Priority | Rule ID | Rule Name | Condition | Adjustment | Status |
|----------|---------|-----------|-----------|------------|--------|
| 1 | cs-001 | Prompt Initial Response | `triage.processing_time_days ≤ 1` | +5 | ✅ Enabled |
| 2 | cs-002 | Clear Communication Plan (Low Complexity) | `triage.complexity = "Low"` | +5 | ✅ Enabled |
| 3 | cs-003 | Timeline Communicated (Good Documentation) | `evidence.evidence_quality ≥ 5` | +5 | ✅ Enabled |
| 4 | cs-004 | Delayed Response (>24h) | `triage.processing_time_days > 1` | -10 | ✅ Enabled |
| 5 | cs-005 | Complex Process | `triage.complexity = "High"` | -5 | ✅ Enabled |
| 6 | cs-006 | High Severity Impact | `intake.structured_claim.estimated_severity = "High"` | -5 | ✅ Enabled |

### Example Evaluations

**Scenario 1: High Complexity, Delayed Response**
- Base: 80%
- Timeline Communicated (quality=8): +5
- Delayed Response (7 days): -10
- Complex Process (High): -5
- High Severity Impact: -5
- **Final Score: 65%**

**Scenario 2: Low Complexity, Prompt Response**
- Base: 80%
- Prompt Initial Response (0.5 days): +5
- Clear Communication Plan (Low complexity): +5
- **Final Score: 90%**

**Scenario 3: Medium Complexity, Good Documentation**
- Base: 80%
- Timeline Communicated (quality=6): +5
- Delayed Response (3 days): -10
- **Final Score: 75%**

---

## Mapping to Documented Adjustments

### Settlement Likelihood

| Documented Adjustment | Implemented Rule | Field Used | Notes |
|----------------------|------------------|------------|-------|
| Clear coverage: +10% | Clear Coverage Boost | `coverage.coverage_applicability = "Applicable"` | ✅ Direct match |
| Adequate documentation: +5% | Adequate Documentation | `evidence.evidence_quality > 6` | ✅ Quality threshold |
| Disputed liability: -15% | Disputed Liability | `coverage.coverage_applicability = "Not Applicable"` | ✅ Direct match |
| Multiple parties: -10% | Coverage Unclear (Multiple Parties) | `coverage.coverage_applicability = "Unclear"` | ⚠️ Mapped to unclear coverage |
| High emotional distress: -5% | High Emotional Distress | `intake.structured_claim.estimated_severity = "High"` | ⚠️ Uses severity as proxy |

### Customer Satisfaction

| Documented Adjustment | Implemented Rule | Field Used | Notes |
|----------------------|------------------|------------|-------|
| Prompt initial response: +5% | Prompt Initial Response | `triage.processing_time_days ≤ 1` | ✅ Within 24 hours |
| Clear communication plan: +5% | Clear Communication Plan | `triage.complexity = "Low"` | ⚠️ Uses low complexity as proxy |
| Timeline communicated: +5% | Timeline Communicated | `evidence.evidence_quality ≥ 5` | ⚠️ Uses documentation quality |
| Delayed response (>24h): -10% | Delayed Response (>24h) | `triage.processing_time_days > 1` | ✅ Direct match |
| Complex process: -5% | Complex Process | `triage.complexity = "High"` | ✅ Direct match |
| High severity: -5% | High Severity Impact | `intake.structured_claim.estimated_severity = "High"` | ✅ Direct match |

---

## Configuration File Location

**Path:** `/backend/config/metric_rules.json`

**Format:**
```json
{
  "version": "1.0",
  "last_updated": "2025-12-10T12:00:00Z",
  "metrics": {
    "settlement_likelihood": { ... },
    "customer_satisfaction": { ... }
  }
}
```

---

## How to Modify Rules

### Via UI (Recommended)

1. Navigate to `/rules` in your browser
2. Click "Edit Rules" on the metric you want to modify
3. Add/edit/delete rules using the visual editor
4. Test your changes with the Rule Tester
5. Click "Save Changes"

### Via API

**Get current configuration:**
```bash
curl http://localhost:8008/rules/config
```

**Update configuration:**
```bash
curl -X POST http://localhost:8008/rules/config \
  -H "Content-Type: application/json" \
  -d @new_config.json
```

**Validate before saving:**
```bash
curl -X POST http://localhost:8008/rules/validate \
  -H "Content-Type: application/json" \
  -d @new_config.json
```

### Directly Edit JSON (Advanced)

Edit `/backend/config/metric_rules.json` directly and restart the backend.

**⚠️ Warning:** Always backup before editing manually. Invalid JSON will cause the system to fall back to base scores.

---

## Testing the Rules

### Using the Rule Tester (UI)

1. Go to `/rules`
2. Click "Edit Rules" on any metric
3. Scroll to the "Rule Tester" section
4. Load a sample claim or paste custom JSON
5. Click "▶️ Test Rules"
6. Review which rules matched and the final score

### Using Python

```python
from rule_engine.engine import RuleEngine

engine = RuleEngine('backend/config/metric_rules.json')

test_claim = {
    'intake': {
        'structured_claim': {
            'estimated_severity': 'High',
            'loss_type': 'Auto Accident'
        }
    },
    'triage': {
        'complexity': 'High',
        'processing_time_days': 7
    },
    'coverage': {
        'coverage_applicability': 'Applicable'
    },
    'evidence': {
        'key_facts': ['Witness', 'Police report'],
        'evidence_quality': 8
    }
}

results = engine.evaluate_all_metrics(test_claim)
print(results['settlement_likelihood'])
```

### Unit Tests

```bash
# Run all rule engine tests
pytest backend/tests/test_rule_engine.py -v

# Run E2E tests
pytest backend/tests/test_integration_e2e.py -v
```

---

## Available Fields for Conditions

| Field Path | Type | Possible Values | Description |
|------------|------|-----------------|-------------|
| `coverage.coverage_applicability` | string | Applicable, Unclear, Not Applicable | Coverage determination |
| `evidence.evidence_quality` | number | 0-10 | Quality score of evidence |
| `evidence.key_facts.length` | number | 0+ | Number of key facts |
| `intake.structured_claim.estimated_severity` | string | Low, Medium, High | Claim severity |
| `intake.structured_claim.loss_type` | string | Auto Accident, Fire, Water Damage, etc. | Type of loss |
| `triage.complexity` | string | Low, Medium, High | Claim complexity |
| `triage.processing_time_days` | number | 0+ | Days to process |

**Get full field list via API:**
```bash
curl http://localhost:8008/rules/available-fields
```

---

## Score Calculation Logic

### Execution Flow

1. Start with **base_score** (75% for Settlement Likelihood, 80% for Customer Satisfaction)
2. Load all **enabled rules** for the metric
3. Sort rules by **priority** (1 → 2 → 3 → ...)
4. For each rule:
   - Evaluate **conditions** (AND/OR logic)
   - If conditions match, apply **adjustment** to current score
5. **Clamp** final score to min/max range (0-100)
6. Return score with explanation (which rules fired, adjustments, factors)

### Adjustment Types

| Type | Formula | Example |
|------|---------|---------|
| **add** | `score + value` | 75 + 10 = 85 |
| **subtract** | `score - value` | 80 - 5 = 75 |
| **multiply** | `score × value` | 75 × 1.2 = 90 |
| **set** | `value` | = 50 |
| **percentage** | `score × (1 + value%)` | 100 × 1.1 = 110 → 100 (clamped) |

---

## Next Steps

1. ✅ **Rules are configured and active** - They're already being used in the Risk Analytics tab
2. 🎯 **Test with real claims** - Navigate to a claim and check the Risk Analytics tab to see the rules in action
3. ⚙️ **Customize via UI** - Go to `/rules` to modify the rules to match your business needs
4. 📊 **Monitor impact** - Observe how different claim characteristics affect the scores
5. 🔄 **Iterate** - Refine rule conditions and adjustments based on real-world results

---

## Support

- **User Guide:** See [RULE_MANAGEMENT_USER_GUIDE.md](RULE_MANAGEMENT_USER_GUIDE.md)
- **Technical Documentation:** See [CONFIGURABLE_METRICS_IMPLEMENTATION_PLAN.md](CONFIGURABLE_METRICS_IMPLEMENTATION_PLAN.md)
- **API Docs:** `http://localhost:8008/docs` (when backend is running)
