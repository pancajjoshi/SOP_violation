from pydantic import BaseModel, ValidationError
from typing import Type, Dict, Any
import logging

logger = logging.getLogger(__name__)


class BaseValidator:
    @staticmethod
    def validate_schema(data: Dict[str, Any], schema: Type[BaseModel]) -> BaseModel:
        """Validate data against a Pydantic schema"""
        try:
            return schema(**data)
        except ValidationError as e:
            logger.error(f"Schema validation error: {e}")
            raise e
