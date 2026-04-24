from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.role import Role, Permission

class RBACService:
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def create_role(self, name: str, description: str) -> Role:
        role = Role(name=name, description=description)
        self.db.add(role)
        self.db.commit()
        self.db.refresh(role)
        return role
    
    def get_role_by_name(self, name: str) -> Optional[Role]:
        return self.db.query(Role).filter(Role.name == name).first()
    
    def get_all_roles(self) -> List[Role]:
        return self.db.query(Role).all()
    
    def create_permission(self, name: str, description: str) -> Permission:
        permission = Permission(name=name, description=description)
        self.db.add(permission)
        self.db.commit()
        self.db.refresh(permission)
        return permission
    
    def assign_permission_to_role(self, role_name: str, permission_name: str) -> bool:
        role = self.get_role_by_name(role_name)
        if not role:
            return False
            
        permission = self.db.query(Permission).filter(Permission.name == permission_name).first()
        if not permission:
            return False
            
        if permission not in role.permissions:
            role.permissions.append(permission)
            self.db.commit()
        return True
    
    def check_permission(self, role_name: str, permission_name: str) -> bool:
        role = self.get_role_by_name(role_name)
        if not role:
            return False
        return role.has_permission(permission_name)
