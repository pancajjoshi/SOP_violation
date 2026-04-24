from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from src.models.violation import Violation

class ViolationResponse(BaseModel):
    id: int
    file_id: str
    rule_id: str
    rule_name: str
    description: str
    severity: int
    field_name: Optional[str]
    field_value: Optional[str]
    created_at: datetime
    
    class Config:
        orm_mode = True

class ViolationFilter(BaseModel):
    rule_id: Optional[str] = None
    rule_name: Optional[str] = None
    severity: Optional[int] = None
    field_name: Optional[str] = None
    file_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    class Config:
        orm_mode = True
