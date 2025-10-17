"""
Order and OrderItem repositories for order-related database operations.
Extends base repository with order-specific queries.
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.repositories.base import BaseRepository
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus


class OrderItemRepository(BaseRepository[OrderItem]):
    """Repository for OrderItem model."""

    def __init__(self, db: Session):
        """Initialize order item repository."""
        super().__init__(OrderItem, db)

    def get_by_order(self, order_id: str) -> list[OrderItem]:
        """
        Get all items for an order.

        Args:
            order_id: Order ID

        Returns:
            List of order items
        """
        return (
            self.db.query(OrderItem)
            .filter(OrderItem.order_id == order_id)
            .all()
        )


class OrderRepository(BaseRepository[Order]):
    """Repository for Order model with specialized queries."""

    def __init__(self, db: Session):
        """Initialize order repository."""
        super().__init__(Order, db)

    def get_by_order_number(self, order_number: str) -> Optional[Order]:
        """
        Get order by order number.

        Args:
            order_number: Order number

        Returns:
            Order instance or None
        """
        return (
            self.db.query(Order)
            .filter(Order.order_number == order_number)
            .first()
        )

    def get_by_user(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> list[Order]:
        """
        Get orders for a specific user.

        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of orders
        """
        return (
            self.db.query(Order)
            .filter(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_user_orders(self, user_id: str) -> int:
        """
        Count total orders for a user.

        Args:
            user_id: User ID

        Returns:
            Number of orders
        """
        return (
            self.db.query(func.count(Order.id))
            .filter(Order.user_id == user_id)
            .scalar()
        )

    def get_by_status(
        self,
        status: OrderStatus,
        skip: int = 0,
        limit: int = 100
    ) -> list[Order]:
        """
        Get orders by status.

        Args:
            status: Order status
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of orders
        """
        return (
            self.db.query(Order)
            .filter(Order.status == status)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_payment_status(
        self,
        payment_status: PaymentStatus,
        skip: int = 0,
        limit: int = 100
    ) -> list[Order]:
        """
        Get orders by payment status.

        Args:
            payment_status: Payment status
            skip: Number of records to skip
            limit: Maximum number of records

        Returns:
            List of orders
        """
        return (
            self.db.query(Order)
            .filter(Order.payment_status == payment_status)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_recent_orders(self, days: int = 30, limit: int = 100) -> list[Order]:
        """
        Get recent orders within specified days.

        Args:
            days: Number of days to look back
            limit: Maximum number of records

        Returns:
            List of recent orders
        """
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return (
            self.db.query(Order)
            .filter(Order.created_at >= cutoff_date)
            .order_by(Order.created_at.desc())
            .limit(limit)
            .all()
        )

    def get_total_revenue(self, user_id: Optional[str] = None) -> float:
        """
        Calculate total revenue from completed orders.

        Args:
            user_id: Optional user ID to filter by

        Returns:
            Total revenue amount
        """
        query = (
            self.db.query(func.sum(Order.total))
            .filter(Order.payment_status == PaymentStatus.COMPLETED)
        )
        
        if user_id:
            query = query.filter(Order.user_id == user_id)
        
        result = query.scalar()
        return float(result) if result else 0.0

    def generate_order_number(self) -> str:
        """
        Generate a unique order number.

        Returns:
            Unique order number
        """
        from datetime import datetime
        import random
        
        timestamp = datetime.utcnow().strftime("%Y%m%d")
        random_part = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        order_number = f"ORD-{timestamp}-{random_part}"
        
        # Ensure uniqueness
        while self.get_by_order_number(order_number):
            random_part = ''.join([str(random.randint(0, 9)) for _ in range(6)])
            order_number = f"ORD-{timestamp}-{random_part}"
        
        return order_number

