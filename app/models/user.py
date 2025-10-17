"""
User model for authentication and user management.
Implements user accounts with roles and permissions.
"""

from sqlalchemy import Column, String, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum

from app.models.base import Base


class UserRole(str, enum.Enum):
    """User role enumeration for role-based access control."""
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"
    GUEST = "guest"


class UserStatus(str, enum.Enum):
    """User account status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    DELETED = "deleted"


class User(Base):
    """
    User model for authentication and authorization.
    Stores user credentials, profile information, and access control.
    """

    # Authentication
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Profile
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    phone_number = Column(String(20), nullable=True)
    
    # Status and role
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.USER, nullable=False)
    status = Column(SQLEnum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    
    # Additional metadata
    last_login = Column(String(50), nullable=True)
    profile_image_url = Column(String(500), nullable=True)
    
    # Relationships
    orders = relationship("Order", back_populates="user", lazy="dynamic")

    @property
    def full_name(self) -> str:
        """Get user's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    def has_permission(self, permission: str) -> bool:
        """
        Check if user has a specific permission.
        Admins have all permissions by default.
        """
        if self.is_superuser or self.role == UserRole.ADMIN:
            return True
        
        # Define role-based permissions
        role_permissions = {
            UserRole.MANAGER: ["read", "write", "update", "manage_users"],
            UserRole.USER: ["read", "write", "update"],
            UserRole.GUEST: ["read"],
        }
        
        return permission in role_permissions.get(self.role, [])

    def __repr__(self) -> str:
        """String representation of the user."""
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"

