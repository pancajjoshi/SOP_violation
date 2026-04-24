from fastapi import FastAPI
from src.api.rule_routes import router as rule_router
from src.database import engine, Base
import os

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Rule Builder Service")

app.include_router(rule_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
