"""
Base service class for common business logic operations.
Provides a foundation for specific service implementations.
"""

from typing import Generic, TypeVar, Type, Optional, Any
from sqlalchemy.orm import Session

from app.repositories.base import BaseRepository
from app.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)
RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)


class BaseService(Generic[ModelType, RepositoryType]):
    """
    Base service class with common business logic operations.
    Acts as an intermediary between API endpoints and repositories.
    """

    def __init__(
        self,
        repository_class: Type[RepositoryType],
        db: Session
    ):
        """
        Initialize service.

        Args:
            repository_class: Repository class to use
            db: Database session
        """
        self.repository = repository_class(db)
        self.db = db

    def get_by_id(self, id: str) -> Optional[ModelType]:
        """
        Get entity by ID.

        Args:
            id: Entity ID

        Returns:
            Entity instance or None
        """
        return self.repository.get_by_id(id)

    def get_or_404(self, id: str) -> ModelType:
        """
        Get entity by ID or raise 404.

        Args:
            id: Entity ID

        Returns:
            Entity instance

        Raises:
            NotFoundException: If entity not found
        """
        return self.repository.get_or_404(id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[dict[str, Any]] = None
    ) -> tuple[list[ModelType], int]:
        """
        Get all entities with pagination.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records
            filters: Optional filter conditions

        Returns:
            Tuple of (entities list, total count)
        """
        entities = self.repository.get_all(skip=skip, limit=limit, filters=filters)
        total = self.repository.count(filters=filters)
        return entities, total

    def create(self, **kwargs) -> ModelType:
        """
        Create a new entity.

        Args:
            **kwargs: Entity fields

        Returns:
            Created entity
        """
        return self.repository.create(**kwargs)

    def update(self, id: str, **kwargs) -> ModelType:
        """
        Update an entity.

        Args:
            id: Entity ID
            **kwargs: Fields to update

        Returns:
            Updated entity
        """
        entity = self.get_or_404(id)
        return self.repository.update(entity, **kwargs)

    def delete(self, id: str) -> None:
        """
        Delete an entity.

        Args:
            id: Entity ID
        """
        entity = self.get_or_404(id)
        self.repository.delete(entity)

    def exists(self, **filters) -> bool:
        """
        Check if entity exists.

        Args:
            **filters: Filter conditions

        Returns:
            True if exists, False otherwise
        """
        return self.repository.exists(**filters)

