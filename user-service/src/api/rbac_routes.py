from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from src.services.rbac_service import RBACService
from src.models.role import Role, Permission
from src.database import get_db

class RoleCreateRequest:
    name: str
    description: str

class PermissionCreateRequest:
    name: str
    description: str

class RoleAssignmentRequest:
    role_name: str
    permission_name: str

router = APIRouter(prefix="/rbac", tags=["rbac"])

def get_rbac_service(db: Session = Depends(get_db)) -> RBACService:
    return RBACService(db)

@router.post("/roles", response_model=dict, status_code=status.HTTP_201_CREATED)
def create_role(role_data: RoleCreateRequest, service: RBACService = Depends(get_rbac_service)):
    try:
        role = service.create_role(role_data.name, role_data.description)
        return {"id": role.id, "name": role.name, "description": role.description}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/roles", response_model=list)
def get_roles(service: RBACService = Depends(get_rbac_service)):
    roles = service.get_all_roles()
    return [{"id": r.id, "name": r.name, "description": r.description} for r in roles]

@router.post("/permissions", response_model=dict, status_code=status.HTTP_201_CREATED)
def create_permission(permission_data: PermissionCreateRequest, service: RBACService = Depends(get_rbac_service)):
    try:
        permission = service.create_permission(permission_data.name, permission_data.description)
        return {"id": permission.id, "name": permission.name, "description": permission.description}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/assign", status_code=status.HTTP_200_OK)
def assign_permission_to_role(assignment: RoleAssignmentRequest, service: RBACService = Depends(get_rbac_service)):
    success = service.assign_permission_to_role(assignment.role_name, assignment.permission_name)
    if not success:
        raise HTTPException(status_code=404, detail="Role or permission not found")
    return {"message": "Permission assigned successfully"}

@router.get("/check/{role_name}/{permission_name}", response_model=dict)
def check_permission(role_name: str, permission_name: str, service: RBACService = Depends(get_rbac_service)):
    has_permission = service.check_permission(role_name, permission_name)
    return {"role": role_name, "permission": permission_name, "has_permission": has_permission}
