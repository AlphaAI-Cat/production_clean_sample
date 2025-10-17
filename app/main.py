"""
FastAPI Application Entry Point.
Main application configuration and initialization.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.core.logging_config import setup_logging, get_logger
from app.core.exceptions import (
    BaseAPIException,
    api_exception_handler,
    validation_exception_handler,
    http_exception_handler,
    unhandled_exception_handler,
)
from app.core.middleware import (
    RequestLoggingMiddleware,
    RateLimitMiddleware,
    SecurityHeadersMiddleware,
)
from app.api.v1.router import api_router
from app.api.dependencies import engine
from app.models.base import Base

# Setup logging
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting application...")
    
    # Create database tables
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    logger.info("Application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    engine.dispose()
    logger.info("Application shutdown complete")


def create_application() -> FastAPI:
    """
    Create and configure FastAPI application.
    
    Returns:
        Configured FastAPI application instance
    """
    settings = get_settings()
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="""
        # FastAPI Production-Ready Application
        
        A comprehensive e-commerce API built with FastAPI, demonstrating FAANG-level
        production standards and best practices.
        
        ## Features
        
        - **Authentication & Authorization**: JWT-based authentication with role-based access control
        - **User Management**: Complete user CRUD operations with profile management
        - **Product Catalog**: Product and category management with inventory tracking
        - **Order Processing**: Full order lifecycle management with payment tracking
        - **Health Checks**: Kubernetes-ready health and readiness probes
        - **API Versioning**: Structured API versioning for backward compatibility
        - **Comprehensive Documentation**: Auto-generated OpenAPI documentation
        - **Security**: Industry-standard security headers and practices
        - **Logging**: Structured JSON logging with correlation IDs
        - **Rate Limiting**: Request rate limiting for API protection
        - **Error Handling**: Consistent error responses with detailed information
        
        ## Architecture
        
        This application follows clean architecture principles:
        
        - **Models**: SQLAlchemy ORM models for database entities
        - **Schemas**: Pydantic schemas for request/response validation
        - **Repositories**: Data access layer implementing repository pattern
        - **Services**: Business logic layer with domain-specific operations
        - **API**: RESTful endpoints with proper HTTP methods and status codes
        - **Middleware**: Cross-cutting concerns (logging, security, rate limiting)
        
        ## Authentication
        
        Most endpoints require authentication. To authenticate:
        
        1. Register a new user at `/api/v1/auth/register`
        2. Login at `/api/v1/auth/login` to get access token
        3. Use the token in the Authorization header: `Bearer {your_token}`
        
        ## Role-Based Access Control
        
        - **Admin**: Full access to all endpoints
        - **Manager**: Can manage products, categories, and orders
        - **User**: Can view products, manage own profile, and create orders
        - **Guest**: Public read-only access to products and categories
        """,
        openapi_tags=[
            {
                "name": "Health",
                "description": "Health check and system status endpoints"
            },
            {
                "name": "Authentication",
                "description": "User authentication and token management"
            },
            {
                "name": "Users",
                "description": "User management and profile operations"
            },
            {
                "name": "Products",
                "description": "Product catalog and inventory management"
            },
            {
                "name": "Categories",
                "description": "Product category management"
            },
            {
                "name": "Orders",
                "description": "Order processing and management"
            },
        ],
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        debug=settings.DEBUG,
        lifespan=lifespan,
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )
    
    # Add custom middleware
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    
    # Add rate limiting (only in production)
    if settings.is_production:
        app.add_middleware(
            RateLimitMiddleware,
            calls=settings.RATE_LIMIT_PER_MINUTE,
            period=60
        )
    
    # Register exception handlers
    app.add_exception_handler(BaseAPIException, api_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
    
    # Include API router
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)
    
    # Root endpoint
    @app.get("/", tags=["Root"])
    async def root():
        """
        Root endpoint with API information.
        """
        return {
            "message": "Welcome to FastAPI Production Application",
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
            "docs": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json",
            "health": f"{settings.API_V1_PREFIX}/health",
        }
    
    return app


# Create application instance
app = create_application()


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )

