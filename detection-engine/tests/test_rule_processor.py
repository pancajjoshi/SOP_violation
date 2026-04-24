import unittest
import pandas as pd
from src.services.rule_processor import RuleProcessor
from rule_service.src.models.rule_schema import RuleOperator

class TestRuleProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = RuleProcessor()
    
    def test_evaluate_condition_equals(self):
        data = pd.Series({'name': 'Alice', 'age': 25})
        condition = {
            'field': 'name',
            'operator': RuleOperator.EQUALS,
            'value': 'Alice'
        }
        result = self.processor._evaluate_condition(data, condition)
        self.assertTrue(result)
    
    def test_evaluate_condition_greater_than(self):
        data = pd.Series({'name': 'Alice', 'age': 25})
        condition = {
            'field': 'age',
            'operator': RuleOperator.GREATER_THAN,
            'value': 20
        }
        result = self.processor._evaluate_condition(data, condition)
        self.assertTrue(result)
    
    def test_evaluate_condition_in_list(self):
        data = pd.Series({'country': 'US'})
        condition = {
            'field': 'country',
            'operator': RuleOperator.IN_LIST,
            'value': ['US', 'CA', 'MX']
        }
        result = self.processor._evaluate_condition(data, condition)
        self.assertTrue(result)
    
    def test_process_file_against_rules(self):
        df = pd.DataFrame({
            'name': ['Alice', 'Bob', 'Charlie'],
            'age': [25, 35, 17],
            'country': ['US', 'IR', 'CA']
        })
        
        rules = [
            {
                'id': 'rule_001',
                'name': 'Age Restriction',
                'conditions': {
                    'operator': 'less_than',
                    'value': 18,
                    'field': 'age'
                },
                'severity': 2
            }
        ]
        
        violations = self.processor.process_file_against_rules(df, rules)
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0].rule_name, 'Age Restriction')
        self.assertEqual(violations[0].field_name, 'age')
        self.assertEqual(violations[0].field_value, '17')
