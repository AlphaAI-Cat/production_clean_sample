"""
API v1 router configuration.
Aggregates all v1 endpoints into a single router.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import health, auth, users, products, orders

# Create main v1 router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(products.router)
api_router.include_router(products.category_router)
api_router.include_router(orders.router)

