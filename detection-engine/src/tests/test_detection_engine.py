import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime
from src.main import ViolationDetectionEngine, Violation


class TestViolationDetectionEngine(unittest.TestCase):
    def setUp(self):
        self.engine = ViolationDetectionEngine()
        # Mock the database session
        self.engine.db = MagicMock()
    
    def test_evaluate_simple_rule_match(self):
        file_data = [{'amount': 15000}]
        rule = {
            'id': 'test-rule',
            'name': 'High Value',
            'description': 'High value transaction',
            'severity': 3,
            'conditions': {
                'operator': 'and',
                'conditions': [
                    {'field': 'amount', 'operator': 'greater_than', 'value': 10000}
                ]
            }
        }
        
        violations = self.engine._evaluate_rule(file_data, rule)
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0]['severity'], 3)
        
    def test_evaluate_simple_rule_no_match(self):
        file_data = [{'amount': 5000}]
        rule = {
            'id': 'test-rule',
            'name': 'High Value',
            'description': 'High value transaction',
            'severity': 3,
            'conditions': {
                'operator': 'and',
                'conditions': [
                    {'field': 'amount', 'operator': 'greater_than', 'value': 10000}
                ]
            }
        }
        
        violations = self.engine._evaluate_rule(file_data, rule)
        self.assertEqual(len(violations), 0)
        
    def test_evaluate_complex_rule_with_or_condition(self):
        file_data = [{'country': 'KP'}]
        rule = {
            'id': 'test-rule-2',
            'name': 'Restricted Country',
            'description': 'Transaction with restricted country',
            'severity': 5,
            'conditions': {
                'operator': 'or',
                'conditions': [
                    {'field': 'country', 'operator': 'in_list', 'value': ['KP', 'IR', 'SY']}
                ]
            }
        }
        
        violations = self.engine._evaluate_rule(file_data, rule)
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0]['severity'], 5)
        
    def test_check_conditions_with_missing_field(self):
        record = {'name': 'test'}
        conditions = {
            'operator': 'and',
            'conditions': [
                {'field': 'amount', 'operator': 'greater_than', 'value': 10000}
            ]
        }
        
        result = self.engine._check_conditions(record, conditions)
        self.assertFalse(result)
        
    def test_check_conditions_with_nested_groups(self):
        record = {'amount': 15000, 'country': 'US'}
        conditions = {
            'operator': 'and',
            'conditions': [
                {
                    'operator': 'or',
                    'conditions': [
                        {'field': 'amount', 'operator': 'greater_than', 'value': 10000},
                        {'field': 'country', 'operator': 'equals', 'value': 'KP'}
                    ]
                }
            ]
        }
        
        result = self.engine._check_conditions(record, conditions)
        self.assertTrue(result)
        
    @patch('src.main.SessionLocal')
    def test_process_file(self, mock_session):
        mock_db = MagicMock()
        mock_session.return_value = mock_db
        
        file_data = [{'amount': 15000}]
        rules = [
            {
                'id': 'rule-1',
                'name': 'High Value',
                'description': 'High value transaction',
                'severity': 3,
                'conditions': {
                    'operator': 'and',
                    'conditions': [
                        {'field': 'amount', 'operator': 'greater_than', 'value': 10000}
                    ]
                }
            }
        ]
        
        # Create a new engine instance to use the mocked session
        engine = ViolationDetectionEngine()
        
        import asyncio
        loop = asyncio.get_event_loop()
        violations = loop.run_until_complete(engine.process_file('file-123', file_data, rules))
        
        self.assertEqual(len(violations), 1)
        mock_db.add.assert_called()
        mock_db.commit.assert_called()

if __name__ == '__main__':
    unittest.main()
