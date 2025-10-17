"""
User service for user-related business logic.
Handles user management, authentication, and authorization.
"""

from typing import Optional
from datetime import timedelta
from sqlalchemy.orm import Session

from app.services.base import BaseService
from app.repositories.user import UserRepository
from app.models.user import User, UserRole, UserStatus
from app.schemas.user import UserCreate, UserUpdate, UserLogin
from app.core.security import PasswordHandler, JWTHandler
from app.core.exceptions import (
    ConflictException,
    UnauthorizedException,
    BadRequestException,
    ValidationException,
)
from app.config import get_settings


class UserService(BaseService[User, UserRepository]):
    """Service for user-related operations."""

    def __init__(self, db: Session):
        """Initialize user service."""
        super().__init__(UserRepository, db)

    def create_user(self, user_data: UserCreate) -> User:
        """
        Create a new user.

        Args:
            user_data: User creation data

        Returns:
            Created user

        Raises:
            ConflictException: If email or username already exists
            ValidationException: If data validation fails
        """
        # Check if email exists
        if self.repository.email_exists(user_data.email):
            raise ConflictException(
                message="Email already registered",
                details={"field": "email"}
            )

        # Check if username exists
        if self.repository.username_exists(user_data.username):
            raise ConflictException(
                message="Username already taken",
                details={"field": "username"}
            )

        # Hash password
        hashed_password = PasswordHandler.hash_password(user_data.password)

        # Create user
        user = self.repository.create(
            email=user_data.email,
            username=user_data.username,
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone_number=user_data.phone_number,
        )

        return user

    def authenticate_user(self, login_data: UserLogin) -> dict:
        """
        Authenticate user and return tokens.

        Args:
            login_data: Login credentials

        Returns:
            Dictionary with access and refresh tokens

        Raises:
            UnauthorizedException: If authentication fails
        """
        # Get user by email
        user = self.repository.get_by_email(login_data.email)
        if not user:
            raise UnauthorizedException("Invalid email or password")

        # Verify password
        if not PasswordHandler.verify_password(
            login_data.password,
            user.hashed_password
        ):
            raise UnauthorizedException("Invalid email or password")

        # Check if user is active
        if not user.is_active or user.status != UserStatus.ACTIVE:
            raise UnauthorizedException("Account is inactive")

        # Update last login
        self.repository.update_last_login(user.id)

        # Generate tokens
        settings = get_settings()
        token_data = {"sub": user.id, "email": user.email, "role": user.role.value}

        access_token = JWTHandler.create_access_token(token_data)
        refresh_token = JWTHandler.create_refresh_token(token_data)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    def refresh_access_token(self, refresh_token: str) -> dict:
        """
        Refresh access token using refresh token.

        Args:
            refresh_token: Refresh token

        Returns:
            Dictionary with new access token

        Raises:
            UnauthorizedException: If token is invalid
        """
        # Decode refresh token
        payload = JWTHandler.decode_token(refresh_token)

        # Verify token type
        if payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid token type")

        # Get user
        user_id = payload.get("sub")
        user = self.get_or_404(user_id)

        # Check if user is still active
        if not user.is_active or user.status != UserStatus.ACTIVE:
            raise UnauthorizedException("Account is inactive")

        # Generate new access token
        settings = get_settings()
        token_data = {"sub": user.id, "email": user.email, "role": user.role.value}
        access_token = JWTHandler.create_access_token(token_data)

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    def update_user(self, user_id: str, update_data: UserUpdate) -> User:
        """
        Update user information.

        Args:
            user_id: User ID
            update_data: Update data

        Returns:
            Updated user
        """
        user = self.get_or_404(user_id)
        
        # Update only provided fields
        update_dict = update_data.model_dump(exclude_unset=True)
        return self.repository.update(user, **update_dict)

    def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str
    ) -> None:
        """
        Change user password.

        Args:
            user_id: User ID
            current_password: Current password
            new_password: New password

        Raises:
            BadRequestException: If current password is incorrect
        """
        user = self.get_or_404(user_id)

        # Verify current password
        if not PasswordHandler.verify_password(
            current_password,
            user.hashed_password
        ):
            raise BadRequestException("Current password is incorrect")

        # Hash new password
        hashed_password = PasswordHandler.hash_password(new_password)

        # Update password
        self.repository.update(user, hashed_password=hashed_password)

    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            email: User email

        Returns:
            User or None
        """
        return self.repository.get_by_email(email)

    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username.

        Args:
            username: Username

        Returns:
            User or None
        """
        return self.repository.get_by_username(username)

    def search_users(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[User], int]:
        """
        Search users by email, username, or name.

        Args:
            search_term: Search term
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            Tuple of (users list, total count)
        """
        users = self.repository.search_users(search_term, skip=skip, limit=limit)
        # Note: This is a simplified count, in production you'd want an accurate count
        total = len(users)
        return users, total

    def deactivate_user(self, user_id: str) -> User:
        """
        Deactivate a user account.

        Args:
            user_id: User ID

        Returns:
            Updated user
        """
        user = self.get_or_404(user_id)
        return self.repository.update(
            user,
            is_active=False,
            status=UserStatus.INACTIVE
        )

    def activate_user(self, user_id: str) -> User:
        """
        Activate a user account.

        Args:
            user_id: User ID

        Returns:
            Updated user
        """
        user = self.get_or_404(user_id)
        return self.repository.update(
            user,
            is_active=True,
            status=UserStatus.ACTIVE
        )

