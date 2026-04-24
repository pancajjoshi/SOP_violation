import os
import json
import httpx
from typing import Dict, Any


class AuditClient:
    """Client for publishing audit events to the audit service"""
    
    def __init__(self):
        self.audit_service_url = os.getenv("AUDIT_SERVICE_URL", "http://audit-service:8000")
        self.client = httpx.AsyncClient()
    
    async def log_action(self, user_id: str, action: str, resource_type: str,
                        resource_id: str, details: Dict[str, Any],
                        ip_address: str = None, user_agent: str = None):
        """Publish an audit event to the audit service"""
        event_data = {
            "user_id": user_id,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "details": details,
            "ip_address": ip_address,
            "user_agent": user_agent
        }
        
        try:
            # Try to publish directly to audit service
            response = await self.client.post(
                f"{self.audit_service_url}/log",
                json=event_data,
                timeout=5.0
            )
            response.raise_for_status()
        except Exception as e:
            # If direct call fails, fallback to Redis queue
            # (Implementation would depend on shared Redis access)
            print(f"Failed to log audit event directly: {str(e)}")
            # In a real implementation, we would publish to Redis here
            pass
    
    async def close(self):
        await self.client.aclose()
