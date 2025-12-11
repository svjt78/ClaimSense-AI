"""
End-to-End Integration Tests for Configurable Risk Metrics

Tests the complete workflow:
1. Create/update rule configuration
2. Evaluate analytics with rules
3. Verify correct scores are returned
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from rule_engine.engine import RuleEngine
from rule_engine.schema import (
    RuleConfiguration,
    MetricConfig,
    Rule,
    ConditionGroup,
    Condition,
    Adjustment,
)
from storage import RuleStorage


class TestE2EWorkflow:
    """End-to-end workflow tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.sample_claim_high_complexity = {
            "intake": {
                "structured_claim": {
                    "estimated_severity": "High",
                    "loss_type": "Auto Accident",
                }
            },
            "triage": {"complexity": "High", "processing_time_days": 45},
            "coverage": {"coverage_applicability": "Applicable"},
            "evidence": {
                "key_facts": ["Witness", "Police report", "Photos", "Medical records"],
                "evidence_quality": 8,
            },
        }

        self.sample_claim_low_complexity = {
            "intake": {
                "structured_claim": {
                    "estimated_severity": "Low",
                    "loss_type": "Water Damage",
                }
            },
            "triage": {"complexity": "Low", "processing_time_days": 7},
            "coverage": {"coverage_applicability": "Applicable"},
            "evidence": {"key_facts": ["Photos"], "evidence_quality": 3},
        }

    def test_e2e_default_config_returns_base_scores(self):
        """Test that default config (no rules) returns base scores"""
        # Create default config
        engine = RuleEngine()
        config = engine.create_default_config()

        # Ensure no rules
        assert len(config.metrics["settlement_likelihood"].rules) == 0
        assert len(config.metrics["customer_satisfaction"].rules) == 0

        # Evaluate metrics
        results = engine.evaluate_all_metrics(self.sample_claim_high_complexity)

        # Should return base scores
        assert results["settlement_likelihood"]["score"] == 75
        assert results["customer_satisfaction"]["score"] == 80
        assert len(results["settlement_likelihood"]["adjustments"]) == 0

    def test_e2e_rule_creates_adjustment(self):
        """Test that adding a rule correctly adjusts the score"""
        # Create config with a rule
        rule = Rule(
            id="test-001",
            name="Clear Coverage Boost",
            priority=1,
            conditions=ConditionGroup(
                operator="AND",
                criteria=[
                    Condition(
                        field="coverage.coverage_applicability",
                        operator="equals",
                        value="Applicable",
                    )
                ],
            ),
            adjustment=Adjustment(type="add", value=10),
            enabled=True,
        )

        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T00:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True,
                    base_score=75,
                    rules=[rule],
                    min_value=0,
                    max_value=100,
                )
            },
        )

        engine = RuleEngine()
        engine.config = config

        # Evaluate with Applicable coverage
        result = engine.evaluate_metric(
            "settlement_likelihood", self.sample_claim_high_complexity
        )

        # Should be 75 + 10 = 85
        assert result["score"] == 85
        assert len(result["adjustments"]) == 1
        assert result["adjustments"][0]["value"] == 10
        assert "Clear Coverage Boost" in result["factors"][0]

    def test_e2e_multiple_rules_execute_in_priority_order(self):
        """Test that multiple rules execute in correct priority order"""
        rule1 = Rule(
            id="test-001",
            name="Coverage Boost",
            priority=1,
            conditions=ConditionGroup(
                operator="AND",
                criteria=[
                    Condition(
                        field="coverage.coverage_applicability",
                        operator="equals",
                        value="Applicable",
                    )
                ],
            ),
            adjustment=Adjustment(type="add", value=10),
            enabled=True,
        )

        rule2 = Rule(
            id="test-002",
            name="High Evidence Quality Boost",
            priority=2,
            conditions=ConditionGroup(
                operator="AND",
                criteria=[
                    Condition(
                        field="evidence.evidence_quality",
                        operator="greater_than",
                        value=5,
                    )
                ],
            ),
            adjustment=Adjustment(type="add", value=5),
            enabled=True,
        )

        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T00:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True,
                    base_score=75,
                    rules=[rule1, rule2],
                    min_value=0,
                    max_value=100,
                )
            },
        )

        engine = RuleEngine()
        engine.config = config

        result = engine.evaluate_metric(
            "settlement_likelihood", self.sample_claim_high_complexity
        )

        # Should be 75 + 10 + 5 = 90
        assert result["score"] == 90
        assert len(result["adjustments"]) == 2
        # Priority 1 should execute first
        assert result["adjustments"][0]["rule_name"] == "Coverage Boost"
        assert result["adjustments"][1]["rule_name"] == "High Evidence Quality Boost"

    def test_e2e_disabled_rule_not_executed(self):
        """Test that disabled rules are skipped"""
        rule = Rule(
            id="test-001",
            name="Disabled Rule",
            priority=1,
            conditions=ConditionGroup(
                operator="AND",
                criteria=[
                    Condition(
                        field="coverage.coverage_applicability",
                        operator="equals",
                        value="Applicable",
                    )
                ],
            ),
            adjustment=Adjustment(type="add", value=10),
            enabled=False,  # Disabled
        )

        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T00:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True,
                    base_score=75,
                    rules=[rule],
                    min_value=0,
                    max_value=100,
                )
            },
        )

        engine = RuleEngine()
        engine.config = config

        result = engine.evaluate_metric(
            "settlement_likelihood", self.sample_claim_high_complexity
        )

        # Should return base score (rule disabled)
        assert result["score"] == 75
        assert len(result["adjustments"]) == 0

    def test_e2e_rule_with_or_condition(self):
        """Test rule with OR conditions"""
        rule = Rule(
            id="test-001",
            name="High Severity OR High Complexity",
            priority=1,
            conditions=ConditionGroup(
                operator="OR",
                criteria=[
                    Condition(
                        field="intake.structured_claim.estimated_severity",
                        operator="equals",
                        value="High",
                    ),
                    Condition(
                        field="triage.complexity", operator="equals", value="High"
                    ),
                ],
            ),
            adjustment=Adjustment(type="add", value=5),
            enabled=True,
        )

        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T00:00:00Z",
            metrics={
                "customer_satisfaction": MetricConfig(
                    enabled=True,
                    base_score=80,
                    rules=[rule],
                    min_value=0,
                    max_value=100,
                )
            },
        )

        engine = RuleEngine()
        engine.config = config

        # Test with high complexity claim (should match via OR)
        result1 = engine.evaluate_metric(
            "customer_satisfaction", self.sample_claim_high_complexity
        )
        assert result1["score"] == 85  # 80 + 5

        # Test with low complexity claim (should not match)
        result2 = engine.evaluate_metric(
            "customer_satisfaction", self.sample_claim_low_complexity
        )
        assert result2["score"] == 80  # Base score only

    def test_e2e_clamping_to_max(self):
        """Test that scores are clamped to max_value"""
        rule = Rule(
            id="test-001",
            name="Big Boost",
            priority=1,
            conditions=ConditionGroup(
                operator="AND",
                criteria=[
                    Condition(
                        field="coverage.coverage_applicability",
                        operator="equals",
                        value="Applicable",
                    )
                ],
            ),
            adjustment=Adjustment(type="add", value=50),  # Large adjustment
            enabled=True,
        )

        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T00:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True,
                    base_score=75,
                    rules=[rule],
                    min_value=0,
                    max_value=100,  # Max is 100
                )
            },
        )

        engine = RuleEngine()
        engine.config = config

        result = engine.evaluate_metric(
            "settlement_likelihood", self.sample_claim_high_complexity
        )

        # Should be clamped to 100, not 125
        assert result["score"] == 100

    def test_e2e_different_adjustment_types(self):
        """Test different adjustment types (add, subtract, multiply, set, percentage)"""
        engine = RuleEngine()

        # Test Add
        result = engine.apply_adjustment(75, "add", 10)
        assert result == 85

        # Test Subtract
        result = engine.apply_adjustment(75, "subtract", 5)
        assert result == 70

        # Test Multiply
        result = engine.apply_adjustment(75, "multiply", 1.2)
        assert result == 90

        # Test Set
        result = engine.apply_adjustment(75, "set", 50)
        assert result == 50

        # Test Percentage
        result = engine.apply_adjustment(100, "percentage", 10)
        assert result == pytest.approx(110)  # 100 * 1.1


class TestMultipleMetrics:
    """Test evaluating multiple metrics simultaneously"""

    def test_evaluate_all_metrics(self):
        """Test evaluating both settlement_likelihood and customer_satisfaction"""
        config = RuleConfiguration(
            version="1.0",
            last_updated="2025-12-10T00:00:00Z",
            metrics={
                "settlement_likelihood": MetricConfig(
                    enabled=True, base_score=75, rules=[], min_value=0, max_value=100
                ),
                "customer_satisfaction": MetricConfig(
                    enabled=True, base_score=80, rules=[], min_value=0, max_value=100
                ),
            },
        )

        engine = RuleEngine()
        engine.config = config

        claim = {
            "intake": {"structured_claim": {"estimated_severity": "Medium"}},
            "triage": {"complexity": "Medium"},
            "coverage": {"coverage_applicability": "Applicable"},
            "evidence": {"key_facts": ["Facts"]},
        }

        results = engine.evaluate_all_metrics(claim)

        # Should return both metrics
        assert "settlement_likelihood" in results
        assert "customer_satisfaction" in results
        assert results["settlement_likelihood"]["score"] == 75
        assert results["customer_satisfaction"]["score"] == 80


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
