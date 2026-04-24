import os
import uuid
import logging
from datetime import datetime
from typing import List
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import pandas as pd
from minio import Minio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/filedb")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# MinIO setup
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "files")

minio_client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False
)

# Create bucket if it doesn't exist
if not minio_client.bucket_exists(MINIO_BUCKET):
    minio_client.make_bucket(MINIO_BUCKET)

# Database model
class FileMetadata(Base):
    __tablename__ = "file_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    file_id = Column(String, unique=True, index=True)
    content_type = Column(String)
    size = Column(Integer)
    uploaded_by = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# Import header validator
from src.validators.header_validator import HeaderValidator, HeaderValidationError

app = FastAPI(title="File Processing Service")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Define template headers for validation
TEMPLATE_HEADERS = ["name", "age", "email", "department"]

@app.post("/upload-csv/")
async def upload_csv_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    try:
        # Read file content
        contents = await file.read()
        
        # Parse CSV with pandas
        df = pd.read_csv(pd.io.common.StringIO(contents.decode('utf-8')))
        
        # Validate headers
        validator = HeaderValidator(TEMPLATE_HEADERS)
        validator.validate_headers(df)
        
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        
        # Save to MinIO
        minio_client.put_object(
            MINIO_BUCKET,
            file_id,
            pd.io.common.StringIO(contents.decode('utf-8')),
            len(contents),
            content_type=file.content_type
        )
        
        # Save metadata to database
        file_metadata = FileMetadata(
            filename=file.filename,
            file_id=file_id,
            content_type=file.content_type,
            size=len(contents),
            uploaded_by="user@example.com"  # In real implementation, get from auth context
        )
        
        db.add(file_metadata)
        db.commit()
        db.refresh(file_metadata)
        
        return {
            "filename": file.filename,
            "file_id": file_id,
            "message": "File uploaded and validated successfully"
        }
    except HeaderValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/health")
def health_check():
    return {"status": "ok"}
