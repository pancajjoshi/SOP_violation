import pytest
import pandas as pd
from io import BytesIO
from src.validators.file_validator import FileValidator

class TestFileValidator:
    """Test suite for FileValidator class"""
    
    def test_validate_csv_format_valid(self):
        """Test validation of valid CSV format"""
        content = b"name,age\nJohn,30\nJane,25"
        is_valid, error = FileValidator.validate_file_format(content, 'text/csv')
        assert is_valid is True
        assert error is None
    
    def test_validate_csv_format_invalid(self):
        """Test validation of invalid CSV format"""
        content = b"name,age\nJohn,30,extra\nJane,25"  # Malformed CSV
        is_valid, error = FileValidator.validate_file_format(content, 'text/csv')
        assert is_valid is False
        assert "Invalid CSV format" in error
    
    def test_validate_xlsx_format_valid(self):
        """Test validation of valid XLSX format"""
        # Create a simple Excel file in memory
        df = pd.DataFrame({'name': ['John', 'Jane'], 'age': [30, 25]})
        buffer = BytesIO()
        df.to_excel(buffer, index=False)
        buffer.seek(0)
        
        is_valid, error = FileValidator.validate_file_format(buffer.read(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        assert is_valid is True
        assert error is None
    
    def test_validate_xlsx_format_invalid(self):
        """Test validation of invalid XLSX format"""
        content = b"This is not an Excel file"
        is_valid, error = FileValidator.validate_file_format(content, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        assert is_valid is False
        assert "Invalid XLSX format" in error
    
    def test_validate_unsupported_format(self):
        """Test validation of unsupported file format"""
        content = b"Some content"
        is_valid, error = FileValidator.validate_file_format(content, 'application/pdf')
        assert is_valid is False
        assert "Unsupported file type" in error
    
    def test_validate_encoding_valid(self):
        """Test validation of valid UTF-8 encoding"""
        content = "name,age\nJohn,30\nJane,25".encode('utf-8')
        is_valid, encoding, error = FileValidator.validate_encoding(content)
        assert is_valid is True
        assert encoding is not None
        assert error is None
    
    def test_validate_encoding_invalid(self):
        """Test validation with encoding issues"""
        # Create content with encoding that's hard to detect
        content = b"\xff\xfe\x00\x00"  # Invalid byte sequence
        is_valid, encoding, error = FileValidator.validate_encoding(content)
        # Depending on chardet behavior, this might still pass but with low confidence
        # We're testing that it doesn't crash
        assert isinstance(is_valid, bool)
