"""
Order service for order-related business logic.
Handles order creation, processing, and management.
"""

from typing import Optional
from sqlalchemy.orm import Session

from app.services.base import BaseService
from app.repositories.order import OrderRepository, OrderItemRepository
from app.repositories.product import ProductRepository
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.schemas.order import OrderCreate, OrderUpdate
from app.core.exceptions import (
    BadRequestException,
    ValidationException,
)


class OrderService(BaseService[Order, OrderRepository]):
    """Service for order-related operations."""

    def __init__(self, db: Session):
        """Initialize order service."""
        super().__init__(OrderRepository, db)
        self.product_repository = ProductRepository(db)
        self.order_item_repository = OrderItemRepository(db)

    def create_order(self, user_id: str, order_data: OrderCreate) -> Order:
        """
        Create a new order.

        Args:
            user_id: User ID
            order_data: Order creation data

        Returns:
            Created order

        Raises:
            ValidationException: If validation fails
            BadRequestException: If products not available
        """
        # Validate items and calculate totals
        subtotal = 0.0
        order_items_data = []

        for item in order_data.items:
            # Get product
            product = self.product_repository.get_or_404(item.product_id)

            # Check if product is active
            if not product.is_active:
                raise BadRequestException(
                    f"Product {product.name} is not available"
                )

            # Check stock availability
            if product.stock_quantity < item.quantity:
                raise ValidationException(
                    message=f"Insufficient stock for {product.name}. "
                            f"Available: {product.stock_quantity}, "
                            f"Requested: {item.quantity}",
                    field="quantity"
                )

            # Calculate item subtotal
            item_subtotal = product.price * item.quantity

            # Store item data
            order_items_data.append({
                "product_id": product.id,
                "product_name": product.name,
                "product_sku": product.sku,
                "unit_price": product.price,
                "quantity": item.quantity,
                "subtotal": item_subtotal,
                "discount": 0.0,
            })

            subtotal += item_subtotal

        # Calculate tax and total (simplified - 10% tax)
        tax = subtotal * 0.10
        shipping_cost = 10.0  # Flat shipping rate
        total = subtotal + tax + shipping_cost

        # Generate order number
        order_number = self.repository.generate_order_number()

        # Create order
        order = self.repository.create(
            order_number=order_number,
            user_id=user_id,
            status=OrderStatus.PENDING,
            payment_method=order_data.payment_method,
            payment_status=PaymentStatus.PENDING,
            subtotal=subtotal,
            tax=tax,
            shipping_cost=shipping_cost,
            discount=0.0,
            total=total,
            shipping_address=order_data.shipping_address,
            shipping_city=order_data.shipping_city,
            shipping_state=order_data.shipping_state,
            shipping_country=order_data.shipping_country,
            shipping_postal_code=order_data.shipping_postal_code,
            shipping_phone=order_data.shipping_phone,
            billing_address=order_data.billing_address,
            billing_city=order_data.billing_city,
            billing_state=order_data.billing_state,
            billing_country=order_data.billing_country,
            billing_postal_code=order_data.billing_postal_code,
            customer_notes=order_data.customer_notes,
        )

        # Create order items
        for item_data in order_items_data:
            self.order_item_repository.create(
                order_id=order.id,
                **item_data
            )

        # Update product stock
        for item in order_data.items:
            self.product_repository.update_stock(item.product_id, -item.quantity)

        # Refresh order to get items
        self.db.refresh(order)
        return order

    def update_order(self, order_id: str, update_data: OrderUpdate) -> Order:
        """
        Update an order.

        Args:
            order_id: Order ID
            update_data: Update data

        Returns:
            Updated order
        """
        order = self.get_or_404(order_id)

        # Prevent updates to completed/cancelled orders
        if order.status in [OrderStatus.DELIVERED, OrderStatus.CANCELLED, OrderStatus.REFUNDED]:
            raise BadRequestException(
                f"Cannot update order in {order.status.value} status"
            )

        update_dict = update_data.model_dump(exclude_unset=True)
        return self.repository.update(order, **update_dict)

    def update_order_status(
        self,
        order_id: str,
        status: OrderStatus,
        notes: Optional[str] = None
    ) -> Order:
        """
        Update order status.

        Args:
            order_id: Order ID
            status: New status
            notes: Optional notes

        Returns:
            Updated order
        """
        order = self.get_or_404(order_id)

        # Validate status transition
        self._validate_status_transition(order.status, status)

        update_data = {"status": status}
        if notes:
            update_data["admin_notes"] = notes

        return self.repository.update(order, **update_data)

    def update_payment_status(
        self,
        order_id: str,
        payment_status: PaymentStatus,
        transaction_id: Optional[str] = None
    ) -> Order:
        """
        Update payment status.

        Args:
            order_id: Order ID
            payment_status: New payment status
            transaction_id: Optional transaction ID

        Returns:
            Updated order
        """
        order = self.get_or_404(order_id)

        update_data = {"payment_status": payment_status}
        if transaction_id:
            update_data["payment_transaction_id"] = transaction_id

        # If payment completed, update order status
        if payment_status == PaymentStatus.COMPLETED and order.status == OrderStatus.PENDING:
            update_data["status"] = OrderStatus.CONFIRMED

        return self.repository.update(order, **update_data)

    def cancel_order(self, order_id: str, reason: Optional[str] = None) -> Order:
        """
        Cancel an order and restore stock.

        Args:
            order_id: Order ID
            reason: Optional cancellation reason

        Returns:
            Updated order
        """
        order = self.get_or_404(order_id)

        # Can only cancel pending or confirmed orders
        if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
            raise BadRequestException(
                f"Cannot cancel order in {order.status.value} status"
            )

        # Restore stock for all items
        for item in order.items:
            self.product_repository.update_stock(item.product_id, item.quantity)

        # Update order status
        update_data = {
            "status": OrderStatus.CANCELLED,
            "payment_status": PaymentStatus.FAILED,
        }
        if reason:
            update_data["admin_notes"] = reason

        return self.repository.update(order, **update_data)

    def get_user_orders(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Order], int]:
        """
        Get orders for a user.

        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            Tuple of (orders list, total count)
        """
        orders = self.repository.get_by_user(user_id, skip=skip, limit=limit)
        total = self.repository.count_user_orders(user_id)
        return orders, total

    def get_orders_by_status(
        self,
        status: OrderStatus,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Order], int]:
        """Get orders by status."""
        orders = self.repository.get_by_status(status, skip=skip, limit=limit)
        total = self.repository.count(filters={"status": status})
        return orders, total

    def get_total_revenue(self, user_id: Optional[str] = None) -> float:
        """Get total revenue from completed orders."""
        return self.repository.get_total_revenue(user_id=user_id)

    def _validate_status_transition(
        self,
        current_status: OrderStatus,
        new_status: OrderStatus
    ) -> None:
        """
        Validate order status transition.

        Args:
            current_status: Current order status
            new_status: Desired new status

        Raises:
            BadRequestException: If transition is invalid
        """
        # Define valid transitions
        valid_transitions = {
            OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
            OrderStatus.CONFIRMED: [OrderStatus.PROCESSING, OrderStatus.CANCELLED],
            OrderStatus.PROCESSING: [OrderStatus.SHIPPED, OrderStatus.CANCELLED],
            OrderStatus.SHIPPED: [OrderStatus.DELIVERED],
            OrderStatus.DELIVERED: [OrderStatus.REFUNDED],
            OrderStatus.CANCELLED: [],  # Cannot transition from cancelled
            OrderStatus.REFUNDED: [],  # Cannot transition from refunded
        }

        if new_status not in valid_transitions.get(current_status, []):
            raise BadRequestException(
                f"Cannot transition from {current_status.value} to {new_status.value}"
            )

