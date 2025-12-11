"""
Rule Engine

Main rule execution engine that evaluates configured rules against claim data
to compute metric scores.
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, List
from .evaluator import ConditionEvaluator
from .schema import RuleConfiguration, MetricConfig


class RuleEngine:
    """
    Rule execution engine for evaluating configurable metrics.

    The engine:
    1. Loads rule configuration from JSON
    2. Evaluates rules in priority order
    3. Applies adjustments when conditions match
    4. Returns final scores with explanations
    """

    def __init__(self, config_path: str = "backend/config/metric_rules.json"):
        """
        Initialize the rule engine.

        Args:
            config_path: Path to rule configuration JSON file
        """
        self.config_path = Path(config_path)
        self.config = self.load_config()
        self.evaluator = ConditionEvaluator()

    def load_config(self) -> RuleConfiguration:
        """
        Load rule configuration from JSON file.

        Returns:
            RuleConfiguration object

        If the config file doesn't exist, creates a default configuration.
        """
        if not self.config_path.exists():
            return self.create_default_config()

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return RuleConfiguration(**data)
        except Exception as e:
            print(f"Error loading config from {self.config_path}: {e}")
            return self.create_default_config()

    def create_default_config(self) -> RuleConfiguration:
        """
        Create default configuration matching current hardcoded behavior.

        Default scores:
        - settlement_likelihood: 75 (matches ClaimAnalytics.tsx line 396)
        - customer_satisfaction: 80 (matches ClaimAnalytics.tsx line 402)

        Returns:
            RuleConfiguration with empty rules (base scores only)
        """
        default_config = {
            "version": "1.0",
            "last_updated": datetime.utcnow().isoformat() + "Z",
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

    def evaluate_metric(self, metric_name: str, claim_data: Dict) -> Optional[Dict]:
        """
        Evaluate a single metric against claim data.

        Algorithm:
        1. Start with base_score
        2. Sort rules by priority (ascending - lower number = higher priority)
        3. For each enabled rule:
           a. Evaluate conditions
           b. If conditions match, apply adjustment
           c. Track adjustment for explanation
        4. Clamp final score to min/max range
        5. Return score + explanations

        Args:
            metric_name: Name of metric to evaluate (e.g., "settlement_likelihood")
            claim_data: Claim data dictionary with intake, coverage, evidence, triage, etc.

        Returns:
            {
                "score": 85.0,
                "base_score": 75.0,
                "adjustments": [
                    {"rule_id": "rule-001", "rule_name": "Clear Coverage Boost", "value": 10}
                ],
                "factors": [
                    "Clear Coverage Boost (+10)"
                ]
            }
            Returns None if metric is not configured or disabled.

        Example:
            result = engine.evaluate_metric("settlement_likelihood", claim_data)
            print(f"Settlement Likelihood: {result['score']}%")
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

        # Sort rules by priority (ascending - lower number = higher priority)
        sorted_rules = sorted(metric_config.rules, key=lambda r: r.priority)

        # Evaluate each rule
        for rule in sorted_rules:
            if not rule.enabled:
                continue

            # Evaluate conditions
            try:
                conditions_match = self.evaluator.evaluate_condition_group(
                    rule.conditions.model_dump(),
                    claim_data
                )
            except Exception as e:
                print(f"Error evaluating rule {rule.id}: {e}")
                continue

            if conditions_match:
                # Apply adjustment
                new_score = self.apply_adjustment(
                    current_score,
                    rule.adjustment.type,
                    rule.adjustment.value
                )

                delta = new_score - current_score
                current_score = new_score

                # Track adjustment
                adjustments.append({
                    "rule_id": rule.id,
                    "rule_name": rule.name,
                    "value": round(delta, 1)
                })

                # Generate factor text
                sign = "+" if delta >= 0 else ""
                factors.append(f"{rule.name} ({sign}{delta:.0f})")

        # Clamp to min/max
        final_score = max(
            metric_config.min_value,
            min(metric_config.max_value, current_score)
        )

        # If no rules fired, provide default factor
        if not factors:
            factors.append("Base score (no rules applied)")

        return {
            "score": round(final_score, 1),
            "base_score": metric_config.base_score,
            "adjustments": adjustments,
            "factors": factors
        }

    def apply_adjustment(self, current_score: float, adj_type: str, adj_value: float) -> float:
        """
        Apply adjustment to current score.

        Args:
            current_score: Current score value
            adj_type: Type of adjustment (add, subtract, multiply, set, percentage)
            adj_value: Adjustment value

        Returns:
            New score after adjustment

        Examples:
            apply_adjustment(75, "add", 10) -> 85
            apply_adjustment(75, "subtract", 5) -> 70
            apply_adjustment(75, "multiply", 1.2) -> 90
            apply_adjustment(75, "set", 50) -> 50
            apply_adjustment(75, "percentage", 10) -> 82.5 (75 * 1.1)
        """
        if adj_type == "add":
            return current_score + adj_value

        elif adj_type == "subtract":
            return current_score - adj_value

        elif adj_type == "multiply":
            return current_score * adj_value

        elif adj_type == "set":
            return adj_value

        elif adj_type == "percentage":
            # percentage value represents % change (e.g., 10 = +10%)
            return current_score * (1 + adj_value / 100)

        else:
            # Unknown adjustment type - return unchanged
            return current_score

    def evaluate_all_metrics(self, claim_data: Dict) -> Dict[str, Dict]:
        """
        Evaluate all enabled metrics.

        Args:
            claim_data: Claim data dictionary

        Returns:
            Dictionary mapping metric names to their evaluation results

        Example:
            results = engine.evaluate_all_metrics(claim_data)
            # {
            #     "settlement_likelihood": {
            #         "score": 85.0,
            #         "base_score": 75.0,
            #         "adjustments": [...],
            #         "factors": [...]
            #     },
            #     "customer_satisfaction": {...}
            # }
        """
        results = {}

        for metric_name in self.config.metrics:
            result = self.evaluate_metric(metric_name, claim_data)
            if result is not None:
                results[metric_name] = result

        return results

    def reload_config(self) -> None:
        """
        Reload configuration from disk.

        Useful after configuration file has been updated.
        """
        self.config = self.load_config()
