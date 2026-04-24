from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.role import Role, Permission
from src.models.ui_permissions import UIElement, NavigationRoute

class UIControlsService:
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def create_ui_element(self, name: str, description: str) -> UIElement:
        """Create a new UI element"""
        ui_element = UIElement(name=name, description=description)
        self.db.add(ui_element)
        self.db.commit()
        self.db.refresh(ui_element)
        return ui_element
    
    def get_ui_element_by_name(self, name: str) -> Optional[UIElement]:
        """Get UI element by name"""
        return self.db.query(UIElement).filter(UIElement.name == name).first()
    
    def create_navigation_route(self, path: str, name: str) -> NavigationRoute:
        """Create a new navigation route"""
        route = NavigationRoute(path=path, name=name)
        self.db.add(route)
        self.db.commit()
        self.db.refresh(route)
        return route
    
    def get_navigation_route_by_path(self, path: str) -> Optional[NavigationRoute]:
        """Get navigation route by path"""
        return self.db.query(NavigationRoute).filter(NavigationRoute.path == path).first()
    
    def assign_permission_to_ui_element(self, ui_element_name: str, permission_name: str) -> bool:
        """Assign a permission to a UI element"""
        ui_element = self.get_ui_element_by_name(ui_element_name)
        if not ui_element:
            return False
            
        permission = self.db.query(Permission).filter(Permission.name == permission_name).first()
        if not permission:
            return False
            
        if permission not in ui_element.permissions:
            ui_element.permissions.append(permission)
            self.db.commit()
        return True
    
    def assign_permission_to_navigation_route(self, route_path: str, permission_name: str) -> bool:
        """Assign a permission to a navigation route"""
        route = self.get_navigation_route_by_path(route_path)
        if not route:
            return False
            
        permission = self.db.query(Permission).filter(Permission.name == permission_name).first()
        if not permission:
            return False
            
        if permission not in route.permissions:
            route.permissions.append(permission)
            self.db.commit()
        return True
    
    def check_ui_element_access(self, role_name: str, ui_element_name: str) -> bool:
        """Check if a role has access to a UI element"""
        role = self.db.query(Role).filter(Role.name == role_name).first()
        if not role:
            return False
            
        ui_element = self.get_ui_element_by_name(ui_element_name)
        if not ui_element:
            return False
            
        # Check if role has any of the required permissions
        for permission in ui_element.permissions:
            if role.has_permission(permission.name):
                return True
        return False
    
    def check_navigation_access(self, role_name: str, route_path: str) -> bool:
        """Check if a role has access to a navigation route"""
        role = self.db.query(Role).filter(Role.name == role_name).first()
        if not role:
            return False
            
        route = self.get_navigation_route_by_path(route_path)
        if not route:
            return False
            
        # Check if role has any of the required permissions
        for permission in route.permissions:
            if role.has_permission(permission.name):
                return True
        return False
