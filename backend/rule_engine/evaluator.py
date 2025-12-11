"""
Condition Evaluator

Evaluates rule conditions against claim data.
Supports nested field access, multiple operators, and AND/OR logic.
"""

from typing import Any, Dict


class ConditionEvaluator:
    """
    Evaluates rule conditions against claim data.

    Supports:
    - Nested field access via dot notation (e.g., "coverage.coverage_applicability")
    - Multiple comparison operators (equals, greater_than, contains, etc.)
    - AND/OR logical operators for combining conditions
    """

    def evaluate_condition(self, condition: Dict, claim_data: Dict) -> bool:
        """
        Evaluate a single condition against claim data.

        Args:
            condition: Condition dict with 'field', 'operator', 'value'
            claim_data: Claim data dict to evaluate against

        Returns:
            True if condition matches, False otherwise

        Example:
            condition = {
                "field": "coverage.coverage_applicability",
                "operator": "equals",
                "value": "Applicable"
            }
            result = evaluator.evaluate_condition(condition, claim_data)
        """
        field_value = self.get_field_value(condition['field'], claim_data)
        target_value = condition['value']
        operator = condition['operator']

        return self.apply_operator(operator, field_value, target_value)

    def get_field_value(self, field_path: str, claim_data: Dict) -> Any:
        """
        Extract value from nested claim data using dot notation.

        Args:
            field_path: Dot-separated path (e.g., "coverage.coverage_applicability")
            claim_data: Nested claim data dictionary

        Returns:
            Value at the specified path, or None if not found

        Examples:
            get_field_value("coverage.coverage_applicability", data)
            get_field_value("evidence.key_facts.length", data)
        """
        keys = field_path.split('.')
        value = claim_data

        for key in keys:
            if value is None:
                return None

            if isinstance(value, dict):
                # Special handling for .length on arrays
                if key == 'length' and not isinstance(value, dict):
                    return None
                value = value.get(key)
            elif isinstance(value, list):
                # Handle .length for lists
                if key == 'length':
                    return len(value)
                # Try to convert key to index for list access
                try:
                    index = int(key)
                    value = value[index] if 0 <= index < len(value) else None
                except (ValueError, IndexError):
                    return None
            else:
                return None

        return value

    def apply_operator(self, operator: str, field_value: Any, target_value: Any) -> bool:
        """
        Apply comparison operator to field value and target value.

        Args:
            operator: One of the supported operators
            field_value: Actual value from claim data
            target_value: Expected value from rule condition

        Returns:
            True if comparison matches, False otherwise

        Supported Operators:
            - equals: field_value == target_value
            - not_equals: field_value != target_value
            - greater_than: field_value > target_value
            - less_than: field_value < target_value
            - greater_than_or_equal: field_value >= target_value
            - less_than_or_equal: field_value <= target_value
            - contains: target_value in str(field_value)
            - in_array: field_value in target_value
        """
        # Null handling: if field doesn't exist, condition fails
        if field_value is None:
            return False

        try:
            if operator == "equals":
                return field_value == target_value

            elif operator == "not_equals":
                return field_value != target_value

            elif operator == "greater_than":
                return float(field_value) > float(target_value)

            elif operator == "less_than":
                return float(field_value) < float(target_value)

            elif operator == "greater_than_or_equal":
                return float(field_value) >= float(target_value)

            elif operator == "less_than_or_equal":
                return float(field_value) <= float(target_value)

            elif operator == "contains":
                return target_value in str(field_value)

            elif operator == "in_array":
                if not isinstance(target_value, list):
                    return False
                return field_value in target_value

            else:
                # Unknown operator - fail safely
                return False

        except (ValueError, TypeError):
            # Type conversion or comparison failed - fail safely
            return False

    def evaluate_condition_group(self, group: Dict, claim_data: Dict) -> bool:
        """
        Evaluate a group of conditions with AND/OR logic.

        Args:
            group: ConditionGroup dict with 'operator' and 'criteria'
            claim_data: Claim data to evaluate against

        Returns:
            True if group matches, False otherwise

        Examples:
            # AND: All conditions must match
            group = {
                "operator": "AND",
                "criteria": [
                    {"field": "coverage.coverage_applicability", "operator": "equals", "value": "Applicable"},
                    {"field": "evidence.key_facts.length", "operator": "greater_than", "value": 3}
                ]
            }

            # OR: Any condition must match
            group = {
                "operator": "OR",
                "criteria": [
                    {"field": "triage.complexity", "operator": "equals", "value": "High"},
                    {"field": "intake.structured_claim.estimated_severity", "operator": "equals", "value": "High"}
                ]
            }
        """
        results = [
            self.evaluate_condition(criterion, claim_data)
            for criterion in group['criteria']
        ]

        if group['operator'] == "AND":
            return all(results)
        else:  # OR
            return any(results)
