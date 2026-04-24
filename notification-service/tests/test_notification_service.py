import unittest
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.services.notification_service import NotificationService
from src.models.notification import Base, Notification
from datetime import datetime

class TestNotificationService(unittest.TestCase):
    def setUp(self):
        # Create an in-memory SQLite database for testing
        self.engine = create_engine('sqlite:///:memory:')
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        self.service = NotificationService(self.session)
    
    def tearDown(self):
        self.session.close()
    
    def test_create_notification(self):
        notification = self.service.create_notification(
            user_id="user123",
            type="alert",
            channel="email",
            message="Test message",
            subject="Test Subject"
        )
        
        self.assertEqual(notification.user_id, "user123")
        self.assertEqual(notification.type, "alert")
        self.assertEqual(notification.channel, "email")
        self.assertEqual(notification.message, "Test message")
        self.assertEqual(notification.subject, "Test Subject")
        self.assertIsNotNone(notification.created_at)
    
    def test_get_user_notifications(self):
        # Create test notifications
        for i in range(3):
            self.service.create_notification(
                user_id="user123",
                type="alert",
                channel="email",
                message=f"Test message {i}"
            )
        
        notifications = self.service.get_user_notifications("user123")
        self.assertEqual(len(notifications), 3)
        
        # Test with limit
        limited_notifications = self.service.get_user_notifications("user123", limit=2)
        self.assertEqual(len(limited_notifications), 2)
    
    def test_mark_as_read(self):
        notification = self.service.create_notification(
            user_id="user123",
            type="alert",
            channel="email",
            message="Test message"
        )
        
        # Mark as read
        result = self.service.mark_as_read(notification.id)
        self.assertTrue(result)
        
        # Verify it's marked as read
        updated_notification = self.session.query(Notification).filter(Notification.id == notification.id).first()
        self.assertTrue(updated_notification.is_read)
        self.assertIsNotNone(updated_notification.read_at)
    
    def test_mark_as_read_nonexistent(self):
        result = self.service.mark_as_read(99999)
        self.assertFalse(result)
    
    def test_send_notification(self):
        notification = self.service.create_notification(
            user_id="user123",
            type="alert",
            channel="email",
            message="Test message"
        )
        
        result = self.service.send_notification(notification.id)
        self.assertTrue(result)
        
        # Verify it's marked as sent
        updated_notification = self.session.query(Notification).filter(Notification.id == notification.id).first()
        self.assertIsNotNone(updated_notification.sent_at)
    
    def test_send_notification_nonexistent(self):
        result = self.service.send_notification(99999)
        self.assertFalse(result)
