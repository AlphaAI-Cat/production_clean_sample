"""
Product and Category management endpoints.
Provides CRUD operations for products and categories.
"""

from fastapi import APIRouter, Depends, status

from app.schemas.product import (
    ProductCreate, ProductUpdate, ProductResponse, ProductListFilter,
    CategoryCreate, CategoryUpdate, CategoryResponse, StockUpdate
)
from app.schemas.base import PaginationParams, PaginatedResponse, SuccessResponse
from app.services.product import ProductService, CategoryService
from app.api.dependencies import (
    get_product_service,
    get_category_service,
    get_current_active_user,
    require_manager_or_admin
)
from app.models.user import User

router = APIRouter(prefix="/products", tags=["Products"])
category_router = APIRouter(prefix="/categories", tags=["Categories"])


# ============================================================================
# PRODUCT ENDPOINTS
# ============================================================================

@router.get(
    "",
    response_model=PaginatedResponse[ProductResponse],
    status_code=status.HTTP_200_OK,
    summary="List all products",
    description="Get paginated list of products with filtering"
)
async def list_products(
    pagination: PaginationParams = Depends(),
    filters: ProductListFilter = Depends(),
    product_service: ProductService = Depends(get_product_service)
) -> PaginatedResponse[ProductResponse]:
    """
    List all products with pagination and filtering.
    
    Public endpoint - no authentication required.
    
    Query Parameters:
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    - **category_id**: Filter by category
    - **is_active**: Filter by active status
    - **is_featured**: Filter by featured status
    - **is_in_stock**: Filter by stock availability
    - **min_price**: Minimum price filter
    - **max_price**: Maximum price filter
    - **search**: Search by name, description, or SKU
    """
    filter_dict = filters.model_dump(exclude_unset=True, exclude_none=True)
    
    # Handle special filters
    search_term = filter_dict.pop('search', None)
    min_price = filter_dict.pop('min_price', None)
    max_price = filter_dict.pop('max_price', None)
    
    if search_term:
        products, total = product_service.search_products(
            search_term=search_term,
            skip=pagination.offset,
            limit=pagination.limit
        )
    elif min_price is not None or max_price is not None:
        products, total = product_service.filter_by_price_range(
            min_price=min_price,
            max_price=max_price,
            skip=pagination.offset,
            limit=pagination.limit
        )
    else:
        products, total = product_service.get_all(
            skip=pagination.offset,
            limit=pagination.limit,
            filters=filter_dict
        )
    
    return PaginatedResponse[ProductResponse].create(
        items=[ProductResponse.model_validate(product) for product in products],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get(
    "/featured",
    response_model=PaginatedResponse[ProductResponse],
    status_code=status.HTTP_200_OK,
    summary="Get featured products",
    description="Get list of featured products"
)
async def list_featured_products(
    pagination: PaginationParams = Depends(),
    product_service: ProductService = Depends(get_product_service)
) -> PaginatedResponse[ProductResponse]:
    """Get featured products."""
    products, total = product_service.get_featured_products(
        skip=pagination.offset,
        limit=pagination.limit
    )
    
    return PaginatedResponse[ProductResponse].create(
        items=[ProductResponse.model_validate(product) for product in products],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get(
    "/low-stock",
    response_model=list[ProductResponse],
    status_code=status.HTTP_200_OK,
    summary="Get low stock products",
    description="Get products with low stock (manager/admin only)"
)
async def list_low_stock_products(
    product_service: ProductService = Depends(get_product_service),
    _: User = Depends(require_manager_or_admin)
) -> list[ProductResponse]:
    """
    Get products with low stock.
    
    Requires: Manager or Admin role
    """
    products = product_service.get_low_stock_products()
    return [ProductResponse.model_validate(product) for product in products]


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    summary="Get product by ID",
    description="Get detailed information about a specific product"
)
async def get_product(
    product_id: str,
    product_service: ProductService = Depends(get_product_service)
) -> ProductResponse:
    """Get product by ID. Public endpoint."""
    product = product_service.get_or_404(product_id)
    return ProductResponse.model_validate(product)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create product",
    description="Create a new product (manager/admin only)"
)
async def create_product(
    product_data: ProductCreate,
    product_service: ProductService = Depends(get_product_service),
    _: User = Depends(require_manager_or_admin)
) -> ProductResponse:
    """
    Create a new product.
    
    Requires: Manager or Admin role
    """
    product = product_service.create_product(product_data)
    return ProductResponse.model_validate(product)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    summary="Update product",
    description="Update product information (manager/admin only)"
)
async def update_product(
    product_id: str,
    update_data: ProductUpdate,
    product_service: ProductService = Depends(get_product_service),
    _: User = Depends(require_manager_or_admin)
) -> ProductResponse:
    """
    Update product information.
    
    Requires: Manager or Admin role
    """
    product = product_service.update_product(product_id, update_data)
    return ProductResponse.model_validate(product)


