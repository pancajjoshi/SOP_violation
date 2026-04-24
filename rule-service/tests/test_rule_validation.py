import unittest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.database import Base, get_db

# Setup test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

class TestRuleValidation(unittest.TestCase):
    def setUp(self):
        self.db = TestingSessionLocal()
        Base.metadata.create_all(bind=engine)
    
    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(bind=engine)
    
    def test_create_rule_missing_name(self):
        response = client.post(
            "/rules/",
            json={"name": "", "description": "Test rule", "rule_text": "field equals value"}
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("Name is required", response.text)
    
    def test_create_rule_missing_rule_text(self):
        response = client.post(
            "/rules/",
            json={"name": "Test Rule", "description": "Test rule", "rule_text": ""}
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("Rule text is required", response.text)
    
    def test_create_rule_valid_data(self):
        response = client.post(
            "/rules/",
            json={"name": "Valid Rule", "description": "A valid rule", "rule_text": "field equals value"}
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["name"], "Valid Rule")
    
    def test_update_rule_empty_name(self):
        # First create a rule
        create_response = client.post(
            "/rules/",
            json={"name": "Original Rule", "description": "Original", "rule_text": "field equals value"}
        )
        self.assertEqual(create_response.status_code, 201)
        rule_id = create_response.json()["id"]
        
        # Try to update with empty name
        response = client.put(
            f"/rules/{rule_id}",
            json={"name": "", "rule_text": "updated rule text"}
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("Name cannot be empty", response.text)
    
    def test_update_rule_empty_rule_text(self):
        # First create a rule
        create_response = client.post(
            "/rules/",
            json={"name": "Original Rule", "description": "Original", "rule_text": "field equals value"}
        )
        self.assertEqual(create_response.status_code, 201)
        rule_id = create_response.json()["id"]
        
        # Try to update with empty rule text
        response = client.put(
            f"/rules/{rule_id}",
            json={"name": "Updated Rule", "rule_text": ""}
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("Rule text cannot be empty", response.text)