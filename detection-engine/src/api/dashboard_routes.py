from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from src.database import get_db
from src.models.violation import Violation
from src.schemas.violation_schemas import ViolationResponse, ViolationFilter
from datetime import datetime

class PaginationParams:
    def __init__(
        self,
        page: int = Query(1, ge=1),
        size: int = Query(20, le=100),
    ):
        self.page = page
        self.size = size

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/violations", response_model=dict)
def get_violations(
    filters: ViolationFilter = Depends(),
    pagination: PaginationParams = Depends(),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    db: Session = Depends(get_db)
):
    """Get paginated violations with filtering and sorting support"""
    query = db.query(Violation)
    
    # Apply filters
    if filters.rule_id:
        query = query.filter(Violation.rule_id == filters.rule_id)
    if filters.rule_name:
        query = query.filter(Violation.rule_name.contains(filters.rule_name))
    if filters.severity:
        query = query.filter(Violation.severity == filters.severity)
    if filters.field_name:
        query = query.filter(Violation.field_name == filters.field_name)
    if filters.file_id:
        query = query.filter(Violation.file_id == filters.file_id)
    if filters.start_date:
        query = query.filter(Violation.created_at >= filters.start_date)
    if filters.end_date:
        query = query.filter(Violation.created_at <= filters.end_date)
    
    # Apply sorting
    if hasattr(Violation, sort_by):
        sort_column = getattr(Violation, sort_by)
        if sort_order.lower() == "desc":
            sort_column = sort_column.desc()
        query = query.order_by(sort_column)
    else:
        query = query.order_by(Violation.created_at.desc())
    
    # Apply pagination
    total = query.count()
    violations = query.offset((pagination.page - 1) * pagination.size).limit(pagination.size).all()
    
    return {
        "data": [ViolationResponse.from_orm(v) for v in violations],
        "pagination": {
            "page": pagination.page,
            "size": pagination.size,
            "total": total,
            "pages": (total + pagination.size - 1) // pagination.size
        }
    }

@router.get("/violations/stats", response_model=dict)
def get_violation_stats(
    filters: ViolationFilter = Depends(),
    db: Session = Depends(get_db)
):
    """Get violation statistics"""
    query = db.query(Violation)
    
    # Apply filters
    if filters.rule_id:
        query = query.filter(Violation.rule_id == filters.rule_id)
    if filters.rule_name:
        query = query.filter(Violation.rule_name.contains(filters.rule_name))
    if filters.severity:
        query = query.filter(Violation.severity == filters.severity)
    if filters.field_name:
        query = query.filter(Violation.field_name == filters.field_name)
    if filters.file_id:
        query = query.filter(Violation.file_id == filters.file_id)
    if filters.start_date:
        query = query.filter(Violation.created_at >= filters.start_date)
    if filters.end_date:
        query = query.filter(Violation.created_at <= filters.end_date)
    
    # Get statistics
    total_violations = query.count()
    severity_stats = db.query(Violation.severity, func.count(Violation.id)).filter(
        Violation.id.in_(query.with_entities(Violation.id).subquery())
    ).group_by(Violation.severity).all()
    
    return {
        "total_violations": total_violations,
        "by_severity": {str(sev): count for sev, count in severity_stats}
    }
