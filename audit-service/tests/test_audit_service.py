import unittest
import asyncio
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import AuditLog, AuditService


class TestAuditService(unittest.TestCase):
    def setUp(self):
        # Setup test database
        self.test_db_url = "sqlite:///./test_audit.db"
        self.test_engine = create_engine(self.test_db_url, connect_args={"check_same_thread": False})
        self.TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.test_engine)
        
        # Create tables
        AuditLog.metadata.create_all(bind=self.test_engine)
        
        # Create audit service instance
        self.audit_service = AuditService()
        self.audit_service.db = self.TestSessionLocal()
    
    def tearDown(self):
        # Clean up test database
        self.audit_service.db.close()
        AuditLog.metadata.drop_all(bind=self.test_engine)
    
    @patch('src.main.aioredis')
    def test_log_action_success(self, mock_aioredis):
        # Mock Redis connection
        mock_redis = MagicMock()
        mock_aioredis.from_url.return_value = mock_redis
        
        # Test data
        user_id = "user123"
        action = "CREATE_RULE"
        resource_type = "rule"
        resource_id = "rule456"
        details = {"rule_name": "Test Rule", "severity": 3}
        
        # Run the test
        asyncio.run(self.audit_service.log_action(
            user_id, action, resource_type, resource_id, details
        ))
        
        # Verify audit log was created
        logs = self.audit_service.db.query(AuditLog).all()
        self.assertEqual(len(logs), 1)
        log = logs[0]
        self.assertEqual(log.user_id, user_id)
        self.assertEqual(log.action, action)
        self.assertEqual(log.resource_type, resource_type)
        self.assertEqual(log.resource_id, resource_id)
        
    def test_log_action_with_optional_fields(self):
        # Test data with optional fields
        user_id = "user789"
        action = "DELETE_FILE"
        resource_type = "file"
        resource_id = "file101"
        details = {"filename": "test.csv"}
        ip_address = "192.168.1.100"
        user_agent = "Mozilla/5.0"
        
        # Run the test
        asyncio.run(self.audit_service.log_action(
            user_id, action, resource_type, resource_id, details, ip_address, user_agent
        ))
        
        # Verify audit log was created with optional fields
        logs = self.audit_service.db.query(AuditLog).all()
        self.assertEqual(len(logs), 1)
        log = logs[0]
        self.assertEqual(log.ip_address, ip_address)
        self.assertEqual(log.user_agent, user_agent)
    
    @patch('src.main.aioredis')
    def test_publish_audit_event(self, mock_aioredis):
        # Mock Redis connection
        mock_redis = MagicMock()
        mock_aioredis.from_url.return_value = mock_redis
        
        # Test data
        event_data = {
            "user_id": "user123",
            "action": "UPDATE_CORPUS",
            "resource_type": "corpus",
            "resource_id": "corpus789",
            "details": {"name": "Updated Corpus"}
        }
        
        # Run the test
        asyncio.run(self.audit_service.publish_audit_event(event_data))
        
        # Verify event was published to Redis
        mock_redis.lpush.assert_called_once_with("audit_events", str(event_data).replace("'", '"'))
