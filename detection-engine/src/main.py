from fastapi import FastAPI
from src.api.dashboard_routes import router as dashboard_router
from src.database import engine, Base
from src.models.violation import Violation
import os

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Violation Detection Engine")

# Include routes
app.include_router(dashboard_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
