from fastapi import FastAPI
from src.api.notification_routes import router as notification_router
from src.database import engine, Base
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Notification Service")

app.include_router(notification_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
