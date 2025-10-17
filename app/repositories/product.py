"""
Product and Category repositories for product-related database operations.
Extends base repository with product-specific queries.
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from app.repositories.base import BaseRepository
from app.models.product import Product, Category


class CategoryRepository(BaseRepository[Category]):
    """Repository for Category model with specialized queries."""

    def __init__(self, db: Session):
        """Initialize category repository."""
        super().__init__(Category, db)

    def get_by_slug(self, slug: str) -> Optional[Category]:
        """
        Get category by slug.

        Args:
            slug: Category slug

        Returns:
            Category instance or None
        """
        return self.db.query(Category).filter(Category.slug == slug).first()

    def get_active_categories(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Category]:
        """
        Get all active categories.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of active categories
        """
        return (
            self.db.query(Category)
            .filter(Category.is_active == True)
            .order_by(Category.display_order)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_root_categories(self) -> list[Category]:
        """
        Get all root categories (no parent).

        Returns:
            List of root categories
        """
        return (
            self.db.query(Category)
            .filter(Category.parent_id.is_(None))
            .filter(Category.is_active == True)
            .order_by(Category.display_order)
            .all()
        )

    def get_subcategories(self, parent_id: str) -> list[Category]:
        """
        Get subcategories of a parent category.

        Args:
            parent_id: Parent category ID

        Returns:
            List of subcategories
        """
        return (
            self.db.query(Category)
            .filter(Category.parent_id == parent_id)
            .filter(Category.is_active == True)
            .order_by(Category.display_order)
            .all()
        )


class ProductRepository(BaseRepository[Product]):
    """Repository for Product model with specialized queries."""

    def __init__(self, db: Session):
        """Initialize product repository."""
        super().__init__(Product, db)

    def get_by_slug(self, slug: str) -> Optional[Product]:
        """
        Get product by slug.

        Args:
            slug: Product slug

        Returns:
            Product instance or None
        """
        return self.db.query(Product).filter(Product.slug == slug).first()

    def get_by_sku(self, sku: str) -> Optional[Product]:
        """
        Get product by SKU.

        Args:
            sku: Product SKU

        Returns:
            Product instance or None
        """
        return self.db.query(Product).filter(Product.sku == sku).first()

    def get_active_products(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Product]:
        """
        Get all active products.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of active products
        """
        return (
            self.db.query(Product)
            .filter(Product.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_featured_products(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Product]:
        """
        Get featured products.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of featured products
        """
        return (
            self.db.query(Product)
            .filter(Product.is_featured == True)
            .filter(Product.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_category(
        self,
        category_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> list[Product]:
        """
        Get products by category.

        Args:
            category_id: Category ID
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of products
        """
        return (
            self.db.query(Product)
            .filter(Product.category_id == category_id)
            .filter(Product.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_in_stock_products(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Product]:
        """
        Get products that are in stock.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of in-stock products
        """
        return (
            self.db.query(Product)
            .filter(Product.stock_quantity > 0)
            .filter(Product.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_low_stock_products(self, limit: int = 100) -> list[Product]:
        """
        Get products with low stock.

        Args:
            limit: Maximum number of records

        Returns:
            List of low-stock products
        """
        return (
            self.db.query(Product)
            .filter(
                and_(
                    Product.stock_quantity > 0,
                    Product.stock_quantity <= Product.low_stock_threshold
                )
            )
            .filter(Product.is_active == True)
            .limit(limit)
            .all()
        )

    def search_products(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 100
    ) -> list[Product]:
        """
        Search products by name, description, or SKU.

        Args:
            search_term: Search term
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of matching products
        """
        search_pattern = f"%{search_term}%"
        return (
            self.db.query(Product)
            .filter(
                or_(
                    Product.name.ilike(search_pattern),
                    Product.description.ilike(search_pattern),
                    Product.sku.ilike(search_pattern),
                )
            )
            .filter(Product.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def filter_by_price_range(
        self,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        skip: int = 0,
        limit: int = 100
    ) -> list[Product]:
        """
        Filter products by price range.

        Args:
            min_price: Minimum price
            max_price: Maximum price
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of products in price range
        """
        query = self.db.query(Product).filter(Product.is_active == True)

        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)

        return query.offset(skip).limit(limit).all()

    def update_stock(self, product_id: str, quantity_delta: int) -> Optional[Product]:
        """
        Update product stock quantity.

        Args:
            product_id: Product ID
            quantity_delta: Change in quantity (positive or negative)

        Returns:
            Updated product or None if not found
        """
        product = self.get_by_id(product_id)
        if product:
            product.stock_quantity += quantity_delta
            if product.stock_quantity < 0:
                product.stock_quantity = 0
            self.db.commit()
            self.db.refresh(product)
        return product

