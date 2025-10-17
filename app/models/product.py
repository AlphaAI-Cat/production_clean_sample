"""
Product and Category models for e-commerce functionality.
Implements product catalog with categories and inventory management.
"""

from sqlalchemy import Column, String, Float, Integer, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.models.base import Base


class Category(Base):
    """
    Product category model for organizing products.
    Supports hierarchical category structure.
    """

    name = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    slug = Column(String(120), nullable=False, unique=True, index=True)
    parent_id = Column(String(36), ForeignKey("categorys.id"), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Image and metadata
    image_url = Column(String(500), nullable=True)
    display_order = Column(Integer, default=0, nullable=False)
    
    # Relationships
    products = relationship("Product", back_populates="category", lazy="dynamic")
    parent = relationship("Category", remote_side="Category.id", backref="subcategories")

    def __repr__(self) -> str:
        """String representation of the category."""
        return f"<Category(id={self.id}, name={self.name})>"


class Product(Base):
    """
    Product model for e-commerce catalog.
    Stores product information, pricing, and inventory.
    """

    # Basic information
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    slug = Column(String(220), nullable=False, unique=True, index=True)
    sku = Column(String(100), nullable=False, unique=True, index=True)
    
    # Pricing
    price = Column(Float, nullable=False)
    compare_at_price = Column(Float, nullable=True)  # Original price for discounts
    cost_price = Column(Float, nullable=True)  # Cost for margin calculation
    
    # Inventory
    stock_quantity = Column(Integer, default=0, nullable=False)
    low_stock_threshold = Column(Integer, default=10, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False)
    
    # Media
    image_url = Column(String(500), nullable=True)
    images = Column(Text, nullable=True)  # JSON array of image URLs
    
    # Measurements and shipping
    weight = Column(Float, nullable=True)  # in kg
    dimensions = Column(String(100), nullable=True)  # LxWxH
    
    # SEO
    meta_title = Column(String(200), nullable=True)
    meta_description = Column(Text, nullable=True)
    
    # Category relationship
    category_id = Column(String(36), ForeignKey("categorys.id"), nullable=True)
    category = relationship("Category", back_populates="products")
    
    # Order items relationship
    order_items = relationship("OrderItem", back_populates="product", lazy="dynamic")

    @property
    def is_in_stock(self) -> bool:
        """Check if product is in stock."""
        return self.stock_quantity > 0

    @property
    def is_low_stock(self) -> bool:
        """Check if product has low stock."""
        return 0 < self.stock_quantity <= self.low_stock_threshold

    @property
    def discount_percentage(self) -> float:
        """Calculate discount percentage if compare_at_price exists."""
        if self.compare_at_price and self.compare_at_price > self.price:
            return round(((self.compare_at_price - self.price) / self.compare_at_price) * 100, 2)
        return 0.0

    def __repr__(self) -> str:
        """String representation of the product."""
        return f"<Product(id={self.id}, name={self.name}, price={self.price})>"

