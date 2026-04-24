import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app, Base, FileMetadata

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

class TestStreamingValidation(unittest.TestCase):
    def setUp(self):
        # Create a temporary file for testing
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        self.temp_file.write(b"name,age\nJohn,30\nJane,25\n,invalid\nBob,abc")
        self.temp_file.close()
        
        # Add test file metadata to database
        self.db = TestSessionLocal()
        self.test_file_id = "test-file-id-123"
        metadata = FileMetadata(
            filename="test.csv",
            file_id=self.test_file_id,
            content_type="text/csv",
            size=os.path.getsize(self.temp_file.name),
            uploaded_by="test@example.com"
        )
        self.db.add(metadata)
        self.db.commit()
    
    def tearDown(self):
        # Clean up temporary file
        os.unlink(self.temp_file.name)
        
        # Clean up test database
        self.db.query(FileMetadata).delete()
        self.db.commit()
        self.db.close()
    
    @patch('src.main.minio_client')
    def test_validate_file_streaming_success(self, mock_minio):
        # Mock MinIO client to return our test file
        with open(self.temp_file.name, 'rb') as f:
            mock_minio.get_object.return_value = f
            
            response = client.get(f"/validate/{self.test_file_id}")
            
            self.assertEqual(response.status_code, 200)
            data = response.json()
            
            self.assertEqual(data["file_id"], self.test_file_id)
            self.assertEqual(data["filename"], "test.csv")
            self.assertEqual(data["total_rows"], 4)
            self.assertFalse(data["is_valid"])
            
            # Check that validation errors were detected
            self.assertGreater(len(data["validation_errors"]), 0)
    
    def test_validate_file_streaming_not_found(self):
        response = client.get("/validate/non-existent-file-id")
        
        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertEqual(data["detail"], "File not found")
    
    @patch('src.main.minio_client')
    def test_validate_file_streaming_minio_error(self, mock_minio):
        # Mock MinIO client to raise an exception
        mock_minio.get_object.side_effect = Exception("MinIO error")
        
        response = client.get(f"/validate/{self.test_file_id}")
        
        self.assertEqual(response.status_code, 500)
        data = response.json()
        self.assertEqual(data["detail"], "Failed to validate file")

if __name__ == '__main__':
    unittest.main()
