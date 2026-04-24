from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.notification import Notification
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def create_notification(self, user_id: str, type: str, channel: str, 
                          message: str, subject: str = None) -> Notification:
        """Create a new notification"""
        try:
            notification = Notification(
                user_id=user_id,
                type=type,
                channel=channel,
                message=message,
                subject=subject
            )
            self.db.add(notification)
            self.db.commit()
            self.db.refresh(notification)
            logger.info(f"Notification created for user {user_id} via {channel}")
            return notification
        except Exception as e:
            logger.error(f"Failed to create notification: {str(e)}")
            self.db.rollback()
            raise
    
    def get_user_notifications(self, user_id: str, limit: int = 50) -> List[Notification]:
        """Get all notifications for a user"""
        return self.db.query(Notification) \
            .filter(Notification.user_id == user_id) \
            .order_by(Notification.created_at.desc()) \
            .limit(limit) \
            .all()
    
    def mark_as_read(self, notification_id: int) -> bool:
        """Mark a notification as read"""
        notification = self.db.query(Notification) \
            .filter(Notification.id == notification_id) \
            .first()
        
        if not notification:
            return False
            
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        self.db.commit()
        return True
    
    def send_notification(self, notification_id: int) -> bool:
        """Send notification via appropriate channel"""
        notification = self.db.query(Notification) \
            .filter(Notification.id == notification_id) \
            .first()
        
        if not notification:
            return False
        
        # In a real implementation, this would integrate with actual delivery services
        # For now, we'll just mark it as sent
        try:
            # Simulate delivery based on channel
            if notification.channel == "email":
                # Email delivery logic would go here
                pass
            elif notification.channel == "sms":
                # SMS delivery logic would go here
                pass
            elif notification.channel == "push":
                # Push notification logic would go here
                pass
            elif notification.channel == "dashboard":
                # In-app notification - already in database
                pass
            else:
                raise ValueError(f"Unsupported notification channel: {notification.channel}")
            
            notification.sent_at = datetime.utcnow()
            self.db.commit()
            logger.info(f"Notification {notification_id} sent via {notification.channel}")
            return True
        except Exception as e:
            logger.error(f"Failed to send notification {notification_id}: {str(e)}")
            self.db.rollback()
            return False
