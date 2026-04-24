from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from src.services.rule_service import RuleService
from src.models.rule import Rule
from src.database import get_db
from pydantic import BaseModel, validator
from typing import List, Optional

class RuleCreateRequest(BaseModel):
    name: str
    description: str
    rule_text: str
    
    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Name is required')
        return v.strip()
    
    @validator('rule_text')
    def rule_text_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Rule text is required')
        return v.strip()

class RuleUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    rule_text: Optional[str] = None
    is_active: Optional[bool] = None
    
    @validator('name')
    def name_must_not_be_empty(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError('Name cannot be empty')
        return v.strip() if v else v
    
    @validator('rule_text')
    def rule_text_must_not_be_empty(cls, v):
        if v is not None and (not v or not v.strip()):
            raise ValueError('Rule text cannot be empty')
        return v.strip() if v else v

class RuleResponse(BaseModel):
    id: int
    name: str
    description: str
    rule_text: str
    is_active: bool
    
    class Config:
        orm_mode = True

router = APIRouter(prefix="/rules", tags=["rules"])

def get_rule_service(db: Session = Depends(get_db)) -> RuleService:
    return RuleService(db)

@router.post("/", response_model=RuleResponse, status_code=status.HTTP_201_CREATED)
def create_rule(rule_data: RuleCreateRequest, service: RuleService = Depends(get_rule_service)):
    # Check if rule with same name already exists
    existing_rule = service.get_rule_by_name(rule_data.name)
    if existing_rule:
        raise HTTPException(status_code=400, detail="Rule with this name already exists")
    
    rule = service.create_rule(rule_data.name, rule_data.description, rule_data.rule_text)
    return rule

@router.get("/{rule_id}", response_model=RuleResponse)
def get_rule(rule_id: int, service: RuleService = Depends(get_rule_service)):
    rule = service.get_rule_by_id(rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule

@router.get("/", response_model=List[RuleResponse])
def list_rules(service: RuleService = Depends(get_rule_service)):
    return service.get_all_rules()

@router.put("/{rule_id}", response_model=RuleResponse)
def update_rule(rule_id: int, rule_data: RuleUpdateRequest, service: RuleService = Depends(get_rule_service)):
    rule = service.update_rule(
        rule_id, 
        rule_data.name, 
        rule_data.description, 
        rule_data.rule_text,
        rule_data.is_active
    )
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule

@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(rule_id: int, service: RuleService = Depends(get_rule_service)):
    success = service.delete_rule(rule_id)
    if not success:
        raise HTTPException(status_code=404, detail="Rule not found")