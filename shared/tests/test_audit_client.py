import unittest
from unittest.mock import patch, MagicMock
import asyncio
from shared.src.audit_client import AuditClient


class TestAuditClient(unittest.TestCase):
    def setUp(self):
        self.audit_client = AuditClient()
    
    @patch('shared.src.audit_client.httpx.AsyncClient')
    def test_log_action_success(self, mock_httpx_client):
        # Mock HTTP client
        mock_client_instance = MagicMock()
        mock_httpx_client.return_value = mock_client_instance
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_client_instance.post.return_value = mock_response
        
        # Test data
        user_id = "user123"
        action = "CREATE_RULE"
        resource_type = "rule"
        resource_id = "rule456"
        details = {"rule_name": "Test Rule"}
        
        # Run the test
        asyncio.run(self.audit_client.log_action(
            user_id, action, resource_type, resource_id, details
        ))
        
        # Verify HTTP call was made
        mock_client_instance.post.assert_called_once()
    
    @patch('shared.src.audit_client.httpx.AsyncClient')
    def test_log_action_with_network_error(self, mock_httpx_client):
        # Mock HTTP client to raise an