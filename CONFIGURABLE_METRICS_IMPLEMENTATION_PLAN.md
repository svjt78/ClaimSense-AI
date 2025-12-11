# Configurable Risk Metrics - Implementation Plan

## Table of Contents
1. [Overview](#overview)
2. [Current State Analysis](#current-state-analysis)
3. [Requirements](#requirements)
4. [Architecture Design](#architecture-design)
5. [Implementation Phases](#implementation-phases)
6. [Technical Specifications](#technical-specifications)
7. [Testing Strategy](#testing-strategy)
8. [Success Criteria](#success-criteria)
9. [Timeline & Resources](#timeline--resources)

---

## Overview

### Objective
Transform the Risk Analytics tab metrics from hardcoded values to a fully configurable rule-based system that allows end users to define, manage, and test static rules through a user-friendly interface.

### Scope
- **In Scope**: Settlement Likelihood, Customer Satisfaction, Value Percentile, Reserve Adequacy, Risk Score, Estimated Claim Value
- **Out of Scope**: Fraud Risk and Litigation Probability (remain ML-powered)

### Key Features
- ✅ JSON-based rule configuration with conditional logic
- ✅ Visual rule builder UI for non-technical users
- ✅ Rule testing against sample claims
- ✅ Import/export functionality
- ✅ Backward compatibility with current system
- ✅ Comprehensive validation and error handling

---

## Current State Analysis

### Risk Analytics Tab Location
**Component**: [frontend/components/ClaimAnalytics.tsx](frontend/components/ClaimAnalytics.tsx)

### Hardcoded Metrics

#### Risk Indicators Section (Lines 396-407)
```typescript
// Settlement Likelihood - HARDCODED
settlementLikelihood: 75,
settlementFactors: [
  'Clear policy coverage',
  'Adequate documentation provided',
  'Standard claim profile',
],

// Customer Satisfaction - HARDCODED
customerSatisfaction: 80,
satisfactionFactors: [
  'Prompt initial response',
  'Clear communication plan',
  'Expected timeline communicated',
],
```

#### Comparative Analytics Section (Lines 410-412)
```typescript
valuePercentile: 68,                    // HARDCODED
complexityPercentile: isHighComplexity  // CALCULATED
  ? 85
  : complexity === 'Medium' ? 55 : 25,
reserveAdequacy: 78,                    // HARDCODED
```

#### Key Metrics Section (Lines 344-348)
```typescript
// Estimated Claim Value - CALCULATED with hardcoded multipliers
const baseValue = isHighSeverity ? 45000 : severity === 'Medium' ? 18000 : 8000;
const complexityMultiplier = isHighComplexity ? 1.5 : complexity === 'Medium' ? 1.2 : 1.0;
const estimatedValue = Math.round(baseValue * complexityMultiplier);

// Risk Score - CALCULATED with hardcoded thresholds
const riskScore = isHighComplexity ? 65 : complexity === 'Medium' ? 45 : 25;
```

### ML-Powered Metrics (Unchanged)
**Location**: [backend/ml_predictor.py](backend/ml_predictor.py)

1. **Fraud Risk**: LightGBM model trained on 17 features
2. **Litigation Probability**: LightGBM model trained on 18 features

Both models provide SHAP explainability and remain untouched by this implementation.

---

## Requirements

### Functional Requirements

#### FR-1: Rule Configuration
- Users shall create, edit, and delete rules for each configurable metric
- Each rule shall support conditional logic (AND/OR operations)
- Rules shall support multiple comparison operators (equals, greater_than, less_than, etc.)
- Rules shall apply adjustments (add, subtract, multiply, set, percentage)

#### FR-2: Rule Storage
- Rules shall be stored in JSON format at `/backend/config/metric_rules.json`
- Configuration shall be versioned
- Import/export functionality shall be provided

#### FR-3: Rule Evaluation
- Rules shall be evaluated in priority order (ascending)
- Each metric shall have a base score
- Final scores shall be clamped to min/max values (0-100)
- Evaluation shall produce explanations (which rules fired)

#### FR-4: User Interface
- Dashboard shall display all configurable metrics
- Rule builder shall provide visual editing
- Rule tester shall validate against sample claims
- Validation errors shall be displayed in real-time

#### FR-5: API Endpoints
- GET `/rules/config` - Retrieve current configuration
- POST `/rules/config` - Update configuration
- POST `/rules/validate` - Validate without saving
- GET `/rules/available-fields` - Get claim data schema
- POST `/analytics/evaluate` - Evaluate all metrics for a claim

### Non-Functional Requirements

#### NFR-1: Performance
- Rule evaluation shall complete in < 100ms per claim
- UI shall remain responsive during rule editing

#### NFR-2: Reliability
- Invalid rules shall be rejected before saving
- System shall fall back to base scores if rule evaluation fails

#### NFR-3: Usability
- Non-technical users shall be able to create rules without coding
- Rule builder shall provide autocomplete and validation

#### NFR-4: Maintainability
- Code shall follow existing patterns (Pydantic models, JSONStorage)
- Comprehensive unit and integration tests shall be provided

#### NFR-5: Compatibility
- Default configuration shall replicate current hardcoded behavior
- ML metrics shall remain unchanged
- No breaking changes to existing APIs

---

## Architecture Design

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (Next.js/React)                 │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────┐    ┌─────────────────────────┐   │
│  │  ClaimAnalytics.tsx  │    │  Rule Management UI     │   │
│  │  (Modified)          │    │  (New Components)       │   │
│  │                      │    │                         │   │
│  │  - Fetch analytics   │    │  - RuleConfigDashboard  │   │
│  │  - Display metrics   │    │  - MetricRuleEditor     │   │
│  │                      │    │  - RuleBuilder          │   │
│  └──────────────────────┘    │  - ConditionEditor      │   │
│           │                   │  - RuleTester           │   │
│           │                   └─────────────────────────┘   │
│           │                              │                   │
└───────────┼──────────────────────────────┼──────────────────┘
            │                              │
            │ HTTP                         │ HTTP
            ▼                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              API Endpoints (main.py)                 │   │
│  │                                                       │   │
│  │  /analytics/evaluate  │  /rules/config (GET/POST)   │   │
│  │  /rules/validate      │  /rules/available-fields    │   │
│  └─────────────────────────────────────────────────────┘   │
│           │                              │                   │
│           │                              │                   │
│           ▼                              ▼                   │
│  ┌──────────────────┐         ┌──────────────────────┐     │
│  │  ML Predictor    │         │   Rule Engine        │     │
│  │  (Unchanged)     │         │   (New Module)       │     │
│  │                  │         │                      │     │
│  │  - Fraud Risk    │         │  - Engine.py         │     │
│  │  - Litigation    │         │  - Evaluator.py      │     │
│  │    Probability   │         │  - Schema.py         │     │
│  │                  │         │  - Validator.py      │     │
│  └──────────────────┘         └──────────────────────┘     │
│                                          │                   │
│                                          ▼                   │
│                               ┌──────────────────────┐      │
│                               │  RuleStorage         │      │
│                               │  (storage.py)        │      │
│                               └──────────────────────┘      │
│                                          │                   │
└──────────────────────────────────────────┼──────────────────┘
                                           │
                                           ▼
                          ┌─────────────────────────────────┐
                          │   config/metric_rules.json      │
                          │   (JSON Configuration File)     │
                          └─────────────────────────────────┘
```

### Data Flow

#### 1. Analytics Evaluation Flow
```
User Views Claim → ClaimAnalytics.tsx
                   │
                   ▼
            POST /analytics/evaluate
                   │
                   ├─→ ML Predictor (Fraud, Litigation)
                   │   └─→ Returns ML predictions
                   │
                   ├─→ Rule Engine
                   │   ├─→ Load rules from JSON
                   │   ├─→ Evaluate each metric
                   │   └─→ Return scores + explanations
                   │
                   ▼
            Combine ML + Rule-based metrics
                   │
                   ▼
            Return complete analytics
                   │
                   ▼
            Display in Risk Analytics tab
```

#### 2. Rule Management Flow
```
User Opens Rule UI → RuleConfigDashboard
                     │
                     ├─→ GET /rules/config
                     │   └─→ Display current rules
                     │
                     ├─→ User edits rules
                     │   │
                     │   ├─→ RuleBuilder (visual editor)
                     │   ├─→ Validate in real-time
                     │   └─→ Test with sample claims
                     │
                     ├─→ POST /rules/validate
                     │   └─→ Show validation results
                     │
                     ├─→ POST /rules/config
                     │   ├─→ Validate rules
                     │   ├─→ Save to JSON
                     │   └─→ Reload engine
                     │
                     ▼
              Rules active for all evaluations
```

---

## Implementation Phases

### Phase 1: Backend Foundation (5-7 days)

#### Objectives
- Create rule engine core module
- Implement rule evaluation logic
- Create default configuration

#### Tasks

**1.1 Create Rule Engine Module Structure**
```bash
backend/rule_engine/
├── __init__.py
├── schema.py       # Pydantic models
├── evaluator.py    # Condition evaluation
├── engine.py       # Rule execution
└── validator.py    # Rule validation
```

**1.2 Implement Schema (schema.py)**
```python
from pydantic import BaseModel, Field
from typing import List, Literal, Any

class Condition(BaseModel):
    field: str
    operator: Literal[
        "equals", "not_equals",
        "greater_than", "less_than",
        "greater_than_or_equal", "less_than_or_equal",
        "contains", "in_array"
    ]
    value: Any

class ConditionGroup(BaseModel):
    operator: Literal["AND", "OR"]
    criteria: List[Condition]

class Adjustment(BaseModel):
    type: Literal["add", "subtract", "multiply", "set", "percentage"]
    value: float

class Rule(BaseModel):
    id: str
    name: str
    priority: int
    conditions: ConditionGroup
    adjustment: Adjustment
    enabled: bool = True

class MetricConfig(BaseModel):
    enabled: bool
    base_score: float
    rules: List[Rule]
    min_value: float = 0
    max_value: float = 100

class RuleConfiguration(BaseModel):
    version: str
    last_updated: str
    metrics: dict[str, MetricConfig]
```

**1.3 Implement Evaluator (evaluator.py)**
```python
from typing import Any

class ConditionEvaluator:
    def evaluate_condition(self, condition: dict, claim_data: dict) -> bool:
        """Evaluate a single condition against claim data"""
        field_value = self.get_field_value(condition['field'], claim_data)
        target_value = condition['value']
        operator = condition['operator']

        return self.apply_operator(operator, field_value, target_value)

    def get_field_value(self, field_path: str, claim_data: dict) -> Any:
        """Extract value using dot notation (e.g., 'coverage.coverage_applicability')"""
        keys = field_path.split('.')
        value = claim_data

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None

        return value

    def apply_operator(self, operator: str, field_value: Any, target_value: Any) -> bool:
        """Apply comparison operator"""
        if field_value is None:
            return False

        operators = {
            'equals': lambda f, t: f == t,
            'not_equals': lambda f, t: f != t,
            'greater_than': lambda f, t: f > t,
            'less_than': lambda f, t: f < t,
            'greater_than_or_equal': lambda f, t: f >= t,
            'less_than_or_equal': lambda f, t: f <= t,
            'contains': lambda f, t: t in str(f),
            'in_array': lambda f, t: f in t,
        }

        return operators.get(operator, lambda f, t: False)(field_value, target_value)

    def evaluate_condition_group(self, group: dict, claim_data: dict) -> bool:
        """Evaluate condition group with AND/OR logic"""
        results = [
            self.evaluate_condition(criterion, claim_data)
            for criterion in group['criteria']
        ]

        if group['operator'] == 'AND':
            return all(results)
        else:  # OR
            return any(results)
```

**1.4 Implement Engine (engine.py)**
```python
import json
from pathlib import Path
from .evaluator import ConditionEvaluator
from .schema import RuleConfiguration, MetricConfig

class RuleEngine:
    def __init__(self, config_path: str = "config/metric_rules.json"):
        self.config_path = Path(config_path)
        self.config = self.load_config()
        self.evaluator = ConditionEvaluator()

    def load_config(self) -> RuleConfiguration:
        """Load rule configuration from JSON"""
        if not self.config_path.exists():
            return self.create_default_config()

        with open(self.config_path, 'r') as f:
            data = json.load(f)

        return RuleConfiguration(**data)

    def create_default_config(self) -> RuleConfiguration:
        """Create default configuration matching current hardcoded behavior"""
        from datetime import datetime

        default_config = {
            "version": "1.0",
            "last_updated": datetime.utcnow().isoformat(),
            "metrics": {
                "settlement_likelihood": {
                    "enabled": True,
                    "base_score": 75,
                    "rules": [],
                    "min_value": 0,
                    "max_value": 100
                },
                "customer_satisfaction": {
                    "enabled": True,
                    "base_score": 80,
                    "rules": [],
                    "min_value": 0,
                    "max_value": 100
                }
            }
        }

        return RuleConfiguration(**default_config)

    def evaluate_metric(self, metric_name: str, claim_data: dict) -> dict:
        """
        Evaluate a single metric against claim data.

        Returns:
            {
                "score": 85,
                "base_score": 75,
                "adjustments": [
                    {"rule_id": "rule-001", "rule_name": "Clear Coverage", "value": 10}
                ],
                "factors": ["Clear policy coverage (+10%)"]
            }
        """
        if metric_name not in self.config.metrics:
            return None

        metric_config = self.config.metrics[metric_name]

        if not metric_config.enabled:
            return None

        # Start with base score
        current_score = metric_config.base_score
        adjustments = []
        factors = []

        # Sort rules by priority (ascending)
        sorted_rules = sorted(metric_config.rules, key=lambda r: r.priority)

        for rule in sorted_rules:
            if not rule.enabled:
                continue

            # Evaluate conditions
            if self.evaluator.evaluate_condition_group(
                rule.conditions.model_dump(),
                claim_data
            ):
                # Apply adjustment
                adjustment_value = self.apply_adjustment(
                    current_score,
                    rule.adjustment.type,
                    rule.adjustment.value
                )

                delta = adjustment_value - current_score
                current_score = adjustment_value

                adjustments.append({
                    "rule_id": rule.id,
                    "rule_name": rule.name,
                    "value": delta
                })

                # Generate factor text
                sign = "+" if delta >= 0 else ""
                factors.append(f"{rule.name} ({sign}{delta:.0f}%)")

        # Clamp to min/max
        final_score = max(
            metric_config.min_value,
            min(metric_config.max_value, current_score)
        )

        return {
            "score": round(final_score, 1),
            "base_score": metric_config.base_score,
            "adjustments": adjustments,
            "factors": factors if factors else [f"Base score (no rules applied)"]
        }

    def apply_adjustment(self, current_score: float, adj_type: str, adj_value: float) -> float:
        """Apply adjustment to score"""
        if adj_type == "add":
            return current_score + adj_value
        elif adj_type == "subtract":
            return current_score - adj_value
        elif adj_type == "multiply":
            return current_score * adj_value
        elif adj_type == "set":
            return adj_value
        elif adj_type == "percentage":
            return current_score * (1 + adj_value / 100)
        else:
            return current_score

    def evaluate_all_metrics(self, claim_data: dict) -> dict:
        """Evaluate all enabled metrics"""
        results = {}

        for metric_name in self.config.metrics:
            result = self.evaluate_metric(metric_name, claim_data)
            if result:
                results[metric_name] = result

        return results
```

**1.5 Create Default Configuration File**
```bash
mkdir -p backend/config
```

Create `backend/config/metric_rules.json`:
```json
{
  "version": "1.0",
  "last_updated": "2025-12-10T12:00:00Z",
  "metrics": {
    "settlement_likelihood": {
      "enabled": true,
      "base_score": 75,
      "rules": [],
      "min_value": 0,
      "max_value": 100
    },
    "customer_satisfaction": {
      "enabled": true,
      "base_score": 80,
      "rules": [],
      "min_value": 0,
      "max_value": 100
    }
  }
}
```

**1.6 Write Unit Tests**
Create `backend/tests/test_rule_engine.py`

#### Deliverables
- [ ] Rule engine module created
- [ ] Schema models implemented
- [ ] Evaluator logic working
- [ ] Engine evaluating rules correctly
- [ ] Default config file created
- [ ] Unit tests passing (>80% coverage)

---

### Phase 2: Backend API Integration (3-5 days)

#### Objectives
- Add rule management endpoints
- Integrate rule engine with analytics
- Extend storage for rule persistence

#### Tasks

**2.1 Extend Storage (storage.py)**
Add to existing `storage.py`:
```python
from pathlib import Path
import json
from rule_engine.schema import RuleConfiguration

class RuleStorage:
    """Storage for rule configurations"""

    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.config_dir / "metric_rules.json"

    def load_rules(self) -> RuleConfiguration:
        """Load rule configuration from JSON"""
        if not self.config_path.exists():
            return None

        with open(self.config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return RuleConfiguration(**data)

    def save_rules(self, config: RuleConfiguration) -> str:
        """Save rule configuration to JSON"""
        data = config.model_dump(mode='json')

        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

        return str(self.config_path)

    def backup_rules(self) -> str:
        """Create backup of current configuration"""
        if not self.config_path.exists():
            return None

        from datetime import datetime
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_path = self.config_dir / f"metric_rules_backup_{timestamp}.json"

        import shutil
        shutil.copy(self.config_path, backup_path)

        return str(backup_path)
```

**2.2 Add API Endpoints (main.py)**
Add to existing `main.py`:
```python
from rule_engine.engine import RuleEngine
from rule_engine.schema import RuleConfiguration
from rule_engine.validator import RuleValidator
from storage import RuleStorage

# Initialize
rule_engine = RuleEngine("backend/config/metric_rules.json")
rule_storage = RuleStorage("backend/config")
rule_validator = RuleValidator()

@app.get("/rules/config")
async def get_rule_config():
    """Get current rule configuration"""
    config = rule_storage.load_rules()
    if not config:
        config = rule_engine.create_default_config()
    return config.model_dump()

@app.post("/rules/config")
async def update_rule_config(config: RuleConfiguration):
    """Update and save rule configuration"""
    # Validate first
    validation_result = rule_validator.validate(config)
    if not validation_result["valid"]:
        raise HTTPException(status_code=400, detail=validation_result)

    # Backup current config
    rule_storage.backup_rules()

    # Save new config
    filepath = rule_storage.save_rules(config)

    # Reload engine
    rule_engine.config = config

    return {
        "success": True,
        "filepath": filepath,
        "message": "Configuration updated successfully"
    }

@app.post("/rules/validate")
async def validate_rules(config: RuleConfiguration):
    """Validate rules without saving"""
    result = rule_validator.validate(config)
    return result

@app.get("/rules/available-fields")
async def get_available_fields():
    """Get claim data schema for building conditions"""
    return {
        "fields": [
            {
                "path": "intake.structured_claim.estimated_severity",
                "type": "string",
                "values": ["Low", "Medium", "High"],
                "description": "Severity of the claim"
            },
            {
                "path": "intake.structured_claim.loss_type",
                "type": "string",
                "values": ["Auto Accident", "Fire", "Water Damage", "Theft", "Other"],
                "description": "Type of loss"
            },
            {
                "path": "triage.complexity",
                "type": "string",
                "values": ["Low", "Medium", "High"],
                "description": "Complexity assessment"
            },
            {
                "path": "coverage.coverage_applicability",
                "type": "string",
                "values": ["Applicable", "Unclear", "Not Applicable"],
                "description": "Coverage applicability"
            },
            {
                "path": "evidence.key_facts.length",
                "type": "number",
                "description": "Number of key facts identified"
            },
            # Add more fields as needed
        ]
    }

@app.post("/analytics/evaluate")
async def evaluate_analytics(claim_data: dict):
    """Evaluate ALL analytics (ML + rule-based) for a claim"""
    # 1. Get ML predictions
    ml_predictions = {}
    if claim_data.get('intake') and claim_data.get('coverage'):
        ml_predictions = {
            "fraud_risk": ml_predictor.predict_fraud_risk(claim_data),
            "litigation_probability": ml_predictor.predict_litigation_probability(claim_data)
        }

    # 2. Evaluate rule-based metrics
    rule_based_metrics = rule_engine.evaluate_all_metrics(claim_data)

    # 3. Return combined analytics
    return {
        "ml_metrics": ml_predictions,
        "rule_based_metrics": rule_based_metrics
    }
```

**2.3 Implement Validator (validator.py)**
```python
from .schema import RuleConfiguration
from typing import List, Dict

class RuleValidator:
    def validate(self, config: RuleConfiguration) -> Dict:
        """Validate rule configuration"""
        errors = []
        warnings = []

        # Validate each metric
        for metric_name, metric_config in config.metrics.items():
            # Check base score within range
            if not (metric_config.min_value <= metric_config.base_score <= metric_config.max_value):
                errors.append({
                    "metric": metric_name,
                    "field": "base_score",
                    "message": f"Base score {metric_config.base_score} outside range [{metric_config.min_value}, {metric_config.max_value}]"
                })

            # Check for duplicate rule IDs
            rule_ids = [rule.id for rule in metric_config.rules]
            if len(rule_ids) != len(set(rule_ids)):
                errors.append({
                    "metric": metric_name,
                    "field": "rules",
                    "message": "Duplicate rule IDs detected"
                })

            # Check for duplicate priorities
            priorities = [rule.priority for rule in metric_config.rules]
            if len(priorities) != len(set(priorities)):
                warnings.append({
                    "metric": metric_name,
                    "field": "rules",
                    "message": "Duplicate rule priorities may affect execution order"
                })

            # Validate each rule
            for rule in metric_config.rules:
                # Check conditions
                if not rule.conditions.criteria:
                    errors.append({
                        "metric": metric_name,
                        "rule_id": rule.id,
                        "field": "conditions",
                        "message": "Rule must have at least one condition"
                    })

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
```

#### Deliverables
- [ ] RuleStorage class implemented
- [ ] 5 API endpoints added to main.py
- [ ] Validator implemented
- [ ] Integration tests passing
- [ ] API documentation updated

---

### Phase 3: Frontend Integration (4-6 days)

#### Objectives
- Modify ClaimAnalytics to use backend API
- Create API client for rule endpoints
- Ensure backward compatibility

#### Tasks

**3.1 Create API Client (frontend/app/api/rules.ts)**
```typescript
const API_BASE = 'http://localhost:8008';

export interface RuleConfiguration {
  version: string;
  last_updated: string;
  metrics: Record<string, MetricConfig>;
}

export interface MetricConfig {
  enabled: boolean;
  base_score: number;
  rules: Rule[];
  min_value: number;
  max_value: number;
}

export interface Rule {
  id: string;
  name: string;
  priority: number;
  conditions: ConditionGroup;
  adjustment: Adjustment;
  enabled: boolean;
}

export interface ConditionGroup {
  operator: 'AND' | 'OR';
  criteria: Condition[];
}

export interface Condition {
  field: string;
  operator: string;
  value: any;
}

export interface Adjustment {
  type: 'add' | 'subtract' | 'multiply' | 'set' | 'percentage';
  value: number;
}

export const rulesApi = {
  async getRuleConfig(): Promise<RuleConfiguration> {
    const response = await fetch(`${API_BASE}/rules/config`);
    if (!response.ok) throw new Error('Failed to fetch rule config');
    return response.json();
  },

  async updateRuleConfig(config: RuleConfiguration): Promise<any> {
    const response = await fetch(`${API_BASE}/rules/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    if (!response.ok) throw new Error('Failed to update rule config');
    return response.json();
  },

  async validateRules(config: RuleConfiguration): Promise<any> {
    const response = await fetch(`${API_BASE}/rules/validate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    if (!response.ok) throw new Error('Failed to validate rules');
    return response.json();
  },

  async getAvailableFields(): Promise<any> {
    const response = await fetch(`${API_BASE}/rules/available-fields`);
    if (!response.ok) throw new Error('Failed to fetch available fields');
    return response.json();
  },

  async evaluateAnalytics(claimData: any): Promise<any> {
    const response = await fetch(`${API_BASE}/analytics/evaluate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(claimData),
    });
    if (!response.ok) throw new Error('Failed to evaluate analytics');
    return response.json();
  },
};
```

**3.2 Modify ClaimAnalytics Component**

In `frontend/components/ClaimAnalytics.tsx`, replace the hardcoded analytics generation:

```typescript
import { rulesApi } from '@/app/api/rules';

// ... existing imports and component definition ...

const ClaimAnalytics: React.FC<ClaimAnalyticsProps> = ({ results }) => {
  const [mlPredictions, setMlPredictions] = useState<MLPredictions | null>(null);
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  // Fetch ML predictions (existing code)
  useEffect(() => {
    const fetchMLPredictions = async () => {
      try {
        const response = await fetch('http://localhost:8008/ml/predictions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(results),
        });
        const data = await response.json();
        setMlPredictions(data);
      } catch (error) {
        console.error('Error fetching ML predictions:', error);
      }
    };

    fetchMLPredictions();
  }, [results]);

  // NEW: Fetch complete analytics including rule-based metrics
  useEffect(() => {
    const fetchAnalytics = async () => {
      if (!mlPredictions) return;

      setLoading(true);
      try {
        const claimData = {
          intake: results.intake,
          coverage: results.coverage,
          evidence: results.evidence,
          triage: results.triage,
          ml_predictions: mlPredictions,
        };

        const analyticsData = await rulesApi.evaluateAnalytics(claimData);
        setAnalytics(analyticsData);
      } catch (error) {
        console.error('Error fetching analytics:', error);
        // Fall back to hardcoded values if API fails
        setAnalytics(generateAnalytics(results, mlPredictions));
      } finally {
        setLoading(false);
      }
    };

    fetchAnalytics();
  }, [results, mlPredictions]);

  if (loading || !analytics) {
    return <div>Loading analytics...</div>;
  }

  // Extract metrics from API response
  const {
    ml_metrics,
    rule_based_metrics,
  } = analytics;

  const fraudRisk = ml_metrics?.fraud_risk?.prediction || 0;
  const fraudFactors = ml_metrics?.fraud_risk?.explainability?.top_contributing_features?.map(
    (f: any) => f.feature_name
  ) || [];

  const litigationRisk = ml_metrics?.litigation_probability?.prediction || 0;
  const litigationFactors = ml_metrics?.litigation_probability?.explainability?.top_contributing_features?.map(
    (f: any) => f.feature_name
  ) || [];

  const settlementLikelihood = rule_based_metrics?.settlement_likelihood?.score || 75;
  const settlementFactors = rule_based_metrics?.settlement_likelihood?.factors || ['No rules applied'];

  const customerSatisfaction = rule_based_metrics?.customer_satisfaction?.score || 80;
  const satisfactionFactors = rule_based_metrics?.customer_satisfaction?.factors || ['No rules applied'];

  // ... rest of component rendering ...
};
```

**3.3 Update Type Definitions**

Add to `frontend/app/api/client.ts`:
```typescript
export interface AnalyticsResponse {
  ml_metrics: {
    fraud_risk?: MLPrediction;
    litigation_probability?: MLPrediction;
  };
  rule_based_metrics: Record<string, RuleBasedMetric>;
}

export interface RuleBasedMetric {
  score: number;
  base_score: number;
  adjustments: Array<{
    rule_id: string;
    rule_name: string;
    value: number;
  }>;
  factors: string[];
}
```

**3.4 Testing**
- Test with existing sample claims
- Verify metrics match previous hardcoded values (with empty rules)
- Test error handling (backend offline, invalid data)

#### Deliverables
- [ ] API client created
- [ ] ClaimAnalytics modified to use API
- [ ] Type definitions updated
- [ ] No regression in existing functionality
- [ ] Error handling implemented

---

### Phase 4: Rule Management UI - Core (5-7 days)

#### Objectives
- Create rule management dashboard
- Implement basic CRUD operations
- Add import/export functionality

#### Tasks

**4.1 Create Rule Config Dashboard**

Create `frontend/components/RuleManagement/RuleConfigDashboard.tsx`:
```typescript
'use client';

import React, { useState, useEffect } from 'react';
import { rulesApi, RuleConfiguration } from '@/app/api/rules';

export const RuleConfigDashboard: React.FC = () => {
  const [config, setConfig] = useState<RuleConfiguration | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    try {
      const data = await rulesApi.getRuleConfig();
      setConfig(data);
    } catch (error) {
      console.error('Error loading config:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleExport = () => {
    if (!config) return;

    const blob = new Blob([JSON.stringify(config, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `metric_rules_${new Date().toISOString()}.json`;
    a.click();
  };

  const handleImport = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      const text = await file.text();
      const importedConfig = JSON.parse(text);

      // Validate before setting
      const validation = await rulesApi.validateRules(importedConfig);

      if (validation.valid) {
        setConfig(importedConfig);
        await rulesApi.updateRuleConfig(importedConfig);
        alert('Configuration imported successfully!');
      } else {
        alert('Invalid configuration: ' + JSON.stringify(validation.errors));
      }
    } catch (error) {
      console.error('Error importing config:', error);
      alert('Failed to import configuration');
    }
  };

  if (loading) return <div>Loading...</div>;
  if (!config) return <div>No configuration found</div>;

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Risk Metrics Configuration</h1>
        <div className="space-x-2">
          <label className="btn btn-secondary cursor-pointer">
            Import Config
            <input
              type="file"
              accept=".json"
              onChange={handleImport}
              className="hidden"
            />
          </label>
          <button onClick={handleExport} className="btn btn-secondary">
            Export Config
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {Object.entries(config.metrics).map(([name, metricConfig]) => (
          <MetricCard
            key={name}
            name={name}
            config={metricConfig}
            onEdit={() => {/* Open editor */}}
          />
        ))}
      </div>
    </div>
  );
};

interface MetricCardProps {
  name: string;
  config: any;
  onEdit: () => void;
}

const MetricCard: React.FC<MetricCardProps> = ({ name, config, onEdit }) => {
  return (
    <div className="card bg-base-100 shadow-xl">
      <div className="card-body">
        <h2 className="card-title">
          {name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
        </h2>

        <div className="space-y-2">
          <div className="badge badge-primary">
            {config.enabled ? 'Enabled' : 'Disabled'}
          </div>
          <p className="text-sm">Base Score: {config.base_score}</p>
          <p className="text-sm">Rules: {config.rules.length}</p>
        </div>

        <div className="card-actions justify-end mt-4">
          <button onClick={onEdit} className="btn btn-primary btn-sm">
            Edit Rules
          </button>
        </div>
      </div>
    </div>
  );
};
```

**4.2 Create Metric Rule Editor**

Create `frontend/components/RuleManagement/MetricRuleEditor.tsx`:
```typescript
'use client';

import React, { useState } from 'react';
import { MetricConfig, Rule } from '@/app/api/rules';

interface MetricRuleEditorProps {
  metricName: string;
  config: MetricConfig;
  onSave: (config: MetricConfig) => void;
  onCancel: () => void;
}

export const MetricRuleEditor: React.FC<MetricRuleEditorProps> = ({
  metricName,
  config,
  onSave,
  onCancel,
}) => {
  const [editedConfig, setEditedConfig] = useState<MetricConfig>(config);

  const handleAddRule = () => {
    const newRule: Rule = {
      id: `rule-${Date.now()}`,
      name: 'New Rule',
      priority: editedConfig.rules.length + 1,
      conditions: {
        operator: 'AND',
        criteria: [],
      },
      adjustment: {
        type: 'add',
        value: 0,
      },
      enabled: true,
    };

    setEditedConfig({
      ...editedConfig,
      rules: [...editedConfig.rules, newRule],
    });
  };

  const handleDeleteRule = (ruleId: string) => {
    setEditedConfig({
      ...editedConfig,
      rules: editedConfig.rules.filter(r => r.id !== ruleId),
    });
  };

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">
        Edit {metricName.replace(/_/g, ' ')}
      </h2>

      <div className="mb-6">
        <label className="label">
          <span className="label-text">Enabled</span>
          <input
            type="checkbox"
            className="toggle"
            checked={editedConfig.enabled}
            onChange={(e) =>
              setEditedConfig({ ...editedConfig, enabled: e.target.checked })
            }
          />
        </label>

        <label className="label">
          <span className="label-text">Base Score: {editedConfig.base_score}</span>
        </label>
        <input
          type="range"
          min="0"
          max="100"
          value={editedConfig.base_score}
          className="range"
          onChange={(e) =>
            setEditedConfig({
              ...editedConfig,
              base_score: parseFloat(e.target.value),
            })
          }
        />
      </div>

      <div className="mb-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-semibold">Rules</h3>
          <button onClick={handleAddRule} className="btn btn-primary btn-sm">
            + Add Rule
          </button>
        </div>

        <div className="space-y-4">
          {editedConfig.rules.map((rule) => (
            <RuleCard
              key={rule.id}
              rule={rule}
              onDelete={() => handleDeleteRule(rule.id)}
              onEdit={(updatedRule) => {
                setEditedConfig({
                  ...editedConfig,
                  rules: editedConfig.rules.map(r =>
                    r.id === updatedRule.id ? updatedRule : r
                  ),
                });
              }}
            />
          ))}
        </div>
      </div>

      <div className="flex justify-end space-x-2">
        <button onClick={onCancel} className="btn btn-ghost">
          Cancel
        </button>
        <button onClick={() => onSave(editedConfig)} className="btn btn-primary">
          Save Changes
        </button>
      </div>
    </div>
  );
};

interface RuleCardProps {
  rule: Rule;
  onDelete: () => void;
  onEdit: (rule: Rule) => void;
}

const RuleCard: React.FC<RuleCardProps> = ({ rule, onDelete, onEdit }) => {
  return (
    <div className="card bg-base-200">
      <div className="card-body">
        <div className="flex justify-between items-start">
          <div className="flex-1">
            <input
              type="text"
              value={rule.name}
              onChange={(e) => onEdit({ ...rule, name: e.target.value })}
              className="input input-bordered w-full mb-2"
              placeholder="Rule name"
            />
            <p className="text-sm">Priority: {rule.priority}</p>
            <p className="text-sm">
              Conditions: {rule.conditions.criteria.length} criteria
            </p>
            <p className="text-sm">
              Adjustment: {rule.adjustment.type} {rule.adjustment.value}
            </p>
          </div>
          <button onClick={onDelete} className="btn btn-error btn-sm">
            Delete
          </button>
        </div>
      </div>
    </div>
  );
};
```

**4.3 Create Rules Route**

Create `frontend/app/rules/page.tsx`:
```typescript
'use client';

import { RuleConfigDashboard } from '@/components/RuleManagement/RuleConfigDashboard';

export default function RulesPage() {
  return <RuleConfigDashboard />;
}
```

#### Deliverables
- [ ] Dashboard displaying all metrics
- [ ] Basic rule add/delete functionality
- [ ] Import/export working
- [ ] /rules route accessible
- [ ] UI responsive and user-friendly

---

### Phase 5: Rule Management UI - Advanced (5-7 days)

#### Objectives
- Implement visual rule builder
- Add rule testing capability
- Implement drag-and-drop priority
- Add comprehensive validation

#### Tasks

**5.1 Create Rule Builder Component**
- Visual condition builder with field selector
- Operator dropdown (context-aware based on field type)
- Value input (type-aware)
- AND/OR toggle for condition groups
- Add/remove conditions dynamically

**5.2 Create Condition Editor Component**
- Autocomplete field selector using `/rules/available-fields`
- Smart operator selection based on field type
- Validation feedback

**5.3 Create Rule Tester Component**
- Load sample claims from dropdown
- Paste custom claim JSON
- Execute rule evaluation
- Display before/after scores
- Show which rules matched
- Display adjustments breakdown

**5.4 Add Drag-and-Drop**
- Install react-beautiful-dnd or similar
- Implement drag-and-drop for rule priority
- Auto-update priority numbers

**5.5 Add Validation**
- Real-time validation as user edits
- Display errors inline
- Prevent saving invalid rules
- Warning for potential issues

#### Deliverables
- [ ] Visual rule builder working
- [ ] Rule tester functional
- [ ] Drag-and-drop implemented
- [ ] Validation comprehensive
- [ ] User experience polished

---

### Phase 6: Testing & Documentation (3-5 days)

#### Objectives
- Comprehensive testing
- User documentation
- API documentation
- Deployment preparation

#### Tasks

**6.1 End-to-End Testing**
- Create rule via UI
- Save configuration
- Evaluate sample claim
- Verify score changed correctly
- Test import/export
- Test with 10+ diverse claims

**6.2 User Documentation**
Create user guide covering:
- How to access rule management UI
- Creating your first rule
- Understanding conditions and operators
- Testing rules before deployment
- Common rule patterns (examples)
- Troubleshooting guide

**6.3 API Documentation**
- Document all endpoints
- Provide request/response examples
- Include authentication if applicable

**6.4 Deployment Checklist**
- Verify default config in production
- Database migrations if needed
- Environment variables
- Monitoring and logging

#### Deliverables
- [ ] E2E tests passing
- [ ] User guide published
- [ ] API docs updated
- [ ] Deployment ready

---

## Technical Specifications

### Rule Configuration Schema (Full Specification)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["version", "last_updated", "metrics"],
  "properties": {
    "version": {
      "type": "string",
      "pattern": "^\\d+\\.\\d+$"
    },
    "last_updated": {
      "type": "string",
      "format": "date-time"
    },
    "metrics": {
      "type": "object",
      "additionalProperties": {
        "$ref": "#/definitions/MetricConfig"
      }
    }
  },
  "definitions": {
    "MetricConfig": {
      "type": "object",
      "required": ["enabled", "base_score", "rules", "min_value", "max_value"],
      "properties": {
        "enabled": {"type": "boolean"},
        "base_score": {"type": "number", "minimum": 0, "maximum": 100},
        "rules": {
          "type": "array",
          "items": {"$ref": "#/definitions/Rule"}
        },
        "min_value": {"type": "number"},
        "max_value": {"type": "number"}
      }
    },
    "Rule": {
      "type": "object",
      "required": ["id", "name", "priority", "conditions", "adjustment"],
      "properties": {
        "id": {"type": "string"},
        "name": {"type": "string"},
        "priority": {"type": "integer", "minimum": 1},
        "conditions": {"$ref": "#/definitions/ConditionGroup"},
        "adjustment": {"$ref": "#/definitions/Adjustment"},
        "enabled": {"type": "boolean", "default": true}
      }
    },
    "ConditionGroup": {
      "type": "object",
      "required": ["operator", "criteria"],
      "properties": {
        "operator": {"enum": ["AND", "OR"]},
        "criteria": {
          "type": "array",
          "items": {"$ref": "#/definitions/Condition"},
          "minItems": 1
        }
      }
    },
    "Condition": {
      "type": "object",
      "required": ["field", "operator", "value"],
      "properties": {
        "field": {"type": "string"},
        "operator": {
          "enum": [
            "equals", "not_equals",
            "greater_than", "less_than",
            "greater_than_or_equal", "less_than_or_equal",
            "contains", "in_array"
          ]
        },
        "value": {}
      }
    },
    "Adjustment": {
      "type": "object",
      "required": ["type", "value"],
      "properties": {
        "type": {"enum": ["add", "subtract", "multiply", "set", "percentage"]},
        "value": {"type": "number"}
      }
    }
  }
}
```

### Available Claim Fields

| Field Path | Type | Values | Description |
|---|---|---|---|
| `intake.structured_claim.estimated_severity` | string | Low, Medium, High | Severity assessment |
| `intake.structured_claim.loss_type` | string | Auto Accident, Fire, Water Damage, Theft, Other | Type of loss |
| `triage.complexity` | string | Low, Medium, High | Complexity level |
| `coverage.coverage_applicability` | string | Applicable, Unclear, Not Applicable | Coverage status |
| `evidence.key_facts.length` | number | 0-N | Number of key facts |
| `evidence.evidence_quality` | number | 0-10 | Quality score |
| `triage.processing_time_days` | number | 0-N | Estimated processing days |

### Operator Behavior

| Operator | Description | Example |
|---|---|---|
| `equals` | Exact match | `field == "High"` |
| `not_equals` | Not equal | `field != "Low"` |
| `greater_than` | Numeric > | `field > 5` |
| `less_than` | Numeric < | `field < 10` |
| `greater_than_or_equal` | Numeric >= | `field >= 5` |
| `less_than_or_equal` | Numeric <= | `field <= 10` |
| `contains` | Substring match | `"Water" in field` |
| `in_array` | Value in list | `field in ["High", "Medium"]` |

### Adjustment Types

| Type | Description | Example | Result |
|---|---|---|---|
| `add` | Add to current score | current=75, value=10 | 85 |
| `subtract` | Subtract from current | current=75, value=10 | 65 |
| `multiply` | Multiply current score | current=75, value=1.2 | 90 |
| `set` | Set absolute value | current=75, value=50 | 50 |
| `percentage` | Adjust by percentage | current=75, value=10 | 82.5 (75 * 1.1) |

---

## Testing Strategy

### Unit Tests

#### Backend
- **Rule Evaluator Tests** (`test_evaluator.py`)
  - Test each operator (equals, greater_than, etc.)
  - Test nested field access (dot notation)
  - Test AND/OR logic
  - Edge cases (null values, missing fields)

- **Rule Engine Tests** (`test_engine.py`)
  - Test metric evaluation
  - Test rule priority ordering
  - Test adjustment calculations
  - Test min/max clamping
  - Test factor generation

- **Validator Tests** (`test_validator.py`)
  - Test schema validation
  - Test field existence checks
  - Test duplicate detection
  - Test range validation

#### Frontend
- **API Client Tests**
  - Mock API responses
  - Test error handling
  - Test type safety

- **Component Tests**
  - Dashboard rendering
  - Rule editor interactions
  - Validation feedback

### Integration Tests

- **API Endpoint Tests**
  - GET/POST /rules/config
  - POST /rules/validate
  - POST /analytics/evaluate
  - Test authentication if applicable

- **Full Pipeline Tests**
  - Create rule → save → reload → evaluate
  - Import config → validate → save
  - Evaluate claim with multiple rules

### End-to-End Tests

- **User Workflows**
  1. User creates new rule via UI
  2. User sets conditions and adjustments
  3. User tests rule with sample claim
  4. User saves configuration
  5. User views updated analytics

- **Test Data**
  - 10+ sample claims with diverse characteristics
  - Edge cases: empty evidence, missing fields, extreme values
  - Regression tests: verify ML metrics unaffected

### Performance Tests

- **Benchmarks**
  - Rule evaluation < 100ms per claim
  - Config loading < 50ms
  - UI interactions < 200ms

### Test Coverage Goals

- Backend: > 80% coverage
- Frontend: > 70% coverage
- Critical paths: 100% coverage

---

## Success Criteria

### Functional Success

✅ **Metric Configuration**
- Settlement Likelihood configurable via rules
- Customer Satisfaction configurable via rules
- Base scores and adjustments working correctly
- Rules evaluate in priority order

✅ **User Interface**
- Dashboard displays all metrics
- Rule builder allows visual editing
- Rule tester validates against sample claims
- Import/export functionality works

✅ **API Integration**
- All endpoints functional
- ClaimAnalytics consumes new API
- Error handling robust

✅ **Validation**
- Invalid rules rejected
- Field existence verified
- Helpful error messages

✅ **Backward Compatibility**
- Default config matches current behavior
- ML metrics unchanged
- No breaking changes

### Non-Functional Success

✅ **Performance**
- Rule evaluation < 100ms
- UI responsive

✅ **Reliability**
- No crashes or data loss
- Graceful error handling

✅ **Usability**
- Non-technical users can create rules
- Clear documentation
- Intuitive UI

✅ **Maintainability**
- Clean code following patterns
- Comprehensive tests
- Good documentation

---

## Timeline & Resources

### Estimated Timeline

| Phase | Duration | Dependencies |
|---|---|---|
| Phase 1: Backend Foundation | 5-7 days | None |
| Phase 2: Backend API | 3-5 days | Phase 1 |
| Phase 3: Frontend Integration | 4-6 days | Phase 2 |
| Phase 4: Rule Management UI - Core | 5-7 days | Phase 3 |
| Phase 5: Rule Management UI - Advanced | 5-7 days | Phase 4 |
| Phase 6: Testing & Documentation | 3-5 days | Phase 5 |

**Total: 25-37 days (5-7 weeks)**

### Resources Required

- **Backend Developer**: Python, FastAPI, Pydantic
- **Frontend Developer**: React, TypeScript, Next.js
- **QA Engineer**: Testing, validation
- **Technical Writer**: Documentation

### Risk Factors

| Risk | Impact | Probability | Mitigation |
|---|---|---|---|
| Complex UI overwhelming users | High | Medium | Provide templates, simple mode |
| Invalid rules breaking analytics | High | Low | Comprehensive validation |
| Performance with many rules | Medium | Low | Caching, optimization |
| User configuration errors | Medium | Medium | Rule tester, validation |

---

## Appendix

### Example Configurations

#### Example 1: Boost Settlement for Clear Coverage
```json
{
  "id": "rule-001",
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

#### Example 2: Reduce Satisfaction for High Complexity
```json
{
  "id": "rule-102",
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

#### Example 3: Multiple Conditions with OR
```json
{
  "id": "rule-003",
  "name": "Coverage Issues Penalty",
  "priority": 3,
  "conditions": {
    "operator": "OR",
    "criteria": [
      {
        "field": "coverage.coverage_applicability",
        "operator": "equals",
        "value": "Unclear"
      },
      {
        "field": "coverage.coverage_applicability",
        "operator": "equals",
        "value": "Not Applicable"
      }
    ]
  },
  "adjustment": {
    "type": "subtract",
    "value": 15
  }
}
```

### File Structure Summary

```
ClaimSense AI/
├── backend/
│   ├── rule_engine/           # NEW
│   │   ├── __init__.py
│   │   ├── schema.py
│   │   ├── evaluator.py
│   │   ├── engine.py
│   │   └── validator.py
│   ├── config/                # NEW
│   │   └── metric_rules.json
│   ├── main.py               # MODIFIED
│   ├── storage.py            # MODIFIED
│   ├── ml_predictor.py       # UNCHANGED
│   └── tests/
│       └── test_rule_engine.py  # NEW
├── frontend/
│   ├── components/
│   │   ├── ClaimAnalytics.tsx          # MODIFIED
│   │   └── RuleManagement/             # NEW
│   │       ├── RuleConfigDashboard.tsx
│   │       ├── MetricRuleEditor.tsx
│   │       ├── RuleBuilder.tsx
│   │       ├── ConditionEditor.tsx
│   │       └── RuleTester.tsx
│   └── app/
│       ├── api/
│       │   ├── client.ts     # MODIFIED
│       │   └── rules.ts      # NEW
│       └── rules/
│           └── page.tsx      # NEW
└── CONFIGURABLE_METRICS_IMPLEMENTATION_PLAN.md  # THIS FILE
```

### References

- [ClaimAnalytics.tsx](frontend/components/ClaimAnalytics.tsx)
- [ML Predictor](backend/ml_predictor.py)
- [Storage](backend/storage.py)
- [Context](backend/context.py)
- [Claim Analytics Documentation](CLAIM_ANALYTICS_DOCUMENTATION.md)
- [ML Model Explainability](ML_MODEL_EXPLAINABILITY.md)

---

**Document Version**: 1.0
**Last Updated**: 2025-12-10
**Author**: Claude Code
**Status**: Ready for Implementation
