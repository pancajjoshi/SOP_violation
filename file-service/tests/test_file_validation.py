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

class TestFileValidation(unittest.TestCase):
    def setUp(self):
        # Create a temporary valid CSV file for testing
        self.valid_csv = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        self.valid_csv.write(b"name,age\nJohn,30\nJane,25")
        self.valid_csv.close()
        
        # Create a temporary invalid/corrupted CSV file
        self.invalid_csv = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        self.invalid_csv.write(b"name,age\nJohn,30\nJane,")
        self.invalid_csv.close()
        
        # Create a temporary empty file
        self.empty_file = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        self.empty_file.close()
    
    def tearDown(self):
        # Clean up temporary files
        os.unlink(self.valid_csv.name)
        os.unlink(self.invalid_csv.name)
        os.unlink(self.empty_file.name)
        
        # Clean up test database
        db = TestSessionLocal()
        db.query(FileMetadata).delete()
        db.commit()
        db.close()
    
    @patch('src.main.minio_client')
    def test_upload_valid_csv_file_success(self, mock_minio):
        # Mock MinIO client
        mock_minio.put_object.return_value = None
        mock_minio.bucket_exists.return_value = True
        
        with open(self.valid_csv.name, 'rb') as f:
            response = client.post(
                "/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )
        
        self.assertEqual(response.status_code, 201)
        self.assertIn("file_id", response.json())
        self.assertIn("message", response.json())
    
    @patch('src.main.minio_client')
    def test_upload_invalid_file_format(self, mock_minio):
        # Mock MinIO client
        mock_minio.bucket_exists.return_value = True
        
        with open(self.valid_csv.name, 'rb') as f:
            response = client.post(
                "/upload",
                files={"file": ("test.txt", f, "text/plain")}
            )
        
        self.assertEqual(response.status_code, 400)
        self.assertIn("Invalid file format", response.json()["detail"])
    
    @patch('src.main.minio_client')
    def test_upload_corrupted_csv_file(self, mock_minio):
        # Mock MinIO client
        mock_minio.bucket_exists.return_value = True
        
        with open(self.invalid_csv.name, 'rb') as f:
            response = client.post(
                "/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )
        
        self.assertEqual(response.status_code, 400)
        self.assertIn("File format is invalid or corrupted", response.json()["detail"])
    
    @patch('src.main.minio_client')
    def test_upload_empty_file(self, mock_minio):
        # Mock MinIO client
        mock_minio.bucket_exists.return_value = True
        
        with open(self.empty_file.name, 'rb') as f:
            response = client.post(
                "/upload",
                files={"file": ("test.csv", f, "text/csv")}
            )
        
        self.assertEqual(response.status_code, 400)
        self.assertIn("File is empty or corrupted", response.json()["detail"])

if __name__ == "__main__":
    unittest.main()
