from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
import magic
from src.validators.file_validator import FileValidator
from src.services.file_processor import FileProcessor

router = APIRouter(prefix="/files", tags=["file processing"])

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and validate a CSV/XLSX file"""
    try:
        # Read file content
        content = await file.read()
        
        # Reset file pointer
        await file.seek(0)
        
        # Detect MIME type
        mime_type = magic.from_buffer(content, mime=True)
        
        # Validate file format
        is_format_valid, format_error = FileValidator.validate_file_format(content, mime_type)
        if not is_format_valid:
            raise HTTPException(status_code=400, detail=format_error)
            
        # Validate encoding
        is_encoding_valid, encoding, encoding_error = FileValidator.validate_encoding(content)
        if not is_encoding_valid:
            raise HTTPException(status_code=400, detail=encoding_error)
            
        # Process file if validation passes
        processor = FileProcessor()
        result = await processor.process_file(file)
        
        return JSONResponse(
            status_code=200,
            content={
                "message": "File uploaded and validated successfully",
                "encoding": encoding,
                "processed_rows": result.get("rows", 0)
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
