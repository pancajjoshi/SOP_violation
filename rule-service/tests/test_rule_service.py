import unittest
from unittest.mock import MagicMock, patch
from src.services.rule_service import RuleService
from src.models.rule import Rule
from datetime import datetime

class TestRuleService(unittest.TestCase):
    def setUp(self):
        self.mock_db = MagicMock()
        self.service = RuleService(self.mock_db)
    
    def test_create_rule(self):
        # Arrange
        name = "Test Rule"
        description = "A test rule"
        rule_text = "IF condition THEN action"
        
        expected_rule = Rule(
            id=1,
            name=name,
            description=description,
            rule_text=rule_text
        )
        
        self.mock_db.add = MagicMock()
        self.mock_db.commit = MagicMock()
        self.mock_db.refresh = MagicMock()
        
        # Act
        result = self.service.create_rule(name, description, rule_text)
        
        # Assert
        self.mock_db.add.assert_called_once()
        self.mock_db.commit.assert_called_once()
        self.mock_db.refresh.assert_called_once()
        
    def test_get_rule_by_id(self):
        # Arrange
        rule_id = 1
        expected_rule = Rule(id=rule_id, name="Test Rule", description="A test rule", rule_text="IF condition THEN action")
        
        mock_query = MagicMock()
        mock_query.filter.return_value.first.return_value = expected_rule
        self.mock_db.query.return_value = mock_query
        
        # Act
        result = self.service.get_rule_by_id(rule_id)
        
        # Assert
        self.assertEqual(result, expected_rule)
        mock_query.filter.assert_called_once()
        
    def test_get_rule_by_name(self):
        # Arrange
        name = "Test Rule"
        expected_rule = Rule(id=1, name=name, description="A test rule", rule_text="IF condition THEN action")
        
        mock_query = MagicMock()
        mock_query.filter.return_value.first.return_value = expected_rule
        self.mock_db.query.return_value = mock_query
        
        # Act
        result = self.service.get_rule_by_name(name)
        
        # Assert
        self.assertEqual(result, expected_rule)
        mock_query.filter.assert_called_once()
        
    def test_get_all_rules(self):
        # Arrange
        expected_rules = [
            Rule(id=1, name="Rule 1", description="First rule", rule_text="IF condition1 THEN action1"),
            Rule(id=2, name="Rule 2", description="Second rule", rule_text="IF condition2 THEN action2")
        ]
        
        mock_query = MagicMock()
        mock_query.all.return_value = expected_rules
        self.mock_db.query.return_value = mock_query
        
        # Act
        result = self.service.get_all_rules()
        
        # Assert
        self.assertEqual(result, expected_rules)
        mock_query.all.assert_called_once()
        
    def test_update_rule_success(self):
        # Arrange
        rule_id = 1
        existing_rule = Rule(id=rule_id, name="Old Name", description="Old description", rule_text="Old rule")
        
        self.service.get_rule_by_id = MagicMock(return_value=existing_rule)
        self.mock_db.commit = MagicMock()
        self.mock_db.refresh = MagicMock()
        
        # Act
        result = self.service.update_rule(
            rule_id,
            name="New Name",
            description="New description",
            rule_text="New rule"
        )
        
        # Assert
        self.assertEqual(result.name, "New Name")
        self.assertEqual(result.description, "New description")
        self.assertEqual(result.rule_text, "New rule")
        self.mock_db.commit.assert_called_once()
        self.mock_db.refresh.assert_called_once()
        
    def test_update_rule_not_found(self):
        # Arrange
        rule_id = 999
        self.service.get_rule_by_id = MagicMock(return_value=None)
        
        # Act
        result = self.service.update_rule(rule_id, name="New Name")
        
        # Assert
        self.assertIsNone(result)
        
    def test_delete_rule_success(self):
        # Arrange
        rule_id = 1
        existing_rule = Rule(id=rule_id, name="Test Rule", description="A test rule", rule_text="IF condition THEN action")
        
        self.service.get_rule_by_id = MagicMock(return_value=existing_rule)
        self.mock_db.delete = MagicMock()
        self.mock_db.commit = MagicMock()
        
        # Act
        result = self.service.delete_rule(rule_id)
        
        # Assert
        self.assertTrue(result)
        self.mock_db.delete.assert_called_once_with(existing_rule)
        self.mock_db.commit.assert_called_once()
        
    def test_delete_rule_not_found(self):
        # Arrange
        rule_id = 999
        self.service.get_rule_by_id = MagicMock(return_value=None)
        
        # Act
        result = self.service.delete_rule(rule_id)
        
        # Assert
        self.assertFalse(result)
        self.mock_db.delete.assert_not_called()
        self.mock_db.commit.assert_not_called()

if __name__ == '__main__':
    unittest.main()
