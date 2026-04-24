import csv
import chardet
import pandas as pd
from typing import Tuple, Optional
from io import StringIO, BytesIO


class FileValidator:
    """Validator for uploaded files ensuring correct format and encoding"""
    
    SUPPORTED_MIME_TYPES = {
        'text/csv': 'csv',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'xlsx',
        'application/vnd.ms-excel': 'xls'
    }
    
    @staticmethod
    def validate_file_format(file_content: bytes, mime_type: str) -> Tuple[bool, Optional[str]]:
        """
        Validate that the file is in a supported format (CSV/XLSX)
        
        Args:
            file_content: Raw file content as bytes
            mime_type: MIME type of the file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if mime_type not in FileValidator.SUPPORTED_MIME_TYPES:
            return False, f"Unsupported file type: {mime_type}"
            
        file_type = FileValidator.SUPPORTED_MIME_TYPES[mime_type]
        
        try:
            if file_type == 'csv':
                # Try to parse as CSV
                decoded_content = file_content.decode('utf-8')
                reader = csv.reader(StringIO(decoded_content))
                next(reader)  # Try to read first row
            elif file_type in ('xlsx', 'xls'):
                # Try to parse as Excel
                pd.read_excel(BytesIO(file_content), nrows=1)
                
            return True, None
        except Exception as e:
            return False, f"Invalid {file_type.upper()} format: {str(e)}"
    
    @staticmethod
    def validate_encoding(file_content: bytes) -> Tuple[bool, str, Optional[str]]:
        """
        Validate file encoding
        
        Args:
            file_content: Raw file content as bytes
            
        Returns:
            Tuple of (is_valid, detected_encoding, error_message)
        """
        try:
            # Detect encoding
            detection = chardet.detect(file_content)
            encoding = detection['encoding']
            confidence = detection['confidence']
            
            # Check if confidence is high enough
            if confidence < 0.7:
                return False, encoding, f"Low confidence in encoding detection: {confidence}"
                
            # Try to decode with detected encoding
            file_content.decode(encoding)
            
            return True, encoding, None
        except Exception as e:
            return False, "unknown", f"Encoding validation failed: {str(e)}"
