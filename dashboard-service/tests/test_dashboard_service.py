import unittest
from unittest.mock import patch, MagicMock
from src.services.dashboard_service import DashboardService

class TestDashboardService(unittest.TestCase):
    def setUp(self):
        self.service = DashboardService()
    
    @patch('src.services.dashboard_service.create_engine')
    def test_get_violations_table(self, mock_create_engine):
        # Mock database session
        mock_session = MagicMock()
        mock_session_local = MagicMock()
        mock_session_local.return_value.__enter__.return_value = mock_session
        self.service.session_local = mock_session_local
        
        # Mock query results
        mock_result = [
            {
                'id': 1,
                'file_id': 'file123',
                'rule_id': 'rule123',
                'rule_name': 'Test Rule',
                'description': 'Test violation',
                'severity': 2,
                'field_name': 'amount',
                'field_value': '15000',
                'created_at': '2023-01-01T10:00:00',
                'filename': 'test_file.csv'
            }
        ]
        mock_session.execute.return_value = mock_result
        mock_session.execute.return_value.scalar.return_value = 1
        
        # Test method
        violations, total = self.service.get_violations_table(1, 50)
        
        # Assertions
        self.assertEqual(len(violations), 1)
        self.assertEqual(total, 1)
        self.assertEqual(violations[0]['rule_name'], 'Test Rule')
    
    @patch('src.services.dashboard_service.create_engine')
    def test_get_violation_trends(self, mock_create_engine):
        # Mock database session
        mock_session = MagicMock()
        mock_session_local = MagicMock()
        mock_session_local.return_value.__enter__.return_value = mock_session
        self.service.session_local = mock_session_local
        
        # Mock query results
        mock_result = [
            {
                'date': '2023-01-01',
                'count': 5,
                'severity': 2
            }
        ]
        mock_session.execute.return_value = mock_result
        
        # Test method
        trends = self.service.get_violation_trends(30)
        
        # Assertions
        self.assertEqual(len(trends), 1)
        self.assertEqual(trends[0]['count'], 5)

if __name__ == '__main__':
    unittest.main()
