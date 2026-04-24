import pytest
from src.models.role import Role, Permission

class TestRoleModel:
    def test_has_permission_returns_true_when_permission_exists(self):
        # Arrange
        permission = Permission(id=1, name="read_users", description="Read user data")
        role = Role(id=1, name="admin", description="Administrator")
        role.permissions = [permission]
        
        # Act
        result = role.has_permission("read_users")
        
        # Assert
        assert result is True
    
    def test_has_permission_returns_false_when_permission_does_not_exist(self):
        # Arrange
        permission = Permission(id=1, name="read_users", description="Read user data")
        role = Role(id=1, name="admin", description="Administrator")
        role.permissions = [permission]
        
        # Act
        result = role.has_permission("delete_users")
        
        # Assert
        assert result is False
    
    def test_has_permission_returns_false_when_no_permissions(self):
        # Arrange
        role = Role(id=1, name="admin", description="Administrator")
        role.permissions = []
        
        # Act
        result = role.has_permission("read_users")
        
        # Assert
        assert result is False