@router.delete(
    "/{product_id}",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete product",
    description="Delete a product (admin only)"
)
async def delete_product(
    product_id: str,
    product_service: ProductService = Depends(get_product_service),
    _: User = Depends(require_manager_or_admin)
) -> SuccessResponse:
    """
    Delete a product.
    
    Requires: Manager or Admin role
    """
    product_service.delete(product_id)
    return SuccessResponse(
        success=True,
        message="Product successfully deleted"
    )


@router.post(
    "/{product_id}/stock",
    response_model=ProductResponse,
    status_code=status.HTTP_200_OK,
    summary="Update product stock",
    description="Update product stock quantity (manager/admin only)"
)
async def update_product_stock(
    product_id: str,
    stock_data: StockUpdate,
    product_service: ProductService = Depends(get_product_service),
    _: User = Depends(require_manager_or_admin)
) -> ProductResponse:
    """
    Update product stock quantity.
    
    Requires: Manager or Admin role
    
    - **quantity**: Positive to add stock, negative to remove
    - **reason**: Optional reason for stock adjustment
    """
    product = product_service.update_stock(
        product_id=product_id,
        quantity_delta=stock_data.quantity,
        reason=stock_data.reason
    )
    return ProductResponse.model_validate(product)


# ============================================================================
# CATEGORY ENDPOINTS
# ============================================================================

@category_router.get(
    "",
    response_model=PaginatedResponse[CategoryResponse],
    status_code=status.HTTP_200_OK,
    summary="List all categories",
    description="Get paginated list of categories"
)
async def list_categories(
    pagination: PaginationParams = Depends(),
    category_service: CategoryService = Depends(get_category_service)
) -> PaginatedResponse[CategoryResponse]:
    """List all categories. Public endpoint."""
    categories, total = category_service.get_all(
        skip=pagination.offset,
        limit=pagination.limit
    )
    
    return PaginatedResponse[CategoryResponse].create(
        items=[CategoryResponse.model_validate(category) for category in categories],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@category_router.get(
    "/root",
    response_model=list[CategoryResponse],
    status_code=status.HTTP_200_OK,
    summary="Get root categories",
    description="Get all root-level categories"
)
async def list_root_categories(
    category_service: CategoryService = Depends(get_category_service)
) -> list[CategoryResponse]:
    """Get all root categories (no parent)."""
    categories = category_service.get_root_categories()
    return [CategoryResponse.model_validate(category) for category in categories]


@category_router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK,
    summary="Get category by ID",
    description="Get detailed information about a specific category"
)
async def get_category(
    category_id: str,
    category_service: CategoryService = Depends(get_category_service)
) -> CategoryResponse:
    """Get category by ID. Public endpoint."""
    category = category_service.get_or_404(category_id)
    return CategoryResponse.model_validate(category)


@category_router.get(
    "/{category_id}/subcategories",
    response_model=list[CategoryResponse],
    status_code=status.HTTP_200_OK,
    summary="Get subcategories",
    description="Get all subcategories of a category"
)
async def list_subcategories(
    category_id: str,
    category_service: CategoryService = Depends(get_category_service)
) -> list[CategoryResponse]:
    """Get subcategories of a category."""
    subcategories = category_service.get_subcategories(category_id)
    return [CategoryResponse.model_validate(category) for category in subcategories]


@category_router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create category",
    description="Create a new category (manager/admin only)"
)
async def create_category(
    category_data: CategoryCreate,
    category_service: CategoryService = Depends(get_category_service),
    _: User = Depends(require_manager_or_admin)
) -> CategoryResponse:
    """
    Create a new category.
    
    Requires: Manager or Admin role
    """
    category = category_service.create_category(category_data)
    return CategoryResponse.model_validate(category)


@category_router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK,
    summary="Update category",
    description="Update category information (manager/admin only)"
)
async def update_category(
    category_id: str,
    update_data: CategoryUpdate,
    category_service: CategoryService = Depends(get_category_service),
    _: User = Depends(require_manager_or_admin)
) -> CategoryResponse:
    """
    Update category information.
    
    Requires: Manager or Admin role
    """
    category = category_service.update_category(category_id, update_data)
    return CategoryResponse.model_validate(category)


@category_router.delete(
    "/{category_id}",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete category",
    description="Delete a category (admin only)"
)
async def delete_category(
    category_id: str,
    category_service: CategoryService = Depends(get_category_service),
    _: User = Depends(require_manager_or_admin)
) -> SuccessResponse:
    """
    Delete a category.
    
    Requires: Manager or Admin role
    """
    category_service.delete(category_id)
    return SuccessResponse(
        success=True,
        message="Category successfully deleted"
    )

