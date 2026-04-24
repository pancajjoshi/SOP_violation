import os
import logging
import json
from datetime import datetime
from typing import Dict, Any
import asyncio
import aioredis
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from fastapi import FastAPI

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/auditdb")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Redis setup for message queue
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    user_id = Column(String, index=True)
    action = Column(String, index=True)
    resource_type = Column(String, index=True)
    resource_id = Column(String, index=True)
    details = Column(Text)
    ip_address = Column(String)
    user_agent = Column(String)


Base.metadata.create_all(bind=engine)


class AuditService:
    def __init__(self):
        self.db = SessionLocal()
        self.redis = None
    
    async def connect_redis(self):
        """Initialize Redis connection for message queue"""
        self.redis = aioredis.from_url(REDIS_URL, decode_responses=True)
    
    async def log_action(self, user_id: str, action: str, resource_type: str, 
                        resource_id: str, details: Dict[str, Any], 
                        ip_address: str = None, user_agent: str = None):
        """Log an action to the audit database"""
        try:
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=json.dumps(details),
                ip_address=ip_address,
                user_agent=user_agent
            )
            self.db.add(audit_log)
            self.db.commit()
            logger.info(f"Audit log created: {action} on {resource_type} by user {user_id}")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to log action: {str(e)}")
            raise
    
    async def consume_audit_events(self):
        """Consume audit events from Redis queue"""
        if not self.redis:
            await self.connect_redis()
            
        while True:
            try:
                # Blocking pop from Redis queue
                _, message = await self.redis.blpop("audit_events", timeout=5)
                if message:
                    event_data = json.loads(message)
                    await self.log_action(**event_data)
            except asyncio.CancelledError:
                logger.info("Audit event consumer cancelled")
                break
            except Exception as e:
                logger.error(f"Error consuming audit event: {str(e)}")
    
    async def publish_audit_event(self, event_data: Dict[str, Any]):
        """Publish an audit event to Redis queue"""
        if not self.redis:
            await self.connect_redis()
        
        await self.redis.lpush("audit_events", json.dumps(event_data))


# FastAPI app for health checks
app = FastAPI(title="Audit Service")

@app.get("/health")
async def health_check():
    return {"status": "ok"}


# Global audit service instance
audit_service = AuditService()

@app.on_event("startup")
async def startup_event():
    await audit_service.connect_redis()
    # Start consuming audit events in background
    asyncio.create_task(audit_service.consume_audit_events())

@app.on_event("shutdown")
async def shutdown_event():
    if audit_service.redis:
        await audit_service.redis.close()
    audit_service.db.close()
