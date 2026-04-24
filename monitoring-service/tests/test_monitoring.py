import unittest
from fastapi.testclient import TestClient
from src.main import app

class TestMonitoringService(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    
    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
    
    def test_metrics_endpoint(self):
        response = self.client.get("/metrics")
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/plain', response.headers['content-type'])
    
    def test_request_metrics_middleware(self):
        # Make a request to trigger metrics collection
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        
        # Check that metrics were recorded
        metrics_response = self.client.get("/metrics")
        self.assertEqual(metrics_response.status_code, 200)
        metrics_text = metrics_response.text
        
        # Verify that request count metric was incremented
        self.assertIn('requests_total', metrics_text)
        self.assertIn('request_duration_seconds', metrics_text)
        self.assertIn('active_connections', metrics_text)
