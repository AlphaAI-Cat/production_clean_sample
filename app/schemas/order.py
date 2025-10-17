"""
Order-related Pydantic schemas for validation and serialization.
Provides request/response models for order operations.
"""

from typing import Optional
from pydantic import Field, field_validator

from app.schemas.base import BaseSchema, TimestampSchema
from app.schemas.product import ProductResponse
from app.models.order import OrderStatus, PaymentMethod, PaymentStatus


class OrderItemBase(BaseSchema):
    """Base order item schema."""

    product_id: str = Field(..., description="Product ID")
    quantity: int = Field(..., gt=0, description="Quantity")


class OrderItemCreate(OrderItemBase):
    """Schema for creating an order item."""
    pass


class OrderItemResponse(BaseSchema, TimestampSchema):
    """Schema for order item response."""

    id: str = Field(..., description="Order item ID")
    order_id: str = Field(..., description="Order ID")
    product_id: str = Field(..., description="Product ID")
    product_name: str = Field(..., description="Product name at time of order")
    product_sku: str = Field(..., description="Product SKU at time of order")
    unit_price: float = Field(..., description="Unit price at time of order")
    quantity: int = Field(..., description="Quantity")
    subtotal: float = Field(..., description="Item subtotal")
    discount: float = Field(..., description="Item discount")
    notes: Optional[str] = Field(None, description="Item notes")


class OrderBase(BaseSchema):
    """Base order schema."""

    payment_method: PaymentMethod = Field(..., description="Payment method")
    shipping_address: str = Field(..., min_length=1, description="Shipping address")
    shipping_city: str = Field(..., min_length=1, max_length=100, description="Shipping city")
    shipping_state: Optional[str] = Field(None, max_length=100, description="Shipping state")
    shipping_country: str = Field(..., min_length=1, max_length=100, description="Shipping country")
    shipping_postal_code: str = Field(..., min_length=1, max_length=20, description="Postal code")
    shipping_phone: Optional[str] = Field(None, max_length=20, description="Shipping phone")
    customer_notes: Optional[str] = Field(None, description="Customer notes")


class OrderCreate(OrderBase):
    """Schema for creating an order."""

    items: list[OrderItemCreate] = Field(..., min_length=1, description="Order items")
    billing_address: Optional[str] = Field(None, description="Billing address (if different)")
    billing_city: Optional[str] = Field(None, max_length=100)
    billing_state: Optional[str] = Field(None, max_length=100)
    billing_country: Optional[str] = Field(None, max_length=100)
    billing_postal_code: Optional[str] = Field(None, max_length=20)

    @field_validator('items')
    @classmethod
    def validate_items(cls, v: list[OrderItemCreate]) -> list[OrderItemCreate]:
        """Validate order items."""
        if not v:
            raise ValueError('Order must contain at least one item')
        return v


class OrderUpdate(BaseSchema):
    """Schema for updating an order."""

    status: Optional[OrderStatus] = Field(None, description="Order status")
    shipping_address: Optional[str] = None
    shipping_city: Optional[str] = Field(None, max_length=100)
    shipping_state: Optional[str] = Field(None, max_length=100)
    shipping_country: Optional[str] = Field(None, max_length=100)
    shipping_postal_code: Optional[str] = Field(None, max_length=20)
    shipping_phone: Optional[str] = Field(None, max_length=20)
    customer_notes: Optional[str] = None
    admin_notes: Optional[str] = None
    tracking_number: Optional[str] = Field(None, max_length=100)
    estimated_delivery: Optional[str] = Field(None, max_length=50)


class OrderStatusUpdate(BaseSchema):
    """Schema for updating order status."""

    status: OrderStatus = Field(..., description="New order status")
    notes: Optional[str] = Field(None, description="Status change notes")


class PaymentUpdate(BaseSchema):
    """Schema for updating payment information."""

    payment_status: PaymentStatus = Field(..., description="Payment status")
    payment_transaction_id: Optional[str] = Field(None, max_length=200, description="Transaction ID")


class OrderResponse(OrderBase, TimestampSchema):
    """Schema for order response."""

    id: str = Field(..., description="Order ID")
    order_number: str = Field(..., description="Order number")
    user_id: str = Field(..., description="User ID")
    status: OrderStatus = Field(..., description="Order status")
    subtotal: float = Field(..., description="Subtotal")
    tax: float = Field(..., description="Tax amount")
    shipping_cost: float = Field(..., description="Shipping cost")
    discount: float = Field(..., description="Discount amount")
    total: float = Field(..., description="Total amount")
    payment_status: PaymentStatus = Field(..., description="Payment status")
    payment_transaction_id: Optional[str] = Field(None, description="Transaction ID")
    admin_notes: Optional[str] = Field(None, description="Admin notes")
    tracking_number: Optional[str] = Field(None, description="Tracking number")
    estimated_delivery: Optional[str] = Field(None, description="Estimated delivery")
    items: list[OrderItemResponse] = Field(..., description="Order items")
    item_count: int = Field(..., description="Total number of items")


class OrderListFilter(BaseSchema):
    """Schema for filtering order list."""

    status: Optional[OrderStatus] = Field(None, description="Filter by status")
    payment_status: Optional[PaymentStatus] = Field(None, description="Filter by payment status")
    payment_method: Optional[PaymentMethod] = Field(None, description="Filter by payment method")
    user_id: Optional[str] = Field(None, description="Filter by user")
    search: Optional[str] = Field(None, description="Search by order number")

