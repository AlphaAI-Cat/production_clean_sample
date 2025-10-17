"""
Order management endpoints.
Provides CRUD operations for order management and processing.
"""

from fastapi import APIRouter, Depends, status

from app.schemas.order import (
    OrderCreate, OrderUpdate, OrderResponse, OrderStatusUpdate,
    PaymentUpdate, OrderListFilter
)
from app.schemas.base import PaginationParams, PaginatedResponse, SuccessResponse
from app.services.order import OrderService
from app.api.dependencies import (
    get_order_service,
    get_current_active_user,
    require_manager_or_admin
)
from app.models.user import User
from app.models.order import OrderStatus

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get(
    "",
    response_model=PaginatedResponse[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="List all orders",
    description="Get paginated list of orders (manager/admin only)"
)
async def list_orders(
    pagination: PaginationParams = Depends(),
    filters: OrderListFilter = Depends(),
    order_service: OrderService = Depends(get_order_service),
    _: User = Depends(require_manager_or_admin)
) -> PaginatedResponse[OrderResponse]:
    """
    List all orders with pagination and filtering.
    
    Requires: Manager or Admin role
    
    Query Parameters:
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    - **status**: Filter by order status
    - **payment_status**: Filter by payment status
    - **payment_method**: Filter by payment method
    - **user_id**: Filter by user
    - **search**: Search by order number
    """
    filter_dict = filters.model_dump(exclude_unset=True, exclude_none=True)
    
    orders, total = order_service.get_all(
        skip=pagination.offset,
        limit=pagination.limit,
        filters=filter_dict
    )
    
    return PaginatedResponse[OrderResponse].create(
        items=[OrderResponse.model_validate(order) for order in orders],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get(
    "/me",
    response_model=PaginatedResponse[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="Get my orders",
    description="Get orders for the current user"
)
async def list_my_orders(
    pagination: PaginationParams = Depends(),
    order_service: OrderService = Depends(get_order_service),
    current_user: User = Depends(get_current_active_user)
) -> PaginatedResponse[OrderResponse]:
    """
    Get orders for the currently authenticated user.
    
    Returns all orders placed by the current user.
    """
    orders, total = order_service.get_user_orders(
        user_id=current_user.id,
        skip=pagination.offset,
        limit=pagination.limit
    )
    
    return PaginatedResponse[OrderResponse].create(
        items=[OrderResponse.model_validate(order) for order in orders],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get(
    "/status/{status}",
    response_model=PaginatedResponse[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="Get orders by status",
    description="Get orders filtered by status (manager/admin only)"
)
async def list_orders_by_status(
    status: OrderStatus,
    pagination: PaginationParams = Depends(),
    order_service: OrderService = Depends(get_order_service),
    _: User = Depends(require_manager_or_admin)
) -> PaginatedResponse[OrderResponse]:
    """
    Get orders by status.
    
    Requires: Manager or Admin role
    """
    orders, total = order_service.get_orders_by_status(
        status=status,
        skip=pagination.offset,
        limit=pagination.limit
    )
    
    return PaginatedResponse[OrderResponse].create(
        items=[OrderResponse.model_validate(order) for order in orders],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Get order by ID",
    description="Get detailed information about a specific order"
)
async def get_order(
    order_id: str,
    order_service: OrderService = Depends(get_order_service),
    current_user: User = Depends(get_current_active_user)
) -> OrderResponse:
    """
    Get order by ID.
    
    Users can view their own orders.
    Managers and admins can view any order.
    """
    from app.core.exceptions import ForbiddenException
    from app.models.user import UserRole
    
    order = order_service.get_or_404(order_id)
    
    # Check if user can access this order
    if (order.user_id != current_user.id and 
        current_user.role not in [UserRole.ADMIN, UserRole.MANAGER] and
        not current_user.is_superuser):
        raise ForbiddenException("Cannot access other user's orders")
    
    return OrderResponse.model_validate(order)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create order",
    description="Create a new order"
)
async def create_order(
    order_data: OrderCreate,
    order_service: OrderService = Depends(get_order_service),
    current_user: User = Depends(get_current_active_user)
) -> OrderResponse:
    """
    Create a new order.
    
    - **items**: List of order items with product_id and quantity
    - **payment_method**: Payment method for the order
    - **shipping_address**: Full shipping address details
    - **billing_address**: Optional billing address (if different from shipping)
    - **customer_notes**: Optional notes from customer
    
    Order will be created in PENDING status.
    Product stock will be automatically decreased.
    """
    order = order_service.create_order(current_user.id, order_data)
    return OrderResponse.model_validate(order)


@router.put(
    "/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update order",
    description="Update order information (manager/admin only)"
)
async def update_order(
    order_id: str,
    update_data: OrderUpdate,
    order_service: OrderService = Depends(get_order_service),
    _: User = Depends(require_manager_or_admin)
) -> OrderResponse:
    """
    Update order information.
    
    Requires: Manager or Admin role
    
    Cannot update orders in DELIVERED, CANCELLED, or REFUNDED status.
    """
    order = order_service.update_order(order_id, update_data)
    return OrderResponse.model_validate(order)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update order status",
    description="Update order status (manager/admin only)"
)
async def update_order_status(
    order_id: str,
    status_data: OrderStatusUpdate,
    order_service: OrderService = Depends(get_order_service),
    _: User = Depends(require_manager_or_admin)
) -> OrderResponse:
    """
    Update order status.
    
    Requires: Manager or Admin role
    
    Valid status transitions:
    - PENDING → CONFIRMED, CANCELLED
    - CONFIRMED → PROCESSING, CANCELLED
    - PROCESSING → SHIPPED, CANCELLED
    - SHIPPED → DELIVERED
    - DELIVERED → REFUNDED
    """
    order = order_service.update_order_status(
        order_id=order_id,
        status=status_data.status,
        notes=status_data.notes
    )
    return OrderResponse.model_validate(order)


@router.patch(
    "/{order_id}/payment",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update payment status",
    description="Update order payment status (manager/admin only)"
)
async def update_payment_status(
    order_id: str,
    payment_data: PaymentUpdate,
    order_service: OrderService = Depends(get_order_service),
    _: User = Depends(require_manager_or_admin)
) -> OrderResponse:
    """
    Update order payment status.
    
    Requires: Manager or Admin role
    
    If payment is marked as completed, order status will be
    automatically updated to CONFIRMED (if currently PENDING).
    """
    order = order_service.update_payment_status(
        order_id=order_id,
        payment_status=payment_data.payment_status,
        transaction_id=payment_data.payment_transaction_id
    )
    return OrderResponse.model_validate(order)


@router.post(
    "/{order_id}/cancel",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Cancel order",
    description="Cancel an order"
)
async def cancel_order(
    order_id: str,
    order_service: OrderService = Depends(get_order_service),
    current_user: User = Depends(get_current_active_user)
) -> OrderResponse:
    """
    Cancel an order.
    
    Users can cancel their own orders if in PENDING or CONFIRMED status.
    Managers and admins can cancel any order.
    
    Canceling will restore product stock.
    """
    from app.core.exceptions import ForbiddenException
    from app.models.user import UserRole
    
    order = order_service.get_or_404(order_id)
    
    # Check if user can cancel this order
    if (order.user_id != current_user.id and 
        current_user.role not in [UserRole.ADMIN, UserRole.MANAGER] and
        not current_user.is_superuser):
        raise ForbiddenException("Cannot cancel other user's orders")
    
    order = order_service.cancel_order(order_id)
    return OrderResponse.model_validate(order)


@router.get(
    "/analytics/revenue",
    status_code=status.HTTP_200_OK,
    summary="Get total revenue",
    description="Get total revenue from completed orders (admin only)"
)
async def get_revenue(
    order_service: OrderService = Depends(get_order_service),
    _: User = Depends(require_manager_or_admin)
) -> dict:
    """
    Get total revenue from completed orders.
    
    Requires: Manager or Admin role
    
    Returns total revenue from all orders with completed payment.
    """
    total_revenue = order_service.get_total_revenue()
    
    return {
        "total_revenue": total_revenue,
        "currency": "USD"
    }

