"""
User repository for user-specific database operations.
Extends base repository with user-related queries.
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.repositories.base import BaseRepository
from app.models.user import User, UserRole, UserStatus


class UserRepository(BaseRepository[User]):
    """Repository for User model with specialized queries."""

    def __init__(self, db: Session):
        """Initialize user repository."""
        super().__init__(User, db)

    def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address.

        Args:
            email: User email

        Returns:
            User instance or None
        """
        return self.db.query(User).filter(User.email == email).first()

    def get_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username.

        Args:
            username: Username

        Returns:
            User instance or None
        """
        return self.db.query(User).filter(User.username == username).first()

    def email_exists(self, email: str, exclude_id: Optional[str] = None) -> bool:
        """
        Check if email already exists.

        Args:
            email: Email to check
            exclude_id: Optional user ID to exclude from check

        Returns:
            True if email exists, False otherwise
        """
        query = self.db.query(User.id).filter(User.email == email)
        if exclude_id:
            query = query.filter(User.id != exclude_id)
        return query.first() is not None

    def username_exists(self, username: str, exclude_id: Optional[str] = None) -> bool:
        """
        Check if username already exists.

        Args:
            username: Username to check
            exclude_id: Optional user ID to exclude from check

        Returns:
            True if username exists, False otherwise
        """
        query = self.db.query(User.id).filter(User.username == username)
        if exclude_id:
            query = query.filter(User.id != exclude_id)
        return query.first() is not None

    def get_by_role(
        self,
        role: UserRole,
        skip: int = 0,
        limit: int = 100
    ) -> list[User]:
        """
        Get users by role.

        Args:
            role: User role
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of users
        """
        return (
            self.db.query(User)
            .filter(User.role == role)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_active_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        """
        Get all active users.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of active users
        """
        return (
            self.db.query(User)
            .filter(User.is_active == True)
            .filter(User.status == UserStatus.ACTIVE)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_users(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 100
    ) -> list[User]:
        """
        Search users by email, username, or name.

        Args:
            search_term: Search term
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of matching users
        """
        search_pattern = f"%{search_term}%"
        return (
            self.db.query(User)
            .filter(
                or_(
                    User.email.ilike(search_pattern),
                    User.username.ilike(search_pattern),
                    User.first_name.ilike(search_pattern),
                    User.last_name.ilike(search_pattern),
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_last_login(self, user_id: str) -> None:
        """
        Update user's last login timestamp.

        Args:
            user_id: User ID
        """
        from datetime import datetime
        user = self.get_by_id(user_id)
        if user:
            user.last_login = datetime.utcnow().isoformat()
            self.db.commit()

