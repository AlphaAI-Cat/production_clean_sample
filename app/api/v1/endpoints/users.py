"""
User management endpoints.
Provides CRUD operations for user management.
"""

from fastapi import APIRouter, Depends, Query, status

from app.schemas.user import UserResponse, UserUpdate, PasswordChange, UserListFilter
from app.schemas.base import PaginationParams, PaginatedResponse, SuccessResponse
from app.services.user import UserService
from app.api.dependencies import (
    get_user_service,
    get_current_active_user,
    require_admin,
    require_manager_or_admin
)
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="List all users",
    description="Get paginated list of all users (admin/manager only)"
)
async def list_users(
    pagination: PaginationParams = Depends(),
    filters: UserListFilter = Depends(),
    user_service: UserService = Depends(get_user_service),
    _: User = Depends(require_manager_or_admin)
) -> PaginatedResponse[UserResponse]:
    """
    List all users with pagination and filtering.
    
    Requires: Manager or Admin role
    
    Query Parameters:
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    - **role**: Filter by user role
    - **status**: Filter by user status
    - **is_active**: Filter by active status
    - **search**: Search by email, username, or name
    """
    # Build filters
    filter_dict = filters.model_dump(exclude_unset=True, exclude_none=True)
    
    # Handle search separately if provided
    search_term = filter_dict.pop('search', None)
    
    if search_term:
        users, total = user_service.search_users(
            search_term=search_term,
            skip=pagination.offset,
            limit=pagination.limit
        )
    else:
        users, total = user_service.get_all(
            skip=pagination.offset,
            limit=pagination.limit,
            filters=filter_dict
        )
    
    return PaginatedResponse[UserResponse].create(
        items=[UserResponse.model_validate(user) for user in users],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get user by ID",
    description="Get detailed information about a specific user"
)
async def get_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Get user by ID.
    
    Users can view their own profile.
    Managers and admins can view any user profile.
    """
    from app.core.exceptions import ForbiddenException
    from app.models.user import UserRole
    
    # Check if user can access this profile
    if (current_user.id != user_id and 
        current_user.role not in [UserRole.ADMIN, UserRole.MANAGER] and
        not current_user.is_superuser):
        raise ForbiddenException("Cannot access other user profiles")
    
    user = user_service.get_or_404(user_id)
    return UserResponse.model_validate(user)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update user",
    description="Update user information"
)
async def update_user(
    user_id: str,
    update_data: UserUpdate,
    user_service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Update user information.
    
    Users can update their own profile.
    Admins can update any user profile.
    """
    from app.core.exceptions import ForbiddenException
    from app.models.user import UserRole
    
    # Check if user can update this profile
    if (current_user.id != user_id and 
        current_user.role != UserRole.ADMIN and
        not current_user.is_superuser):
        raise ForbiddenException("Cannot update other user profiles")
    
    user = user_service.update_user(user_id, update_data)
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete user",
    description="Delete a user account (admin only)"
)
async def delete_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
    _: User = Depends(require_admin)
) -> SuccessResponse:
    """
    Delete a user account.
    
    Requires: Admin role
    
    Note: In production, consider soft delete instead of hard delete.
    """
    user_service.delete(user_id)
    return SuccessResponse(
        success=True,
        message="User successfully deleted"
    )


@router.post(
    "/{user_id}/deactivate",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Deactivate user",
    description="Deactivate a user account (admin only)"
)
async def deactivate_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
    _: User = Depends(require_admin)
) -> UserResponse:
    """
    Deactivate a user account.
    
    Requires: Admin role
    
    Deactivated users cannot log in.
    """
    user = user_service.deactivate_user(user_id)
    return UserResponse.model_validate(user)


@router.post(
    "/{user_id}/activate",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Activate user",
    description="Activate a user account (admin only)"
)
async def activate_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service),
    _: User = Depends(require_admin)
) -> UserResponse:
    """
    Activate a user account.
    
    Requires: Admin role
    """
    user = user_service.activate_user(user_id)
    return UserResponse.model_validate(user)


@router.post(
    "/me/change-password",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Change password",
    description="Change current user's password"
)
async def change_password(
    password_data: PasswordChange,
    user_service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_active_user)
) -> SuccessResponse:
    """
    Change current user's password.
    
    - **current_password**: Current password for verification
    - **new_password**: New password (must meet strength requirements)
    - **confirm_password**: Must match new password
    """
    user_service.change_password(
        user_id=current_user.id,
        current_password=password_data.current_password,
        new_password=password_data.new_password
    )
    
    return SuccessResponse(
        success=True,
        message="Password successfully changed"
    )

