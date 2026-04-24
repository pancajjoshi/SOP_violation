import pytest
from unittest.mock import MagicMock, create_autospec
from sqlalchemy.orm import Session
from src.services.rbac_service import RBACService
from src.models.role import Role, Permission

class TestRBACService:
    @pytest.fixture
    def db_session(self):
        return create_autospec(Session)
    
    @pytest.fixture
    def rbac_service(self, db_session):
        return RBACService(db_session)
    
    def test_create_role(self, rbac_service, db_session):
        # Arrange
        name = "admin"
        description = "Administrator role"
        
        # Act
        role = rbac_service.create_role(name, description)
        
        # Assert
        db_session.add.assert_called_once()
        db_session.commit.assert_called_once()
        db_session.refresh.assert_called_once()
        assert role.name == name
        assert role.description == description
    
    def test_get_role_by_name_found(self, rbac_service, db_session):
        # Arrange
        role = Role(id=1, name="admin", description="Administrator")
        db_session.query.return_value.filter.return_value.first.return_value = role
        
        # Act
        result = rbac_service.get_role_by_name("admin")
        
        # Assert
        assert result == role
    
    def test_get_role_by_name_not_found(self, rbac_service, db_session):
        # Arrange
        db_session.query.return_value.filter.return_value.first.return_value = None
        
        # Act
        result = rbac_service.get_role_by_name("nonexistent")
        
        # Assert
        assert result is None
    
    def test_create_permission(self, rbac_service, db_session):
        # Arrange
        name = "read_users"
        description = "Permission to read user data"
        
        # Act
        permission = rbac_service.create_permission(name, description)
        
        # Assert
        db_session.add.assert_called_once()
        db_session.commit.assert_called_once()
        db_session.refresh.assert_called_once()
        assert permission.name == name
        assert permission.description == description
    
    def test_assign_permission_to_role_success(self, rbac_service, db_session):
        # Arrange
        role = Role(id=1, name="admin", description="Administrator")
        permission = Permission(id=1, name="read_users", description="Read user data")
        
        db_session.query.return_value.filter.return_value.first.side_effect = [role, permission]
        
        # Act
        result = rbac_service.assign_permission_to_role("admin", "read_users")
        
        # Assert
        assert result is True
        db_session.commit.assert_called_once()
    
    def test_assign_permission_to_role_role_not_found(self, rbac_service, db_session):
        # Arrange
        db_session.query.return_value.filter.return_value.first.return_value = None
        
        # Act
        result = rbac_service.assign_permission_to_role("nonexistent", "read_users")
        
        # Assert
        assert result is False
    
    def test_check_permission_role_exists_and_has_permission(self, rbac_service, db_session):
        # Arrange
        permission = Permission(id=1, name="read_users", description="Read user data")
        role = Role(id=1, name="admin", description="Administrator")
        role.permissions = [permission]
        
        db_session.query.return_value.filter.return_value.first.return_value = role
        
        # Act
        result = rbac_service.check_permission("admin", "read_users")
        
        # Assert
        assert result is True
    
    def test_check_permission_role_exists_but_no_permission(self, rbac_service, db_session):
        # Arrange
        role = Role(id=1, name="admin", description="Administrator")
        role.permissions = []
        
        db_session.query.return_value.filter.return_value.first.return_value = role
        
        # Act
        result = rbac_service.check_permission("admin", "read_users")
        
        # Assert
        assert result is False
    
    def test_check_permission_role_not_found(self, rbac_service, db_session):
        # Arrange
        db_session.query.return_value.filter.return_value.first.return_value = None
        
        # Act
        result = rbac_service.check_permission("nonexistent", "read_users")
        
        # Assert
        assert result is False
