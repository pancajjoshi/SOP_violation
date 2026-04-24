import pandas as pd
from typing import List, Dict, Any
from src.models.violation import Violation
from rule_service.src.models.rule_schema import RuleCondition, RuleOperator, RuleGroup, LogicalOperator


class RuleProcessor:
    def __init__(self):
        pass
    
    def process_file_against_rules(self, df: pd.DataFrame, rules: List[Dict[str, Any]]) -> List[Violation]:
        """Process a DataFrame against a list of rules and return violations"""
        violations = []
        
        for rule in rules:
            rule_id = rule.get('id', 'unknown')
            rule_name = rule.get('name', 'Unnamed Rule')
            conditions = rule.get('conditions', {})
            severity = rule.get('severity', 1)
            
            # Convert conditions to RuleGroup model
            rule_group = RuleGroup(**conditions)
            
            # Check each row against the rule
            for index, row in df.iterrows():
                if self._evaluate_rule_group(row, rule_group):
                    # Create violation for each field that triggered the rule
                    for condition in self._get_all_conditions(rule_group):
                        field_value = row.get(condition.field, None)
                        violation = Violation(
                            file_id="temp_file_id",  # This will be set by the caller
                            rule_id=rule_id,
                            rule_name=rule_name,
                            description=f"Rule '{rule_name}' violated on field '{condition.field}' with value '{field_value}'",
                            severity=severity,
                            field_name=condition.field,
                            field_value=str(field_value) if field_value is not None else None
                        )
                        violations.append(violation)
        
        return violations
    
    def _evaluate_rule_group(self, row: pd.Series, rule_group: RuleGroup) -> bool:
        """Evaluate a rule group against a data row"""
        results = []
        
        for condition in rule_group.conditions:
            if isinstance(condition, RuleGroup):
                results.append(self._evaluate_rule_group(row, condition))
            else:  # RuleCondition
                results.append(self._evaluate_condition(row, condition))
        
        if rule_group.operator == LogicalOperator.AND:
            return all(results)
        else:  # OR
            return any(results)
    
    def _evaluate_condition(self, row: pd.Series, condition: RuleCondition) -> bool:
        """Evaluate a single condition against a data row"""
        field_value = row.get(condition.field, None)
        
        # Handle None values
        if field_value is None:
            return False
        
        operator = condition.operator
        expected_value = condition.value
        
        try:
            if operator == RuleOperator.EQUALS:
                return str(field_value) == str(expected_value)
            elif operator == RuleOperator.NOT_EQUALS:
                return str(field_value) != str(expected_value)
            elif operator == RuleOperator.CONTAINS:
                return str(expected_value) in str(field_value)
            elif operator == RuleOperator.GREATER_THAN:
                return float(field_value) > float(expected_value)
            elif operator == RuleOperator.LESS_THAN:
                return float(field_value) < float(expected_value)
            elif operator == RuleOperator.IN_LIST:
                return str(field_value) in [str(v) for v in expected_value]
            elif operator == RuleOperator.NOT_IN_LIST:
                return str(field_value) not in [str(v) for v in expected_value]
            elif operator == RuleOperator.REGEX_MATCH:
                import re
                return bool(re.match(str(expected_value), str(field_value)))
            else:
                return False
        except (ValueError, TypeError):
            # If conversion fails, return False
            return False
    
    def _get_all_conditions(self, rule_group: RuleGroup) -> List[RuleCondition]:
        """Recursively get all conditions from a rule group"""
        conditions = []
        for item in rule_group.conditions:
            if isinstance(item, RuleCondition):
                conditions.append(item)
            else:  # RuleGroup
                conditions.extend(self._get_all_conditions(item))
        return conditions
