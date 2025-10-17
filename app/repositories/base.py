"""
Base repository implementing common CRUD operations.
Provides generic database operations using the repository pattern.
"""

from typing import Generic, TypeVar, Type, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.models.base import Base
from app.core.exceptions import NotFoundException

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Base repository class with common database operations.
    Implements the repository pattern for clean data access.
    """

    def __init__(self, model: Type[ModelType], db: Session):
        """
        Initialize repository.

        Args:
            model: SQLAlchemy model class
            db: Database session
        """
        self.model = model
        self.db = db

    def get_by_id(self, id: str) -> Optional[ModelType]:
        """
        Get a single record by ID.

        Args:
            id: Record ID

        Returns:
            Model instance or None if not found
        """
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_or_404(self, id: str) -> ModelType:
        """
        Get a record by ID or raise 404 exception.

        Args:
            id: Record ID

        Returns:
            Model instance

        Raises:
            NotFoundException: If record not found
        """
        instance = self.get_by_id(id)
        if not instance:
            raise NotFoundException(
                resource=self.model.__name__,
                identifier=id
            )
        return instance

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[dict[str, Any]] = None
    ) -> list[ModelType]:
        """
        Get all records with optional filters.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            filters: Dictionary of filter conditions

        Returns:
            List of model instances
        """
        query = self.db.query(self.model)

        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    query = query.filter(getattr(self.model, key) == value)

        return query.offset(skip).limit(limit).all()

    def count(self, filters: Optional[dict[str, Any]] = None) -> int:
        """
        Count records with optional filters.

        Args:
            filters: Dictionary of filter conditions

        Returns:
            Number of records
        """
        query = self.db.query(func.count(self.model.id))

        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key) and value is not None:
                    query = query.filter(getattr(self.model, key) == value)

        return query.scalar()

    def create(self, **kwargs) -> ModelType:
        """
        Create a new record.

        Args:
            **kwargs: Fields for the new record

        Returns:
            Created model instance
        """
        instance = self.model(**kwargs)
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def update(self, instance: ModelType, **kwargs) -> ModelType:
        """
        Update an existing record.

        Args:
            instance: Model instance to update
            **kwargs: Fields to update

        Returns:
            Updated model instance
        """
        for key, value in kwargs.items():
            if hasattr(instance, key) and value is not None:
                setattr(instance, key, value)

        self.db.commit()
        self.db.refresh(instance)
        return instance

    def delete(self, instance: ModelType) -> None:
        """
        Delete a record.

        Args:
            instance: Model instance to delete
        """
        self.db.delete(instance)
        self.db.commit()

    def exists(self, **filters) -> bool:
        """
        Check if a record exists with given filters.

        Args:
            **filters: Filter conditions

        Returns:
            True if record exists, False otherwise
        """
        query = self.db.query(self.model.id)

        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)

        return query.first() is not None

    def get_by(self, **filters) -> Optional[ModelType]:
        """
        Get a single record by filters.

        Args:
            **filters: Filter conditions

        Returns:
            Model instance or None if not found
        """
        query = self.db.query(self.model)

        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)

        return query.first()

    def get_multi_by(
        self,
        skip: int = 0,
        limit: int = 100,
        **filters
    ) -> list[ModelType]:
        """
        Get multiple records by filters.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            **filters: Filter conditions

        Returns:
            List of model instances
        """
        query = self.db.query(self.model)

        for key, value in filters.items():
            if hasattr(self.model, key) and value is not None:
                query = query.filter(getattr(self.model, key) == value)

        return query.offset(skip).limit(limit).all()

