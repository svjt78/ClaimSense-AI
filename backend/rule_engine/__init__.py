"""
Rule Engine Module

This module provides a flexible rule-based system for configuring and evaluating
static metrics in the ClaimSense AI Risk Analytics system.

Components:
- schema.py: Pydantic models for rule configuration
- evaluator.py: Condition evaluation logic
- engine.py: Main rule execution engine
- validator.py: Rule validation logic
"""

from .engine import RuleEngine
from .schema import (
    Condition,
    ConditionGroup,
    Adjustment,
    Rule,
    MetricConfig,
    RuleConfiguration,
)

__all__ = [
    "RuleEngine",
    "Condition",
    "ConditionGroup",
    "Adjustment",
    "Rule",
    "MetricConfig",
    "RuleConfiguration",
]
