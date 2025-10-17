"""
Order and OrderItem models for order management.
Implements order processing and transaction tracking.
"""

from sqlalchemy import Column, String, Float, Integer, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
import enum

from app.models.base import Base


class OrderStatus(str, enum.Enum):
    """Order status enumeration for order lifecycle tracking."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentMethod(str, enum.Enum):
    """Payment method enumeration."""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    BANK_TRANSFER = "bank_transfer"
    CASH_ON_DELIVERY = "cash_on_delivery"


class PaymentStatus(str, enum.Enum):
    """Payment status enumeration."""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class Order(Base):
    """
    Order model for managing customer orders.
    Tracks order details, status, and payment information.
    """

    # Order identification
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    
    # User relationship
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    user = relationship("User", back_populates="orders")
    
    # Order status
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    
    # Pricing
    subtotal = Column(Float, nullable=False)
    tax = Column(Float, default=0.0, nullable=False)
    shipping_cost = Column(Float, default=0.0, nullable=False)
    discount = Column(Float, default=0.0, nullable=False)
    total = Column(Float, nullable=False)
    
    # Payment
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    payment_status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    payment_transaction_id = Column(String(200), nullable=True)
    
    # Shipping information
    shipping_address = Column(Text, nullable=False)
    shipping_city = Column(String(100), nullable=False)
    shipping_state = Column(String(100), nullable=True)
    shipping_country = Column(String(100), nullable=False)
    shipping_postal_code = Column(String(20), nullable=False)
    shipping_phone = Column(String(20), nullable=True)
    
    # Billing information
    billing_address = Column(Text, nullable=True)
    billing_city = Column(String(100), nullable=True)
    billing_state = Column(String(100), nullable=True)
    billing_country = Column(String(100), nullable=True)
    billing_postal_code = Column(String(20), nullable=True)
    
    # Additional information
    customer_notes = Column(Text, nullable=True)
    admin_notes = Column(Text, nullable=True)
    tracking_number = Column(String(100), nullable=True)
    estimated_delivery = Column(String(50), nullable=True)
    
    # Relationships
    items = relationship("OrderItem", back_populates="order", lazy="selectin", cascade="all, delete-orphan")

    def calculate_total(self) -> None:
        """Calculate and update order total."""
        self.total = self.subtotal + self.tax + self.shipping_cost - self.discount

    @property
    def item_count(self) -> int:
        """Get total number of items in order."""
        return sum(item.quantity for item in self.items)

    def __repr__(self) -> str:
        """String representation of the order."""
        return f"<Order(id={self.id}, order_number={self.order_number}, status={self.status})>"


class OrderItem(Base):
    """
    Order item model for individual products in an order.
    Represents line items in an order.
    """

    # Order relationship
    order_id = Column(String(36), ForeignKey("orders.id"), nullable=False, index=True)
    order = relationship("Order", back_populates="items")
    
    # Product relationship
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False, index=True)
    product = relationship("Product", back_populates="order_items")
    
    # Item details (snapshot at time of order)
    product_name = Column(String(200), nullable=False)
    product_sku = Column(String(100), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    subtotal = Column(Float, nullable=False)
    
    # Additional information
    discount = Column(Float, default=0.0, nullable=False)
    notes = Column(Text, nullable=True)

    def calculate_subtotal(self) -> None:
        """Calculate and update item subtotal."""
        self.subtotal = (self.unit_price * self.quantity) - self.discount

    def __repr__(self) -> str:
        """String representation of the order item."""
        return f"<OrderItem(id={self.id}, product={self.product_name}, quantity={self.quantity})>"

