from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class ViolationBase(BaseModel):
    id: int
    file_id: str
    rule_id: str
    rule_name: str
    description: str
    severity: int
    field_name: Optional[str]
    field_value: Optional[str]
    created_at: datetime

class ViolationTableItem(ViolationBase):
    filename: str

class ViolationTrendItem(BaseModel):
    date: str
    count: int
    severity: int

class ViolationTableResponse(BaseModel):
    violations: List[ViolationTableItem]
    total: int

class ViolationTrendResponse(BaseModel):
    trends: List[ViolationTrendItem]
