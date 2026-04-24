from sqlalchemy import Column, Integer, String, Table, ForeignKey, Index
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id'), primary_key=True)
)

class Role(Base):
    __tablename__ = 'roles'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False, index=True)  # Added index
    description = Column(String(200))
    
    permissions = relationship('Permission', secondary=role_permissions, back_populates='roles')
    
    def has_permission(self, permission_name: str) -> bool:
        return any(p.name == permission_name for p in self.permissions)

class Permission(Base):
    __tablename__ = 'permissions'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False, index=True)  # Added index
    description = Column(String(200))
    
    roles = relationship('Role', secondary=role_permissions, back_populates='permissions')
