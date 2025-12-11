"""
Rule Configuration Schema

Pydantic models for rule-based metric configuration.
"""

from pydantic import BaseModel, Field
from typing import List, Literal, Any, Optional


class Condition(BaseModel):
    """
    A single condition that evaluates a claim field against a value.

    Examples:
        - Field "coverage.coverage_applicability" equals "Applicable"
        - Field "evidence.key_facts.length" greater_than 5
    """
    field: str = Field(..., description="Dot-notation path to claim field (e.g., 'coverage.coverage_applicability')")
    operator: Literal[
        "equals",
        "not_equals",
        "greater_than",
        "less_than",
        "greater_than_or_equal",
        "less_than_or_equal",
        "contains",
        "in_array"
    ] = Field(..., description="Comparison operator")
    value: Any = Field(..., description="Value to compare against")

    class Config:
        json_schema_extra = {
            "example": {
                "field": "coverage.coverage_applicability",
                "operator": "equals",
                "value": "Applicable"
            }
        }


class ConditionGroup(BaseModel):
    """
    A group of conditions combined with AND/OR logic.

    Examples:
        - ALL conditions must match (AND)
        - ANY condition must match (OR)
    """
    operator: Literal["AND", "OR"] = Field(..., description="Logical operator combining criteria")
    criteria: List[Condition] = Field(..., min_length=1, description="List of conditions to evaluate")

    class Config:
        json_schema_extra = {
            "example": {
                "operator": "AND",
                "criteria": [
                    {
                        "field": "coverage.coverage_applicability",
                        "operator": "equals",
                        "value": "Applicable"
                    }
                ]
            }
        }


class Adjustment(BaseModel):
    """
    An adjustment to apply to a metric score when a rule matches.

    Types:
        - add: Add value to current score
        - subtract: Subtract value from current score
        - multiply: Multiply current score by value
        - set: Set score to absolute value
        - percentage: Adjust by percentage (e.g., 10 = +10%)
    """
    type: Literal["add", "subtract", "multiply", "set", "percentage"] = Field(
        ..., description="Type of adjustment"
    )
    value: float = Field(..., description="Adjustment value")

    class Config:
        json_schema_extra = {
            "example": {
                "type": "add",
                "value": 10
            }
        }


class Rule(BaseModel):
    """
    A rule that conditionally adjusts a metric score.

    When the conditions are met, the adjustment is applied to the metric score.
    Rules are evaluated in priority order (lower number = higher priority).
    """
    id: str = Field(..., description="Unique rule identifier")
    name: str = Field(..., description="Human-readable rule name")
    priority: int = Field(..., ge=1, description="Execution priority (lower number = higher priority)")
    conditions: ConditionGroup = Field(..., description="Conditions that must be met for rule to fire")
    adjustment: Adjustment = Field(..., description="Adjustment to apply when conditions match")
    enabled: bool = Field(default=True, description="Whether this rule is active")

    class Config:
        json_schema_extra = {
            "example": {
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
                },
                "enabled": True
            }
        }


class MetricConfig(BaseModel):
    """
    Configuration for a single metric (e.g., settlement_likelihood).

    Attributes:
        enabled: Whether this metric is actively evaluated
        base_score: Starting score before any rules are applied
        rules: List of rules that can adjust the score
        min_value: Minimum allowed score (after all adjustments)
        max_value: Maximum allowed score (after all adjustments)
    """
    enabled: bool = Field(default=True, description="Whether this metric is enabled")
    base_score: float = Field(..., ge=0, le=100, description="Base score before rules are applied")
    rules: List[Rule] = Field(default_factory=list, description="Rules that can adjust this metric")
    min_value: float = Field(default=0, description="Minimum allowed score")
    max_value: float = Field(default=100, description="Maximum allowed score")

    class Config:
        json_schema_extra = {
            "example": {
                "enabled": True,
                "base_score": 75,
                "rules": [],
                "min_value": 0,
                "max_value": 100
            }
        }


class RuleConfiguration(BaseModel):
    """
    Complete rule configuration for all metrics.

    This is the top-level configuration stored in metric_rules.json.
    """
    version: str = Field(..., description="Configuration version")
    last_updated: str = Field(..., description="ISO timestamp of last update")
    metrics: dict[str, MetricConfig] = Field(..., description="Configuration for each metric")

    class Config:
        json_schema_extra = {
            "example": {
                "version": "1.0",
                "last_updated": "2025-12-10T12:00:00Z",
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
        }
