import unittest
import pandas as pd
from unittest.mock import patch, MagicMock
from src.main import ViolationDetectionEngine
from src.models.violation import Violation

class TestViolationDetectionEngine(unittest.TestCase):
    def setUp(self):
        with patch('src.main.SessionLocal') as mock_session:
            mock_db = MagicMock()
            mock_session.return_value = mock_db
            self.engine = ViolationDetectionEngine()
            self.engine.db = mock_db
    
    @patch('src.main.RuleProcessor')
    def test_detect_violations_success(self, mock_rule_processor):
        # Setup mock
        mock_violations = [
            Violation(
                file_id="test_file_id",
                rule_id="rule_001",
                rule_name="Test Rule",
                description="Test violation",
                severity=2,
                field_name="test_field",
                field_value="test_value"
            )
        ]
        mock_rule_processor.return_value.process_file_against_rules.return_value = mock_violations
        
        # Test data
        df = pd.DataFrame({'test': [1, 2, 3]})
        rules = [{'id': 'rule_001', 'name': 'Test Rule'}]
        
        # Run test
        violations = self.engine.detect_violations("test_file_id", "test.csv", df, rules)
        
        # Assertions
        self.assertEqual(len(violations), 1)
        self.engine.db.add.assert_called()
        self.engine.db.commit.assert_called()
    
    def test_get_violations_for_file(self):
        mock_violations = [
            Violation(file_id="test_file_id", rule_id="rule_001", rule_name="Test Rule")
        ]
        self.engine.db.query.return_value.filter.return_value.all.return_value = mock_violations
        
        violations = self.engine.get_violations_for_file("test_file_id")
        
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0].file_id, "test_file_id")
