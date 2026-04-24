from fastapi import FastAPI
from src.api.dashboard_routes import router as dashboard_router
import os

dashboard_app = FastAPI(title="Dashboard Service")

dashboard_app.include_router(dashboard_router)

@dashboard_app.get("/health")
def health_check():
    return {"status": "ok"}
