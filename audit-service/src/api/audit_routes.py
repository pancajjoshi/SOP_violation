from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.services.audit_service import AuditService
from src.database import get_db
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

class AuditLogCreateRequest(BaseModel):
    user_id: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    status: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    details: Optional[dict] = None
    correlation_id: Optional[str] = None

class AuditLogResponse(BaseModel):
    id: int
    timestamp: datetime
    user_id: Optional[str]
    action: str
    resource_type: str
    resource_id: Optional[str]
    status: str
    ip_address: Optional[str]
    user_agent: Optional[str]
    details: Optional[str]
    correlation_id: Optional[str]
    
    class Config:
        orm_mode = True

router = APIRouter(prefix="/audit", tags=["audit"])

def get_audit_service(db: Session = Depends(get_db)) -> AuditService:
    return AuditService(db)

@router.post("/logs", response_model=AuditLogResponse, status_code=201)
def create_audit_log(
    log_data: AuditLogCreateRequest, 
    service: AuditService = Depends(get_audit_service)
):
    """Create a new audit log entry"""
    try:
        log = service.log_event(
            user_id=log_data.user_id,
            action=log_data.action,
            resource_type=log_data.resource_type,
            resource_id=log_data.resource_id,
            status=log_data.status,
            ip_address=log_data.ip_address,
            user_agent=log_data.user_agent,
            details=log_data.details,
            correlation_id=log_data.correlation_id
        )
        return log
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/logs/user/{user_id}", response_model=List[AuditLogResponse])
def get_logs_by_user(
    user_id: str, 
    limit: int = 100,
    service: AuditService = Depends(get_audit_service)
):
    """Get audit logs for a specific user"""
    logs = service.get_logs_by_user(user_id, limit)
    return logs

@router.get("/logs/resource/{resource_type}/{resource_id}", response_model=List[AuditLogResponse])
def get_logs_by_resource(
    resource_type: str, 
    resource_id: str,
    service: AuditService = Depends(get_audit_service)
):
    """Get audit logs for a specific resource"""
    logs = service.get_logs_by_resource(resource_type, resource_id)
    return logs

@router.get("/logs/correlation/{correlation_id}", response_model=List[AuditLogResponse])
def get_logs_by_correlation_id(
    correlation_id: str,
    service: AuditService = Depends(get_audit_service)
):
    """Get audit logs with a specific correlation ID"""
    logs = service.get_logs_by_correlation_id(correlation_id)
    return logs
