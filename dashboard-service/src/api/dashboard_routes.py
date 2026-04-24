from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.services.dashboard_service import DashboardService
from src.database import get_db
from typing import List, Dict, Any

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

def get_dashboard_service(db: Session = Depends(get_db)) -> DashboardService:
    return DashboardService(db)

@router.get("/violations", response_model=List[Dict[str, Any]])
def get_violations(service: DashboardService = Depends(get_dashboard_service)):
    """Get all violations for display in table"""
    try:
        return service.get_violations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trends", response_model=Dict[str, Any])
def get_violation_trends(service: DashboardService = Depends(get_dashboard_service)):
    """Get violation trends for charting"""
    try:
        return service.get_violation_trends()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
