from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.services.rbac_service import RBACService
from src.services.ui_controls_service import UIControlsService
from src.database import get_db

class UIRoleCheckRequest:
    role_name: str
    ui_element: str

class UINavigationCheckRequest:
    role_name: str
    route: str

class UIElementCreateRequest:
    name: str
    description: str

class NavigationRouteCreateRequest:
    path: str
    name: str

class PermissionAssignmentRequest:
    target_name: str  # UI element name or route path
    permission_name: str
    target_type: str  # 'ui_element' or 'navigation_route'

router = APIRouter(prefix="/ui-controls", tags=["ui-controls"])

def get_rbac_service(db: Session = Depends(get_db)) -> RBACService:
    return RBACService(db)

def get_ui_controls_service(db: Session = Depends(get_db)) -> UIControlsService:
    return UIControlsService(db)

@router.post("/elements", status_code=201)
def create_ui_element(
    element_data: UIElementCreateRequest, 
    service: UIControlsService = Depends(get_ui_controls_service)
):
    """Create a new UI element"""
    try:
        element = service.create_ui_element(element_data.name, element_data.description)
        return {"id": element.id, "name": element.name, "description": element.description}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/routes", status_code=201)
def create_navigation_route(
    route_data: NavigationRouteCreateRequest, 
    service: UIControlsService = Depends(get_ui_controls_service)
):
    """Create a new navigation route"""
    try:
        route = service.create_navigation_route(route_data.path, route_data.name)
        return {"id": route.id, "path": route.path, "name": route.name}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/assign-permission")
def assign_permission(
    assignment: PermissionAssignmentRequest, 
    service: UIControlsService = Depends(get_ui_controls_service)
):
    """Assign a permission to a UI element or navigation route"""
    success = False
    if assignment.target_type == "ui_element":
        success = service.assign_permission_to_ui_element(assignment.target_name, assignment.permission_name)
    elif assignment.target_type == "navigation_route":
        success = service.assign_permission_to_navigation_route(assignment.target_name, assignment.permission_name)
    else:
        raise HTTPException(status_code=400, detail="Invalid target type")
    
    if not success:
        raise HTTPException(status_code=404, detail="Target or permission not found")
    
    return {"message": "Permission assigned successfully"}

@router.post("/check-element")
def check_ui_element_access(
    request: UIRoleCheckRequest, 
    service: UIControlsService = Depends(get_ui_controls_service)
):
    """Check if a role has permission to access a UI element"""
    has_access = service.check_ui_element_access(request.role_name, request.ui_element)
    return {"accessible": has_access}

@router.post("/check-navigation")
def check_navigation_access(
    request: UINavigationCheckRequest, 
    service: UIControlsService = Depends(get_ui_controls_service)
):
    """Check if a role has permission to access a navigation route"""
    has_access = service.check_navigation_access(request.role_name, request.route)
    return {"accessible": has_access}
