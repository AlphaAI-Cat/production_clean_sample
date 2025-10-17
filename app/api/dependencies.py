"""
Dependency injection for API endpoints.
Provides reusable dependencies for database sessions, services, and auth.
"""

from typing import Generator
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.config import get_settings
from app.core.security import get_current_user_id
from app.services.user import UserService
from app.services.product import ProductService, CategoryService
from app.services.order import OrderService
from app.models.user import User


# Database setup
settings = get_settings()
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency.
    Provides a database session for each request.
    
    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Service dependencies
def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Get user service instance."""
    return UserService(db)


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    """Get product service instance."""
    return ProductService(db)


def get_category_service(db: Session = Depends(get_db)) -> CategoryService:
    """Get category service instance."""
    return CategoryService(db)


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    """Get order service instance."""
    return OrderService(db)


# Authentication dependencies
def get_current_user(
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service)
) -> User:
    """
    Get current authenticated user.
    
    Args:
        user_id: User ID from JWT token
        user_service: User service instance
        
    Returns:
        Current user
        
    Raises:
        NotFoundException: If user not found
    """
    return user_service.get_or_404(user_id)


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current active user.
    Ensures user is active before allowing access.
    
    Args:
        current_user: Current user from token
        
    Returns:
        Current active user
        
    Raises:
        UnauthorizedException: If user is not active
    """
    from app.core.exceptions import UnauthorizedException
    from app.models.user import UserStatus
    
    if not current_user.is_active or current_user.status != UserStatus.ACTIVE:
        raise UnauthorizedException("User account is inactive")
    
    return current_user


def require_admin(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Require admin role for endpoint access.
    
    Args:
        current_user: Current active user
        
    Returns:
        Current user if admin
        
    Raises:
        ForbiddenException: If user is not admin
    """
    from app.core.exceptions import ForbiddenException
    from app.models.user import UserRole
    
    if current_user.role != UserRole.ADMIN and not current_user.is_superuser:
        raise ForbiddenException("Admin access required")
    
    return current_user


def require_manager_or_admin(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Require manager or admin role for endpoint access.
    
    Args:
        current_user: Current active user
        
    Returns:
        Current user if manager or admin
        
    Raises:
        ForbiddenException: If user doesn't have required role
    """
    from app.core.exceptions import ForbiddenException
    from app.models.user import UserRole
    
    allowed_roles = [UserRole.ADMIN, UserRole.MANAGER]
    if current_user.role not in allowed_roles and not current_user.is_superuser:
        raise ForbiddenException("Manager or admin access required")
    
    return current_user

