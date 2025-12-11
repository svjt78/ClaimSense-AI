"""
Rule Validator

Validates rule configurations for correctness and consistency.
"""

from typing import Dict, List
from .schema import RuleConfiguration


class RuleValidator:
    """
    Validates rule configurations to ensure they are correct and safe to execute.

    Validation checks:
    - Schema validation (handled by Pydantic)
    - Base score within min/max range
    - No duplicate rule IDs
    - No duplicate priorities (warning)
    - At least one condition per rule
    - Logical consistency
    """

    # Available claim fields for validation
    # In a production system, this could be dynamically generated from ClaimContext
    KNOWN_FIELDS = {
        "intake.structured_claim.estimated_severity",
        "intake.structured_claim.loss_type",
        "triage.complexity",
        "triage.processing_time_days",
        "coverage.coverage_applicability",
        "evidence.key_facts",
        "evidence.evidence_quality",
    }

    def validate(self, config: RuleConfiguration) -> Dict:
        """
        Validate a rule configuration.

        Args:
            config: RuleConfiguration to validate

        Returns:
            {
                "valid": True/False,
                "errors": [...],    # Blocking issues
                "warnings": [...]   # Non-blocking issues
            }

        Example:
            validator = RuleValidator()
            result = validator.validate(config)
            if result["valid"]:
                print("Config is valid!")
            else:
                print("Errors:", result["errors"])
        """
        errors = []
        warnings = []

        # Validate each metric
        for metric_name, metric_config in config.metrics.items():
            # Check base score within range
            if not (metric_config.min_value <= metric_config.base_score <= metric_config.max_value):
                errors.append({
                    "metric": metric_name,
                    "field": "base_score",
                    "message": (
                        f"Base score {metric_config.base_score} is outside "
                        f"allowed range [{metric_config.min_value}, {metric_config.max_value}]"
                    )
                })

            # Check min < max
            if metric_config.min_value >= metric_config.max_value:
                errors.append({
                    "metric": metric_name,
                    "field": "min_value/max_value",
                    "message": f"min_value ({metric_config.min_value}) must be less than max_value ({metric_config.max_value})"
                })

            # Check for duplicate rule IDs
            rule_ids = [rule.id for rule in metric_config.rules]
            if len(rule_ids) != len(set(rule_ids)):
                duplicates = [rid for rid in rule_ids if rule_ids.count(rid) > 1]
                errors.append({
                    "metric": metric_name,
                    "field": "rules",
                    "message": f"Duplicate rule IDs found: {list(set(duplicates))}"
                })

            # Check for duplicate priorities (warning only)
            priorities = [rule.priority for rule in metric_config.rules]
            if len(priorities) != len(set(priorities)):
                duplicates = [p for p in priorities if priorities.count(p) > 1]
                warnings.append({
                    "metric": metric_name,
                    "field": "rules.priority",
                    "message": (
                        f"Duplicate rule priorities found: {list(set(duplicates))}. "
                        "Rules with the same priority may execute in unpredictable order."
                    )
                })

            # Validate each rule
            for rule in metric_config.rules:
                # Check rule has at least one condition
                if not rule.conditions.criteria:
                    errors.append({
                        "metric": metric_name,
                        "rule_id": rule.id,
                        "field": "conditions",
                        "message": "Rule must have at least one condition"
                    })

                # Validate each condition
                for idx, condition in enumerate(rule.conditions.criteria):
                    # Check field exists (soft validation - warning only)
                    if condition.field not in self.KNOWN_FIELDS:
                        # Check if it's a partial match (e.g., "evidence.key_facts" is valid even if checking exact field)
                        is_partial_match = any(
                            condition.field.startswith(known_field) or known_field.startswith(condition.field)
                            for known_field in self.KNOWN_FIELDS
                        )

                        if not is_partial_match:
                            warnings.append({
                                "metric": metric_name,
                                "rule_id": rule.id,
                                "condition_index": idx,
                                "field": f"conditions.criteria[{idx}].field",
                                "message": (
                                    f"Field '{condition.field}' is not in the list of known fields. "
                                    "This condition may always evaluate to False if the field doesn't exist."
                                )
                            })

                    # Validate operator/value compatibility
                    numeric_operators = {
                        "greater_than", "less_than",
                        "greater_than_or_equal", "less_than_or_equal"
                    }

                    if condition.operator in numeric_operators:
                        # Value should be numeric for numeric operators
                        if not isinstance(condition.value, (int, float)):
                            warnings.append({
                                "metric": metric_name,
                                "rule_id": rule.id,
                                "condition_index": idx,
                                "field": f"conditions.criteria[{idx}].value",
                                "message": (
                                    f"Operator '{condition.operator}' expects a numeric value, "
                                    f"but got {type(condition.value).__name__}"
                                )
                            })

                    if condition.operator == "in_array":
                        # Value should be a list
                        if not isinstance(condition.value, list):
                            errors.append({
                                "metric": metric_name,
                                "rule_id": rule.id,
                                "condition_index": idx,
                                "field": f"conditions.criteria[{idx}].value",
                                "message": (
                                    f"Operator 'in_array' requires a list value, "
                                    f"but got {type(condition.value).__name__}"
                                )
                            })

                # Validate adjustment values
                if rule.adjustment.type in ["add", "subtract"]:
                    # Extreme adjustments might indicate error
                    if abs(rule.adjustment.value) > 100:
                        warnings.append({
                            "metric": metric_name,
                            "rule_id": rule.id,
                            "field": "adjustment.value",
                            "message": (
                                f"Adjustment value {rule.adjustment.value} seems unusually large. "
                                "Verify this is intentional."
                            )
                        })

                elif rule.adjustment.type == "multiply":
                    # Multiplier should be positive
                    if rule.adjustment.value <= 0:
                        warnings.append({
                            "metric": metric_name,
                            "rule_id": rule.id,
                            "field": "adjustment.value",
                            "message": (
                                f"Multiply adjustment with value {rule.adjustment.value} "
                                "will result in zero or negative score."
                            )
                        })

                elif rule.adjustment.type == "set":
                    # Set value should be within min/max
                    if not (metric_config.min_value <= rule.adjustment.value <= metric_config.max_value):
                        warnings.append({
                            "metric": metric_name,
                            "rule_id": rule.id,
                            "field": "adjustment.value",
                            "message": (
                                f"Set adjustment value {rule.adjustment.value} is outside "
                                f"metric range [{metric_config.min_value}, {metric_config.max_value}]"
                            )
                        })

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    def validate_and_raise(self, config: RuleConfiguration) -> None:
        """
        Validate configuration and raise exception if invalid.

        Args:
            config: RuleConfiguration to validate

        Raises:
            ValueError: If configuration is invalid

        Example:
            validator = RuleValidator()
            try:
                validator.validate_and_raise(config)
            except ValueError as e:
                print(f"Invalid config: {e}")
        """
        result = self.validate(config)

        if not result["valid"]:
            error_messages = [
                f"{err.get('metric', 'unknown')}.{err.get('field', 'unknown')}: {err.get('message', 'unknown error')}"
                for err in result["errors"]
            ]
            raise ValueError(f"Invalid rule configuration:\n" + "\n".join(error_messages))
