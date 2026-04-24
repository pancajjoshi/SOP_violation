import pandas as pd
from typing import List, Dict, Any
import logging

class HeaderValidationError(Exception):
    """Custom exception for header validation errors"""
    pass

class HeaderValidator:
    """Validates CSV file headers against a template"""
    
    def __init__(self, template_headers: List[str]):
        self.template_headers = template_headers
        self.logger = logging.getLogger(__name__)
    
    def validate_headers(self, df: pd.DataFrame) -> bool:
        """Validate that DataFrame headers match the template
        
        Args:
            df: Pandas DataFrame with headers to validate
            
        Returns:
            bool: True if headers match template
            
        Raises:
            HeaderValidationError: If headers don't match template
        """
        # Get actual headers from DataFrame
        actual_headers = list(df.columns)
        
        # Check if all required headers are present
        missing_headers = set(self.template_headers) - set(actual_headers)
        if missing_headers:
            error_msg = f"Missing required headers: {', '.join(missing_headers)}"
            self.logger.error(error_msg)
            raise HeaderValidationError(error_msg)
        
        # Check if there are any extra headers
        extra_headers = set(actual_headers) - set(self.template_headers)
        if extra_headers:
            error_msg = f"Unexpected headers found: {', '.join(extra_headers)}"
            self.logger.error(error_msg)
            raise HeaderValidationError(error_msg)
        
        # Check order of headers
        if actual_headers != self.template_headers:
            error_msg = f"Header order mismatch. Expected: {self.template_headers}, Got: {actual_headers}"
            self.logger.error(error_msg)
            raise HeaderValidationError(error_msg)
        
        self.logger.info("Header validation passed")
        return True
