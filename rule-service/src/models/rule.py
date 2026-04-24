from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Rule(Base):
    __tablename__ = 'rules'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)  # Added index
    description = Column(Text)
    rule_text = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True, index=True)  # Added index
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Composite index for common query patterns
    __table_args__ = (
        Index('idx_rules_active_name', 'is_active', 'name'),
    )
