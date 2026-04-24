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

class TestFileUpload(unittest.TestCase):
    def setUp(self):
        # Create a temporary file for testing
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        self.temp_file.write(b"name,age\nJohn,30\nJane,25")
        self.temp_file.close()
    
    def tearDown(self):
        # Clean up temporary file
        os.unlink(self.temp_file.name)
        
        # Clean up test database
        db = TestSessionLocal()
        db.query(FileMetadata).delete()
        db.commit()
        db.close()
    
    @patch('src.main.minio_client')
    def test_upload_csv_file_success(self, mock_minio):
        # Mock MinIO client
        mock_minio.put_object.return_value = None
        mock_minio.bucket_exists.return_value = True
        
        with open(self.temp_file.name, 'rb') as f:
            response = client.post(
                "/upload",
                files={"file": ("test.csv", f, "text/csv")},
                data={"user_id": "test_user"}
            )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["filename"], "test.csv")
        self.assertEqual(data["content_type"], "text/csv")
        self.assertEqual(data["uploaded_by"], "test_user")
    
    @patch('src.main.minio_client')
    def test_upload_xlsx_file_success(self, mock_minio):
        # Mock MinIO client
        mock_minio.put_object.return_value = None
        mock_minio.bucket_exists.return_value = True
        
        # Create a temporary XLSX file
        xlsx_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
        xlsx_temp.close()
        
        try:
            import pandas as pd
            df = pd.DataFrame({'name': ['John', 'Jane'], 'age': [30, 25]})
            df.to_excel(xlsx_temp.name, index=False)
            
            with open(xlsx_temp.name, 'rb') as f:
                response = client.post(
                    "/upload",
                    files={"file": ("test.xlsx", f, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
                    data={"user_id": "test_user"}
                )
            
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data["filename"], "test.xlsx")
            self.assertEqual(data["content_type"], "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        finally:
            os.unlink(xlsx_temp.name)
    
    def test_upload_invalid_file_type(self):
        with open(self.temp_file.name, 'rb') as f:
            response = client.post(
                "/upload",
                files={"file": ("test.txt", f, "text/plain")},
                data={"user_id": "test_user"}
            )
        
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Invalid file type. Only CSV and Excel files are allowed.")
    
    @patch('src.main.minio_client')
    def test_upload_file_minio_error(self, mock_minio):
        # Mock MinIO client to raise an exception
        mock_minio.put_object.side_effect = Exception("MinIO error")
        mock_minio.bucket_exists.return_value = True
        
        with open(self.temp_file.name, 'rb') as f:
            response = client.post(
                "/upload",
                files={"file": ("test.csv", f, "text/csv")},
                data={"user_id": "test_user"}
            )
        
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["detail"], "Failed to upload file to storage")

if __name__ == '__main__':
    unittest.main()
