"""
Product and Category services for product-related business logic.
Handles product catalog management and inventory operations.
"""

from typing import Optional
from sqlalchemy.orm import Session

from app.services.base import BaseService
from app.repositories.product import ProductRepository, CategoryRepository
from app.models.product import Product, Category
from app.schemas.product import (
    ProductCreate, ProductUpdate, CategoryCreate, CategoryUpdate
)
from app.core.exceptions import (
    ConflictException,
    BadRequestException,
    ValidationException,
)


class CategoryService(BaseService[Category, CategoryRepository]):
    """Service for category-related operations."""

    def __init__(self, db: Session):
        """Initialize category service."""
        super().__init__(CategoryRepository, db)

    def create_category(self, category_data: CategoryCreate) -> Category:
        """
        Create a new category.

        Args:
            category_data: Category creation data

        Returns:
            Created category

        Raises:
            ConflictException: If slug already exists
        """
        # Check if slug exists
        if self.repository.get_by_slug(category_data.slug):
            raise ConflictException(
                message="Category slug already exists",
                details={"field": "slug"}
            )

        # Validate parent category if provided
        if category_data.parent_id:
            parent = self.get_or_404(category_data.parent_id)
            if not parent.is_active:
                raise BadRequestException("Parent category is not active")

        return self.repository.create(**category_data.model_dump())

    def update_category(
        self,
        category_id: str,
        update_data: CategoryUpdate
    ) -> Category:
        """
        Update a category.

        Args:
            category_id: Category ID
            update_data: Update data

        Returns:
            Updated category
        """
        category = self.get_or_404(category_id)

        # Check slug uniqueness if updating
        if update_data.slug and update_data.slug != category.slug:
            existing = self.repository.get_by_slug(update_data.slug)
            if existing:
                raise ConflictException(
                    message="Category slug already exists",
                    details={"field": "slug"}
                )

        update_dict = update_data.model_dump(exclude_unset=True)
        return self.repository.update(category, **update_dict)

    def get_root_categories(self) -> list[Category]:
        """Get all root categories."""
        return self.repository.get_root_categories()

    def get_subcategories(self, parent_id: str) -> list[Category]:
        """Get subcategories of a category."""
        return self.repository.get_subcategories(parent_id)


class ProductService(BaseService[Product, ProductRepository]):
    """Service for product-related operations."""

    def __init__(self, db: Session):
        """Initialize product service."""
        super().__init__(ProductRepository, db)

    def create_product(self, product_data: ProductCreate) -> Product:
        """
        Create a new product.

        Args:
            product_data: Product creation data

        Returns:
            Created product

        Raises:
            ConflictException: If SKU or slug already exists
        """
        # Check if SKU exists
        if self.repository.get_by_sku(product_data.sku):
            raise ConflictException(
                message="Product SKU already exists",
                details={"field": "sku"}
            )

        # Check if slug exists
        if self.repository.get_by_slug(product_data.slug):
            raise ConflictException(
                message="Product slug already exists",
                details={"field": "slug"}
            )

        # Validate category if provided
        if product_data.category_id:
            category_service = CategoryService(self.db)
            category = category_service.get_or_404(product_data.category_id)
            if not category.is_active:
                raise BadRequestException("Category is not active")

        return self.repository.create(**product_data.model_dump())

    def update_product(
        self,
        product_id: str,
        update_data: ProductUpdate
    ) -> Product:
        """
        Update a product.

        Args:
            product_id: Product ID
            update_data: Update data

        Returns:
            Updated product
        """
        product = self.get_or_404(product_id)

        # Check SKU uniqueness if updating
        if update_data.sku and update_data.sku != product.sku:
            existing = self.repository.get_by_sku(update_data.sku)
            if existing:
                raise ConflictException(
                    message="Product SKU already exists",
                    details={"field": "sku"}
                )

        # Check slug uniqueness if updating
        if update_data.slug and update_data.slug != product.slug:
            existing = self.repository.get_by_slug(update_data.slug)
            if existing:
                raise ConflictException(
                    message="Product slug already exists",
                    details={"field": "slug"}
                )

        update_dict = update_data.model_dump(exclude_unset=True)
        return self.repository.update(product, **update_dict)

    def update_stock(
        self,
        product_id: str,
        quantity_delta: int,
        reason: Optional[str] = None
    ) -> Product:
        """
        Update product stock quantity.

        Args:
            product_id: Product ID
            quantity_delta: Change in quantity (positive or negative)
            reason: Optional reason for stock update

        Returns:
            Updated product

        Raises:
            ValidationException: If insufficient stock
        """
        product = self.get_or_404(product_id)

        # Check if we have enough stock for negative adjustments
        if quantity_delta < 0 and product.stock_quantity + quantity_delta < 0:
            raise ValidationException(
                message="Insufficient stock quantity",
                field="stock_quantity"
            )

        updated_product = self.repository.update_stock(product_id, quantity_delta)
        return updated_product

    def get_featured_products(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Product], int]:
        """Get featured products."""
        products = self.repository.get_featured_products(skip=skip, limit=limit)
        total = self.repository.count(filters={"is_featured": True, "is_active": True})
        return products, total

    def get_products_by_category(
        self,
        category_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Product], int]:
        """Get products by category."""
        products = self.repository.get_by_category(category_id, skip=skip, limit=limit)
        total = self.repository.count(filters={"category_id": category_id, "is_active": True})
        return products, total

    def search_products(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Product], int]:
        """Search products."""
        products = self.repository.search_products(search_term, skip=skip, limit=limit)
        # Note: Simplified count
        total = len(products)
        return products, total

    def get_low_stock_products(self, limit: int = 100) -> list[Product]:
        """Get products with low stock."""
        return self.repository.get_low_stock_products(limit=limit)

    def filter_by_price_range(
        self,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Product], int]:
        """Filter products by price range."""
        products = self.repository.filter_by_price_range(
            min_price=min_price,
            max_price=max_price,
            skip=skip,
            limit=limit
        )
        # Note: Simplified count
        total = len(products)
        return products, total

    def check_availability(self, product_id: str, quantity: int) -> bool:
        """
        Check if product is available in requested quantity.

        Args:
            product_id: Product ID
            quantity: Requested quantity

        Returns:
            True if available, False otherwise
        """
        product = self.get_or_404(product_id)
        return product.is_active and product.stock_quantity >= quantity

