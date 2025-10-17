"""
Authentication endpoints for user login and token management.
Handles user authentication, registration, and token refresh.
"""

from fastapi import APIRouter, Depends, status

from app.schemas.user import (
    UserCreate, UserResponse, UserLogin, TokenResponse, TokenRefresh
)
from app.schemas.base import SuccessResponse
from app.services.user import UserService
from app.api.dependencies import get_user_service, get_current_active_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email and password"
)
async def register_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
) -> UserResponse:
    """
    Register a new user account.
    
    - **email**: Valid email address (must be unique)
    - **username**: Unique username (3-50 characters)
    - **password**: Strong password (min 8 chars, must include uppercase, lowercase, and digit)
    - **confirm_password**: Must match password
    - **first_name**: Optional first name
    - **last_name**: Optional last name
    - **phone_number**: Optional phone number
    
    Returns the created user information (excluding password).
    """
    user = user_service.create_user(user_data)
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login user",
    description="Authenticate user and return access tokens"
)
async def login_user(
    login_data: UserLogin,
    user_service: UserService = Depends(get_user_service)
) -> TokenResponse:
    """
    Authenticate user and return JWT tokens.
    
    - **email**: User email address
    - **password**: User password
    
    Returns access token and refresh token for authentication.
    Use the access token in the Authorization header as: Bearer {token}
    """
    tokens = user_service.authenticate_user(login_data)
    return TokenResponse(**tokens)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh access token",
    description="Get a new access token using refresh token"
)
async def refresh_token(
    token_data: TokenRefresh,
    user_service: UserService = Depends(get_user_service)
) -> dict:
    """
    Refresh access token using refresh token.
    
    - **refresh_token**: Valid refresh token
    
    Returns a new access token.
    """
    return user_service.refresh_access_token(token_data.refresh_token)


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Get information about the currently authenticated user"
)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """
    Get current authenticated user information.
    
    Requires valid authentication token.
    Returns the user profile of the authenticated user.
    """
    return UserResponse.model_validate(current_user)


@router.post(
    "/logout",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout user",
    description="Logout current user (client should discard tokens)"
)
async def logout_user(
    current_user: User = Depends(get_current_active_user)
) -> SuccessResponse:
    """
    Logout current user.
    
    In a JWT-based system, logout is handled client-side by discarding tokens.
    This endpoint confirms the action and could be extended to:
    - Add token to blacklist
    - Clear session data
    - Log logout event
    """
    return SuccessResponse(
        success=True,
        message="Successfully logged out"
    )

