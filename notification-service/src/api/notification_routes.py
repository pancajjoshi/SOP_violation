from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from src.services.notification_service import NotificationService
from src.models.notification import Notification
from src.database import get_db
from pydantic import BaseModel
from typing import List, Optional

class NotificationCreateRequest(BaseModel):
    user_id: str
    type: str
    channel: str
    message: str
    subject: Optional[str] = None

class NotificationResponse(BaseModel):
    id: int
    user_id: str
    type: str
    channel: str
    subject: Optional[str]
    message: str
    is_read: bool
    created_at: str
    sent_at: Optional[str]
    read_at: Optional[str]
    
    class Config:
        orm_mode = True

class NotificationMarkReadRequest(BaseModel):
    notification_id: int

router = APIRouter(prefix="/notifications", tags=["notifications"])

def get_notification_service(db: Session = Depends(get_db)) -> NotificationService:
    return NotificationService(db)

@router.post("/", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
def create_notification(
    notification_data: NotificationCreateRequest, 
    service: NotificationService = Depends(get_notification_service)
):
    """Create a new notification"""
    try:
        notification = service.create_notification(
            user_id=notification_data.user_id,
            type=notification_data.type,
            channel=notification_data.channel,
            message=notification_data.message,
            subject=notification_data.subject
        )
        
        # Attempt to send the notification
        service.send_notification(notification.id)
        
        return notification
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/{user_id}", response_model=List[NotificationResponse])
def get_user_notifications(
    user_id: str,
    limit: int = 50,
    service: NotificationService = Depends(get_notification_service)
):
    """Get notifications for a specific user"""
    notifications = service.get_user_notifications(user_id, limit)
    return notifications

@router.post("/mark-read", status_code=status.HTTP_200_OK)
def mark_notification_as_read(
    request: NotificationMarkReadRequest,
    service: NotificationService = Depends(get_notification_service)
):
    """Mark a notification as read"""
    success = service.mark_as_read(request.notification_id)
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"message": "Notification marked as read"}
