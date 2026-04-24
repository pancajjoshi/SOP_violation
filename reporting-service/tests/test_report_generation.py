import os
import unittest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app, Base, Report

# Setup test database
test_db_url = "sqlite:///./test.db"
test_engine = create_engine(test_db_url, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)

def override_get_db():
    try:
        db = TestSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[app.dependency_overrides.get(list(app.router.dependencies)[0].dependency, lambda: None)] = override_get_db
client = TestClient(app)

class TestReportGeneration(unittest.TestCase):
    def setUp(self):
        # Clean up test database
        db = TestSessionLocal()
        db.query(Report).delete()
        db.commit()
        db.close()
    
    def tearDown(self):
        # Clean up test database
        db = TestSessionLocal()
        db.query(Report).delete()
        db.commit()
        db.close()
    
    def test_create_csv_report_success(self):
        """Test successful creation of CSV report"""
        report_data = {
            "name": "Test CSV Report",
            "data": [
                {"id": 1, "name": "John Doe", "email": "john@example.com"},
                {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}
            ],
            "format": "csv"
        }
        
        response = client.post("/reports", json=report_data)
        self.assertEqual(response.status_code, 201)
        
        data = response.json()
        self.assertEqual(data["name"], "Test CSV Report")
        self.assertEqual(data["report_type"], "csv")
    
    def test_create_pdf_report_success(self):
        """Test successful creation of PDF report"""
        report_data = {
            "name": "Test PDF Report",
            "data": [
                {"id": 1, "name": "John Doe", "email": "john@example.com"},
                {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}
            ],
            "format": "pdf"
        }
        
        response = client.post("/reports", json=report_data)
        self.assertEqual(response.status_code, 201)
        
        data = response.json()
        self.assertEqual(data["name"], "Test PDF Report")
        self.assertEqual(data["report_type"], "pdf")
    
    def test_create_report_invalid_format(self):
        """Test report creation with invalid format fails"""
        report_data = {
            "name": "Invalid Format Report",
            "data": [{"test": "data"}],
            "format": "xlsx"
        }
        
        response = client.post("/reports", json=report_data)
        self.assertEqual(response.status_code, 400)
    
    def test_get_csv_report(self):
        """Test downloading a CSV report"""
        # First create a report
        report_data = {
            "name": "Download Test Report",
            "data": [{"id": 1, "name": "Test"}],
            "format": "csv"
        }
        
        create_response = client.post("/reports", json=report_data)
        self.assertEqual(create_response.status_code, 201)
        
        report_id = create_response.json()["id"]
        
        # Then download it
        download_response = client.get(f"/reports/{report_id}")
        self.assertEqual(download_response.status_code, 200)
        self.assertIn("text/csv", download_response.headers["content-type"])
    
    def test_get_pdf_report(self):
        """Test downloading a PDF report"""
        # First create a report
        report_data = {
            "name": "Download PDF Test Report",
            "data": [{"id": 1, "name": "Test"}],
            "format": "pdf"
        }
        
        create_response = client.post("/reports", json=report_data)
        self.assertEqual(create_response.status_code, 201)
        
        report_id = create_response.json()["id"]
        
        # Then download it
        download_response = client.get(f"/reports/{report_id}")
        self.assertEqual(download_response.status_code, 200)
        self.assertIn("application/pdf", download_response.headers["content-type"])
    
    def test_get_nonexistent_report(self):
        """Test downloading a non-existent report fails"""
        response = client.get("/reports/99999")
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    unittest.main()
