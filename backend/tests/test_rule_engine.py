"""
Unit tests for the Rule Engine module.

Tests cover:
- Condition evaluation (all operators)
- Field path resolution (dot notation)
- Rule execution and priority ordering
- Adjustment calculations
- AND/OR logic
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from rule_engine.evaluator import ConditionEvaluator
from rule_engine.engine import RuleEngine
from rule_engine.schema import (
    Condition,
    ConditionGroup,
    Adjustment,
    Rule,
    MetricConfig,
    RuleConfiguration,
)


class TestConditionEvaluator:
    """Test the ConditionEvaluator class"""

    def setup_method(self):
        """Set up test fixtures"""
        self.evaluator = ConditionEvaluator()
        self.sample_claim = {
            "intake": {
                "structured_claim": {
                    "estimated_severity": "Medium",
                    "loss_type": "Auto Accident"
                }
            },
            "triage": {
                "complexity": "High"
            },
            "coverage": {
                "coverage_applicability": "Applicable"
            },
            "evidence": {
                "key_facts": ["fact1", "fact2", "fact3", "fact4", "fact5"]
            }
        }

    def test_get_field_value_simple(self):
        """Test getting a simple nested field value"""
        value = self.evaluator.get_field_value(
            "coverage.coverage_applicability",
            self.sample_claim
        )
        assert value == "Applicable"

    def test_get_field_value_deep_nesting(self):
        """Test getting a deeply nested field value"""
        value = self.evaluator.get_field_value(
            "intake.structured_claim.estimated_severity",
            self.sample_claim
        )
        assert value == "Medium"

    def test_get_field_value_list_length(self):
        """Test getting length of a list"""
        value = self.evaluator.get_field_value(
            "evidence.key_facts",
            self.sample_claim
        )
        assert len(value) == 5

    def test_get_field_value_missing_field(self):
        """Test getting a non-existent field"""
        value = self.evaluator.get_field_value(
            "nonexistent.field",
            self.sample_claim
        )
        assert value is None

    def test_operator_equals(self):
        """Test equals operator"""
        result = self.evaluator.apply_operator("equals", "High", "High")
        assert result is True

        result = self.evaluator.apply_operator("equals", "High", "Low")
        assert result is False

    def test_operator_not_equals(self):
        """Test not_equals operator"""
        result = self.evaluator.apply_operator("not_equals", "High", "Low")
        assert result is True

        result = self.evaluator.apply_operator("not_equals", "High", "High")
        assert result is False

    def test_operator_greater_than(self):
        """Test greater_than operator"""
        result = self.evaluator.apply_operator("greater_than", 10, 5)
        assert result is True

        result = self.evaluator.apply_operator("greater_than", 5, 10)
        assert result is False

    def test_operator_less_than(self):
        """Test less_than operator"""
        result = self.evaluator.apply_operator("less_than", 5, 10)
        assert result is True

        result = self.evaluator.apply_operator("less_than", 10, 5)
        assert result is False

    def test_operator_greater_than_or_equal(self):
        """Test greater_than_or_equal operator"""
        result = self.evaluator.apply_operator("greater_than_or_equal", 10, 10)
        assert result is True

        result = self.evaluator.apply_operator("greater_than_or_equal", 10, 5)
        assert result is True

        result = self.evaluator.apply_operator("greater_than_or_equal", 5, 10)
        assert result is False

    def test_operator_less_than_or_equal(self):
        """Test less_than_or_equal operator"""
        result = self.evaluator.apply_operator("less_than_or_equal", 10, 10)
        assert result is True

        result = self.evaluator.apply_operator("less_than_or_equal", 5, 10)
        assert result is True

        result = self.evaluator.apply_operator("less_than_or_equal", 10, 5)
        assert result is False

    def test_operator_contains(self):
        """Test contains operator"""
        result = self.evaluator.apply_operator("contains", "Auto Accident", "Auto")
        assert result is True

        result = self.evaluator.apply_operator("contains", "Auto Accident", "Fire")
        assert result is False

    def test_operator_in_array(self):
        """Test in_array operator"""
        result = self.evaluator.apply_operator("in_array", "High", ["High", "Medium", "Low"])
        assert result is True

        result = self.evaluator.apply_operator("in_array", "Critical", ["High", "Medium", "Low"])
        assert result is False

    def test_evaluate_condition_success(self):
        """Test evaluating a condition that matches"""
        condition = {
            "field": "coverage.coverage_applicability",
            "operator": "equals",
            "value": "Applicable"
        }
        result = self.evaluator.evaluate_condition(condition, self.sample_claim)
        assert result is True

    def test_evaluate_condition_failure(self):
        """Test evaluating a condition that doesn't match"""
        condition = {
            "field": "coverage.coverage_applicability",
            "operator": "equals",
            "value": "Not Applicable"
        }
        result = self.evaluator.evaluate_condition(condition, self.sample_claim)
        assert result is False

    def test_evaluate_condition_group_and_all_match(self):
        """Test AND condition group where all conditions match"""
        group = {
            "operator": "AND",
            "criteria": [
                {
                    "field": "coverage.coverage_applicability",
                    "operator": "equals",
                    "value": "Applicable"
                },
                {
                    "field": "triage.complexity",
                    "operator": "equals",
                    "value": "High"
                }
            ]
        }
        result = self.evaluator.evaluate_condition_group(group, self.sample_claim)
        assert result is True

    def test_evaluate_condition_group_and_some_fail(self):
        """Test AND condition group where some conditions fail"""
        group = {
            "operator": "AND",
            "criteria": [
                {
                    "field": "coverage.coverage_applicability",
                    "operator": "equals",
                    "value": "Applicable"
                },
                {
                    "field": "triage.complexity",
                    "operator": "equals",
                    "value": "Low"  # This doesn't match
                }
            ]
        }
        result = self.evaluator.evaluate_condition_group(group, self.sample_claim)
        assert result is False

    def test_evaluate_condition_group_or_some_match(self):
        """Test OR condition group where at least one matches"""
        group = {
            "operator": "OR",
            "criteria": [
                {
                    "field": "triage.complexity",
                    "operator": "equals",
                    "value": "Low"  # Doesn't match
                },
                {
                    "field": "coverage.coverage_applicability",
                    "operator": "equals",
                    "value": "Applicable"  # Matches
                }
            ]
        }
        result = self.evaluator.evaluate_condition_group(group, self.sample_claim)
        assert result is True

    def test_evaluate_condition_group_or_none_match(self):
        """Test OR condition group where no conditions match"""
        group = {
            "operator": "OR",
            "criteria": [
                {
                    "field": "triage.complexity",
                    "operator": "equals",
                    "value": "Low"
                },
                {
                    "field": "coverage.coverage_applicability",
                    "operator": "equals",
                    "value": "Not Applicable"
                }
            ]
        }
        result = self.evaluator.evaluate_condition_group(group, self.sample_claim)
        assert result is False


