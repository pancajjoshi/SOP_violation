import pytest
import json
from app import app, db, Violation
from datetime import datetime

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Add sample data
            violation1 = Violation(
                rule_id='R001',
                file_name='test1.csv',
                severity='high',
                description='Test violation 1',
                created_at=datetime(2023, 1, 1, 12, 0, 0),
                status='open'
            )
            violation2 = Violation(
                rule_id='R002',
                file_name='test2.xlsx',
                severity='medium',
                description='Test violation 2',
                created_at=datetime(2023, 1, 2, 12, 0, 0),
                status='resolved'
            )
            db.session.add(violation1)
            db.session.add(violation2)
            db.session.commit()
        yield client


def test_get_violations_pagination(client):
    response = client.get('/violations?page=1&per_page=1')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['violations']) == 1
    assert data['pagination']['page'] == 1
    assert data['pagination']['per_page'] == 1
    assert data['pagination']['total'] == 2


def test_get_violations_filtering(client):
    response = client.get('/violations?severity=high')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['violations']) == 1
    assert data['violations'][0]['severity'] == 'high'


def test_get_violations_sorting(client):
    response = client.get('/violations?sort_by=created_at&sort_order=asc')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data['violations']) == 2
    # First violation should be older
    assert data['violations'][0]['file_name'] == 'test1.csv'


def test_get_violations_invalid_sort_field(client):
    response = client.get('/violations?sort_by=invalid_field')
    assert response.status_code == 200  # Should default to created_at sorting
