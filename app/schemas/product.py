"""
Product-related Pydantic schemas for validation and serialization.
Provides request/response models for product operations.
"""

from typing import Optional
from pydantic import Field, field_validator

from app.schemas.base import BaseSchema, TimestampSchema


class CategoryBase(BaseSchema):
    """Base category schema."""

    name: str = Field(..., min_length=1, max_length=100, description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    slug: str = Field(..., min_length=1, max_length=120, description="URL-friendly slug")
    parent_id: Optional[str] = Field(None, description="Parent category ID")
    is_active: bool = Field(default=True, description="Active status")
    image_url: Optional[str] = Field(None, max_length=500, description="Category image URL")
    display_order: int = Field(default=0, description="Display order")


class CategoryCreate(CategoryBase):
    """Schema for creating a category."""
    pass


class CategoryUpdate(BaseSchema):
    """Schema for updating a category."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    slug: Optional[str] = Field(None, min_length=1, max_length=120)
    parent_id: Optional[str] = None
    is_active: Optional[bool] = None
    image_url: Optional[str] = Field(None, max_length=500)
    display_order: Optional[int] = None


class CategoryResponse(CategoryBase, TimestampSchema):
    """Schema for category response."""

    id: str = Field(..., description="Category ID")


class ProductBase(BaseSchema):
    """Base product schema."""

    name: str = Field(..., min_length=1, max_length=200, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    slug: str = Field(..., min_length=1, max_length=220, description="URL-friendly slug")
    sku: str = Field(..., min_length=1, max_length=100, description="Stock keeping unit")
    price: float = Field(..., gt=0, description="Product price")
    compare_at_price: Optional[float] = Field(None, gt=0, description="Original price for discounts")
    cost_price: Optional[float] = Field(None, gt=0, description="Cost price")
    stock_quantity: int = Field(..., ge=0, description="Stock quantity")
    low_stock_threshold: int = Field(default=10, ge=0, description="Low stock threshold")
    is_active: bool = Field(default=True, description="Active status")
    is_featured: bool = Field(default=False, description="Featured status")
    image_url: Optional[str] = Field(None, max_length=500, description="Primary image URL")
    weight: Optional[float] = Field(None, gt=0, description="Weight in kg")
    dimensions: Optional[str] = Field(None, max_length=100, description="Dimensions (LxWxH)")
    category_id: Optional[str] = Field(None, description="Category ID")


class ProductCreate(ProductBase):
    """Schema for creating a product."""

    @field_validator('compare_at_price')
    @classmethod
    def validate_compare_price(cls, v: Optional[float], info) -> Optional[float]:
        """Validate that compare_at_price is greater than price."""
        if v is not None and 'price' in info.data and v <= info.data['price']:
            raise ValueError('compare_at_price must be greater than price')
        return v


class ProductUpdate(BaseSchema):
    """Schema for updating a product."""

    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    slug: Optional[str] = Field(None, min_length=1, max_length=220)
    price: Optional[float] = Field(None, gt=0)
    compare_at_price: Optional[float] = Field(None, gt=0)
    cost_price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    low_stock_threshold: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None
    image_url: Optional[str] = Field(None, max_length=500)
    weight: Optional[float] = Field(None, gt=0)
    dimensions: Optional[str] = Field(None, max_length=100)
    category_id: Optional[str] = None


class ProductResponse(ProductBase, TimestampSchema):
    """Schema for product response."""

    id: str = Field(..., description="Product ID")
    is_in_stock: bool = Field(..., description="In stock status")
    is_low_stock: bool = Field(..., description="Low stock status")
    discount_percentage: float = Field(..., description="Discount percentage")
    category: Optional[CategoryResponse] = Field(None, description="Product category")


class ProductListFilter(BaseSchema):
    """Schema for filtering product list."""

    category_id: Optional[str] = Field(None, description="Filter by category")
    is_active: Optional[bool] = Field(None, description="Filter by active status")
    is_featured: Optional[bool] = Field(None, description="Filter by featured status")
    is_in_stock: Optional[bool] = Field(None, description="Filter by stock availability")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price")
    search: Optional[str] = Field(None, description="Search by name, description, or SKU")


class StockUpdate(BaseSchema):
    """Schema for updating product stock."""

    quantity: int = Field(..., description="Quantity to add (positive) or remove (negative)")
    reason: Optional[str] = Field(None, description="Reason for stock update")

