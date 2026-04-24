import unittest
import pandas as pd
from src.validators.header_validator import HeaderValidator, HeaderValidationError

class TestHeaderValidator(unittest.TestCase):
    def setUp(self):
        self.template_headers = ["name", "age", "email", "department"]
        self.validator = HeaderValidator(self.template_headers)
    
    def test_valid_headers(self):
        """Test that valid headers pass validation"""
        df = pd.DataFrame(columns=["name", "age", "email", "department"])
        self.assertTrue(self.validator.validate_headers(df))
    
    def test_missing_headers(self):
        """Test that missing headers raise validation error"""
        df = pd.DataFrame(columns=["name", "age"])
        with self.assertRaises(HeaderValidationError) as context:
            self.validator.validate_headers(df)
        self.assertIn("Missing required headers", str(context.exception))
    
    def test_extra_headers(self):
        """Test that extra headers raise validation error"""
        df = pd.DataFrame(columns=["name", "age", "email", "department", "salary"])
        with self.assertRaises(HeaderValidationError) as context:
            self.validator.validate_headers(df)
        self.assertIn("Unexpected headers found", str(context.exception))
    
    def test_wrong_order(self):
        """Test that wrong header order raises validation error"""
        df = pd.DataFrame(columns=["age", "name", "email", "department"])
        with self.assertRaises(HeaderValidationError) as context:
            self.validator.validate_headers(df)
        self.assertIn("Header order mismatch", str(context.exception))
    
    def test_empty_dataframe(self):
        """Test that empty DataFrame with correct headers passes validation"""
        df = pd.DataFrame(columns=["name", "age", "email", "department"])
        self.assertTrue(self.validator.validate_headers(df))
