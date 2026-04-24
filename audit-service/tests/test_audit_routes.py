import unittest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.database import Base

class TestAuditRoutes(unittest.TestCase):
    def setUp(self):
        # Create a test client
        self.client = TestClient(app)
        
        # Setup test database
        self.engine = create_engine('sqlite:///:memory:')
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # Override the database dependency
        def override_get_db():
            try:
                db = self.SessionLocal()
                yield db
            finally:
                db.close()
        
        app.dependency_overrides["src.database.get_db"] = override_get_db
    
    def tearDown(self):
        app.dependency_overrides = {}
    
    def test_create_audit_log_success(self):
        # Arrange
        log_data = {
            "user_id": "user123",
            "action": "CREATE",
            "resource_type": "Rule",
            "resource_id": "rule456",
            "status": "SUCCESS",
            "ip_address": "192.168.1.1",
            "user_agent": "Mozilla/5.0",
            "details": {"field": "value"},
            "correlation_id": "corr789"
        }
        
        # Act
        response = self.client.post("/audit/logs", json=log_data)
        
        # Assert
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["user_id"], "user123")
        self.assertEqual(data["action"], "CREATE")
        self.assertEqual(data["resource_type"], "Rule")
        self.assertEqual(data["resource_id"], "rule456")
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(data["ip_address"], "192.168.1.1")
        self.assertEqual(data["correlation_id"], "corr789")
    
    def test_get_logs_by_user(self):
        # First create some logs
        log_data1 = {
            "user_id": "user123",
            "action": "CREATE",
            "resource_type": "Rule",
            "resource_id": "rule1",
            "status": "SUCCESS"
        }
        log_data2 = {
            "user_id": "user456",
            "action": "UPDATE",
            "resource_type": "Rule",
            "resource_id": "rule2",
            "status": "SUCCESS"
        }
        
        self.client.post("/audit/logs", json=log_data1)
        self.client.post("/audit/logs", json=log_data2)
        
        # Act
        response = self.client.get("/audit/logs/user/user123")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["user_id"], "user123")
    
    def test_get_logs_by_resource(self):
        # First create some logs
        log_data1 = {
            "user_id": "user123",
            "action": "CREATE",
            "resource_type": "Rule",
            "resource_id": "rule1",
            "status": "SUCCESS"
        }
        log_data2 = {
            "user_id": "user456",
            "action": "UPDATE",
            "resource_type": "Rule",
            "resource_id": "rule1",
            "status": "SUCCESS"
        }
        
        self.client.post("/audit/logs", json=log_data1)
        self.client.post("/audit/logs", json=log_data2)
        
        # Act
        response = self.client.get("/audit/logs/resource/Rule/rule1")
        
        # Assert
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        for log in data:
            self.assertEqual(log["resource_id"], "rule1")