class TestRuleEngine:
    """Test the RuleEngine class"""

    def setup_method(self):
        """Set up test fixtures"""
        self.sample_claim = {
            "intake": {
                "structured_claim": {
                    "estimated_severity": "Medium",
                    "loss_type": "Auto Accident"
                }
            },
            "triage": {
                "complexity": "High"
            },
            "coverage": {
                "coverage_applicability": "Applicable"
            },
            "evidence": {
                "key_facts": ["fact1", "fact2", "fact3"]
            }
        }

    def test_default_config_creation(self):
        """Test that default config is created correctly"""
        engine = RuleEngine()
        config = engine.create_default_config()

        assert "settlement_likelihood" in config.metrics
        assert "customer_satisfaction" in config.metrics
        assert config.metrics["settlement_likelihood"].base_score == 75
        assert config.metrics["customer_satisfaction"].base_score == 80

    def test_apply_adjustment_add(self):
        """Test add adjustment"""
        engine = RuleEngine()
        result = engine.apply_adjustment(75, "add", 10)
        assert result == 85

    def test_apply_adjustment_subtract(self):
        """Test subtract adjustment"""
        engine = RuleEngine()
        result = engine.apply_adjustment(80, "subtract", 5)
        assert result == 75

    def test_apply_adjustment_multiply(self):
        """Test multiply adjustment"""
        engine = RuleEngine()
        result = engine.apply_adjustment(75, "multiply", 1.2)
        assert result == 90

    def test_apply_adjustment_set(self):
        """Test set adjustment"""
        engine = RuleEngine()
        result = engine.apply_adjustment(75, "set", 50)
        assert result == 50

    def test_apply_adjustment_percentage(self):
        """Test percentage adjustment"""
        engine = RuleEngine()
        result = engine.apply_adjustment(100, "percentage", 10)
        assert result == pytest.approx(110)  # 100 * 1.1

    def test_evaluate_metric_no_rules(self):
        """Test evaluating a metric with no rules (base score only)"""
        engine = RuleEngine()
        result = engine.evaluate_metric("settlement_likelihood", self.sample_claim)

        assert result is not None
        assert result["score"] == 75
        assert result["base_score"] == 75
        assert len(result["adjustments"]) == 0
        assert "no rules applied" in result["factors"][0].lower()

    def test_evaluate_metric_with_matching_rule(self):
        """Test evaluating a metric with a rule that matches"""
        # Create config with a rule
        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T12:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True,
                    base_score=75,
                    rules=[
                        Rule(
                            id="rule-001",
                            name="Clear Coverage Boost",
                            priority=1,
                            conditions=ConditionGroup(
                                operator="AND",
                                criteria=[
                                    Condition(
                                        field="coverage.coverage_applicability",
                                        operator="equals",
                                        value="Applicable"
                                    )
                                ]
                            ),
                            adjustment=Adjustment(
                                type="add",
                                value=10
                            ),
                            enabled=True
                        )
                    ],
                    min_value=0,
                    max_value=100
                )
            }
        )

        engine = RuleEngine()
        engine.config = config

        result = engine.evaluate_metric("settlement_likelihood", self.sample_claim)

        assert result is not None
        assert result["score"] == 85  # 75 + 10
        assert result["base_score"] == 75
        assert len(result["adjustments"]) == 1
        assert result["adjustments"][0]["value"] == 10
        assert "Clear Coverage Boost" in result["factors"][0]

    def test_evaluate_metric_with_non_matching_rule(self):
        """Test evaluating a metric with a rule that doesn't match"""
        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T12:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True,
                    base_score=75,
                    rules=[
                        Rule(
                            id="rule-001",
                            name="Coverage Issue Penalty",
                            priority=1,
                            conditions=ConditionGroup(
                                operator="AND",
                                criteria=[
                                    Condition(
                                        field="coverage.coverage_applicability",
                                        operator="equals",
                                        value="Not Applicable"  # Won't match our sample
                                    )
                                ]
                            ),
                            adjustment=Adjustment(
                                type="subtract",
                                value=15
                            ),
                            enabled=True
                        )
                    ],
                    min_value=0,
                    max_value=100
                )
            }
        )

        engine = RuleEngine()
        engine.config = config

        result = engine.evaluate_metric("settlement_likelihood", self.sample_claim)

        assert result is not None
        assert result["score"] == 75  # No adjustment
        assert len(result["adjustments"]) == 0

    def test_evaluate_metric_clamping_max(self):
        """Test that scores are clamped to max_value"""
        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T12:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True,
                    base_score=95,
                    rules=[
                        Rule(
                            id="rule-001",
                            name="Big Boost",
                            priority=1,
                            conditions=ConditionGroup(
                                operator="AND",
                                criteria=[
                                    Condition(
                                        field="coverage.coverage_applicability",
                                        operator="equals",
                                        value="Applicable"
                                    )
                                ]
                            ),
                            adjustment=Adjustment(
                                type="add",
                                value=20  # Would push to 115
                            ),
                            enabled=True
                        )
                    ],
                    min_value=0,
                    max_value=100
                )
            }
        )

        engine = RuleEngine()
        engine.config = config

        result = engine.evaluate_metric("settlement_likelihood", self.sample_claim)

        assert result is not None
        assert result["score"] == 100  # Clamped to max

    def test_evaluate_all_metrics(self):
        """Test evaluating all metrics"""
        engine = RuleEngine()
        results = engine.evaluate_all_metrics(self.sample_claim)

        assert "settlement_likelihood" in results
        assert "customer_satisfaction" in results
        assert results["settlement_likelihood"]["score"] == 75
        assert results["customer_satisfaction"]["score"] == 80


def test_schema_validation():
    """Test that Pydantic schema validation works"""
    # Valid rule should not raise
    rule = Rule(
        id="test-001",
        name="Test Rule",
        priority=1,
        conditions=ConditionGroup(
            operator="AND",
            criteria=[
                Condition(
                    field="test.field",
                    operator="equals",
                    value="test"
                )
            ]
        ),
        adjustment=Adjustment(
            type="add",
            value=10
        )
    )
    assert rule.id == "test-001"

    # Invalid operator should raise
    with pytest.raises(Exception):
        Condition(
            field="test.field",
            operator="invalid_operator",
            value="test"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
