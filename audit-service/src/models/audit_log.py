from sqlalchemy import Column, Integer, String, DateTime, Text, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(BigInteger, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    user_id = Column(String(50), index=True)  # Can be null for system events
    action = Column(String(100), nullable=False)  # e.g., 'CREATE', 'UPDATE', 'DELETE', 'LOGIN'
    resource_type = Column(String(100), nullable=False)  # e.g., 'Rule', 'File', 'User'
    resource_id = Column(String(100))  # ID of the affected resource
    status = Column(String(20), nullable=False)  # e.g., 'SUCCESS', 'FAILURE'
    ip_address = Column(String(45))  # Supports IPv6
    user_agent = Column(Text)
    details = Column(Text)  # JSON string with additional context
    correlation_id = Column(String(100), index=True)  # For tracing related events
