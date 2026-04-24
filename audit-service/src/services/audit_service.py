from sqlalchemy.orm import Session
from src.models.audit_log import AuditLog, Base
from typing import List, Optional
from datetime import datetime
import json

class AuditService:
    def __init__(self, db: Session):
        self.db = db
    
    def log_event(
        self,
        user_id: Optional[str],
        action: str,
        resource_type: str,
        resource_id: Optional[str],
        status: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        details: Optional[dict] = None,
        correlation_id: Optional[str] = None
    ) -> AuditLog:
        """Log an audit event to the database"""
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            status=status,
            ip_address=ip_address,
            user_agent=user_agent,
            details=json.dumps(details) if details else None,
            correlation_id=correlation_id
        )
        
        self.db.add(audit_log)
        self.db.commit()
        self.db.refresh(audit_log)
        return audit_log
    
    def get_logs_by_user(self, user_id: str, limit: int = 100) -> List[AuditLog]:
        """Retrieve audit logs for a specific user"""
        return self.db.query(AuditLog) \
            .filter(AuditLog.user_id == user_id) \
            .order_by(AuditLog.timestamp.desc()) \
            .limit(limit) \
            .all()
    
    def get_logs_by_resource(self, resource_type: str, resource_id: str) -> List[AuditLog]:
        """Retrieve audit logs for a specific resource"""
        return self.db.query(AuditLog) \
            .filter(AuditLog.resource_type == resource_type) \
            .filter(AuditLog.resource_id == resource_id) \
            .order_by(AuditLog.timestamp.desc()) \
            .all()
    
    def get_logs_by_correlation_id(self, correlation_id: str) -> List[AuditLog]:
        """Retrieve audit logs with a specific correlation ID"""
        return self.db.query(AuditLog) \
            .filter(AuditLog.correlation_id == correlation_id) \
            .order_by(AuditLog.timestamp.asc()) \
            .all()
