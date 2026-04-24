from sqlalchemy.orm import Session
from detection_engine.src.models.violation import Violation
from typing import List, Dict, Any
from datetime import datetime, timedelta

class DashboardService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_violations(self) -> List[Dict[str, Any]]:
        """Get all violations for table display"""
        violations = self.db.query(Violation).all()
        return [
            {
                "id": v.id,
                "file_id": v.file_id,
                "rule_name": v.rule_name,
                "description": v.description,
                "severity": v.severity,
                "field_name": v.field_name,
                "field_value": v.field_value,
                "created_at": v.created_at.isoformat() if v.created_at else None
            }
            for v in violations
        ]
    
    def get_violation_trends(self) -> Dict[str, Any]:
        """Get violation trends for charting"""
        # Get violations from the last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        violations = self.db.query(Violation) \
            .filter(Violation.created_at >= thirty_days_ago) \
            .all()
        
        # Group by date
        daily_counts = {}
        for v in violations:
            date_key = v.created_at.date().isoformat()
            if date_key not in daily_counts:
                daily_counts[date_key] = 0
            daily_counts[date_key] += 1
        
        # Sort by date
        sorted_dates = sorted(daily_counts.keys())
        trend_data = {
            "dates": sorted_dates,
            "counts": [daily_counts[date] for date in sorted_dates]
        }
        
        return trend_data
