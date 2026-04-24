import unittest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from src.main import app

class TestRuleRoutes(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    
    @patch('src.api.rule_routes.get_rule_service')
    def test_create_rule_success(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_rule = MagicMock()
        mock_rule.id = 1
        mock_rule.name = "Test Rule"
        mock_rule.description = "A test rule"
        mock_rule.rule_text = "IF condition THEN action"
        mock_rule.is_active = True
        
        mock_service.get_rule_by_name.return_value = None
        mock_service.create_rule.return_value = mock_rule
        mock_get_service.return_value = mock_service
        
        rule_data = {
            "name": "Test Rule",
            "description": "A test rule",
            "rule_text": "IF condition THEN action"
        }
        
        # Act
        response = self.client.post("/rules/", json=rule_data)
        
        # Assert
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["name"], "Test Rule")
        
    @patch('src.api.rule_routes.get_rule_service')
    def test_create_rule_duplicate_name(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_rule = MagicMock()
        mock_service.get_rule_by_name.return_value = mock_rule
        mock_get_service.return_value = mock_service
        
        rule_data = {
            "name": "Existing Rule",
            "description": "A test rule",
            "rule_text": "IF condition THEN action"
        }
        
        # Act
        response = self.client.post("/rules/", json=rule_data)
        
        # Assert
        self.assertEqual(response.status_code, 400)
        self.assertIn("already exists", response.json()["detail"])
        
    @patch('src.api.rule_routes.get_rule_service')
    def test_get_rule_success(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_rule = MagicMock()
        mock_rule.id = 1
        mock_rule.name = "Test Rule"
        mock_rule.description = "A test rule"
        mock_rule.rule_text = "IF condition THEN action"
        mock_rule.is_active = True
        
        mock_service.get_rule_by_id.return_value = mock_rule
        mock_get_service.return_value = mock_service
        
        # Act
        response = self.client.get("/rules/1")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], 1)
        
    @patch('src.api.rule_routes.get_rule_service')
    def test_get_rule_not_found(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_service.get_rule_by_id.return_value = None
        mock_get_service.return_value = mock_service
        
        # Act
        response = self.client.get("/rules/999")
        
        # Assert
        self.assertEqual(response.status_code, 404)
        
    @patch('src.api.rule_routes.get_rule_service')
    def test_update_rule_success(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_rule = MagicMock()
        mock_rule.id = 1
        mock_rule.name = "Updated Rule"
        mock_rule.description = "An updated rule"
        mock_rule.rule_text = "IF new_condition THEN new_action"
        mock_rule.is_active = False
        
        mock_service.update_rule.return_value = mock_rule
        mock_get_service.return_value = mock_service
        
        update_data = {
            "name": "Updated Rule",
            "description": "An updated rule",
            "rule_text": "IF new_condition THEN new_action",
            "is_active": False
        }
        
        # Act
        response = self.client.put("/rules/1", json=update_data)
        
        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Updated Rule")
        
    @patch('src.api.rule_routes.get_rule_service')
    def test_update_rule_not_found(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_service.update_rule.return_value = None
        mock_get_service.return_value = mock_service
        
        update_data = {
            "name": "Updated Rule"
        }
        
        # Act
        response = self.client.put("/rules/999", json=update_data)
        
        # Assert
        self.assertEqual(response.status_code, 404)
        
    @patch('src.api.rule_routes.get_rule_service')
    def test_delete_rule_success(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_service.delete_rule.return_value = True
        mock_get_service.return_value = mock_service
        
        # Act
        response = self.client.delete("/rules/1")
        
        # Assert
        self.assertEqual(response.status_code, 204)
        
    @patch('src.api.rule_routes.get_rule_service')
    def test_delete_rule_not_found(self, mock_get_service):
        # Arrange
        mock_service = MagicMock()
        mock_service.delete_rule.return_value = False
        mock_get_service.return_value = mock_service
        
        # Act
        response = self.client.delete("/rules/999")
        
        # Assert
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()
