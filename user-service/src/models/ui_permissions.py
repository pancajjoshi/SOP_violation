from sqlalchemy import Column, Integer, String, Table, ForeignKey
from sqlalchemy.orm import relationship
from src.models.role import Base

# Association table for UI elements and permissions
ui_element_permissions = Table(
    'ui_element_permissions',
    Base.metadata,
    Column('ui_element_id', Integer, ForeignKey('ui_elements.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id'), primary_key=True)
)

# Association table for navigation routes and permissions
class UIElement(Base):
    __tablename__ = 'ui_elements'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)  # e.g., 'admin_panel'
    description = Column(String(200))
    
    # Relationship to permissions
    permissions = relationship('Permission', secondary=ui_element_permissions, back_populates='ui_elements')

navigation_permissions = Table(
    'navigation_permissions',
    Base.metadata,
    Column('route_id', Integer, ForeignKey('navigation_routes.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id'), primary_key=True)
)

class NavigationRoute(Base):
    __tablename__ = 'navigation_routes'
    
    id = Column(Integer, primary_key=True)
    path = Column(String(100), unique=True, nullable=False)  # e.g., '/admin'
    name = Column(String(50))  # Display name
    
    # Relationship to permissions
    permissions = relationship('Permission', secondary=navigation_permissions, back_populates='navigation_routes')
