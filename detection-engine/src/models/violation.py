from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Violation(Base):
    __tablename__ = 'violations'
    
    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(String, ForeignKey('processed_files.id'), nullable=False, index=True)  # Added index
    rule_id = Column(String, nullable=False, index=True)  # Added index
    rule_name = Column(String, nullable=False)
    description = Column(Text)
    severity = Column(Integer, index=True)  # Added index
    field_name = Column(String)
    field_value = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)  # Added index
    
    # Relationship to processed file
    processed_file = relationship("ProcessedFile", back_populates="violations")
    
    # Add composite indexes for common query patterns
    __table_args__ = (
        Index('idx_violations_file_rule', 'file_id', 'rule_id'),
        Index('idx_violations_severity_created', 'severity', 'created_at'),
    )

class ProcessedFile(Base):
    __tablename__ = 'processed_files'
    
    id = Column(String, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    status = Column(String, nullable=False)  # processed, failed
    processed_at = Column(DateTime, default=datetime.utcnow, index=True)  # Added index
    
    # Relationship to violations
    violations = relationship("Violation", back_populates="processed_file")
