import pytest
from pydantic import ValidationError
from src.models.rule_schema import (
    RuleDefinition, RuleCondition, RuleGroup, 
    RuleOperator, LogicalOperator, ActionType, ActionConfig
)


class TestRuleSchema:
    def test_simple_rule_validation(self):
        """Test that a simple rule with valid structure passes validation"""
        rule_data = {
            "name": "Test Rule",
            "conditions": {
                "operator": "and",
                "conditions": [
                    {
                        "field": "amount",
                        "operator": "greater_than",
                        "value": 1000
                    }
                ]
            },
            "actions": [
                {
                    "type": "flag",
                    "parameters": {
                        "reason": "High amount transaction"
                    }
                }
            ],
            "severity": 3
        }
        
        rule = RuleDefinition(**rule_data)
        assert rule.name == "Test Rule"
        assert rule.severity == 3
        
    def test_rule_with_invalid_severity(self):
        """Test that severity outside 1-5 range raises validation error"""
        rule_data = {
            "name": "Test Rule",
            "conditions": {
                "operator": "and",
                "conditions": [
                    {
                        "field": "amount",
                        "operator": "greater_than",
                        "value": 1000
                    }
                ]
            },
            "actions": [
                {
                    "type": "flag"
                }
            ],
            "severity": 10  # Invalid severity
        }
        
        with pytest.raises(ValidationError):
            RuleDefinition(**rule_data)
            
    def test_rule_without_actions(self):
        """Test that rule without actions raises validation error"""
        rule_data = {
            "name": "Test Rule",
            "conditions": {
                "operator": "and",
                "conditions": [
                    {
                        "field": "amount",
                        "operator": "greater_than",
                        "value": 1000
                    }
                ]
            },
            "actions": [],  # Empty actions
            "severity": 3
        }
        
        with pytest.raises(ValidationError):
            RuleDefinition(**rule_data)
            
    def test_rule_condition_value_validation(self):
        """Test that condition values are validated correctly for their operators"""
        # Valid IN_LIST condition
        condition_data = {
            "field": "country",
            "operator": "in_list",
            "value": ["US", "CA", "MX"]
        }
        condition = RuleCondition(**condition_data)
        assert condition.field == "country"
        
        # Invalid IN_LIST condition with non-list value
        invalid_condition_data = {
            "field": "country",
            "operator": "in_list",
            "value": "US"  # Should be a list
        }
        
        with pytest.raises(ValidationError):
            RuleCondition(**invalid_condition_data)
            
        # Invalid EQUALS condition with list value
        invalid_condition_data2 = {
            "field": "country",
            "operator": "equals",
            "value": ["US", "CA"]  # Should not be a list
        }
        
        with pytest.raises(ValidationError):
            RuleCondition(**invalid_condition_data2)
            
    def test_nested_rule_group(self):
        """Test that nested rule groups are handled correctly"""
        rule_data = {
            "name": "Complex Rule",
            "conditions": {
                "operator": "and",
                "conditions": [
                    {
                        "field": "amount",
                        "operator": "greater_than",
                        "value": 5000
                    },
                    {
                        "operator": "or",
                        "conditions": [
                            {
                                "field": "country",
                                "operator": "equals",
                                "value": "US"
                            },
                            {
                                "field": "country",
                                "operator": "equals",
                                "value": "CA"
                            }
                        ]
                    }
                ]
            },
            "actions": [
                {
                    "type": "flag"
                }
            ],
            "severity": 4
        }
        
        rule = RuleDefinition(**rule_data)
        assert isinstance(rule.conditions, RuleGroup)
        assert len(rule.conditions.conditions) == 2
        
    def test_action_config_validation(self):
        """Test that action configurations are validated correctly"""
        # Valid action with parameters
        action_data = {
            "type": "notify",
            "parameters": {
                "recipients": ["admin@example.com"]
            }
        }
        action = ActionConfig(**action_data)
        assert action.type == ActionType.NOTIFY
        
        # Valid action without parameters
        action_data2 = {
            "type": "log"
        }
        action2 = ActionConfig(**action_data2)
        assert action2.type == ActionType.LOG
        assert action2.parameters == {}