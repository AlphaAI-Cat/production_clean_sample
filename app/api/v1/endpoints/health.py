"""
Health check and status endpoints.
Provides system health, readiness, and liveness checks.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.api.dependencies import get_db
from app.schemas.base import BaseSchema
from app.config import get_settings

router = APIRouter(prefix="/health", tags=["Health"])


class HealthResponse(BaseSchema):
    """Health check response schema."""
    status: str
    timestamp: str
    version: str
    environment: str


class DetailedHealthResponse(HealthResponse):
    """Detailed health check response schema."""
    database: str
    uptime: str


@router.get(
    "",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Basic health check",
    description="Returns basic application health status"
)
async def health_check() -> HealthResponse:
    """
    Basic health check endpoint.
    Returns minimal health information.
    """
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )


@router.get(
    "/live",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Liveness probe",
    description="Kubernetes liveness probe endpoint"
)
async def liveness() -> HealthResponse:
    """
    Liveness probe for Kubernetes.
    Indicates if the application is running.
    """
    settings = get_settings()
    return HealthResponse(
        status="alive",
        timestamp=datetime.utcnow().isoformat(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )


@router.get(
    "/ready",
    response_model=DetailedHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Readiness probe",
    description="Kubernetes readiness probe endpoint with dependency checks"
)
async def readiness(db: Session = Depends(get_db)) -> DetailedHealthResponse:
    """
    Readiness probe for Kubernetes.
    Checks if application is ready to serve traffic.
    Includes database connectivity check.
    """
    settings = get_settings()
    
    # Check database connectivity
    try:
        db.execute("SELECT 1")
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return DetailedHealthResponse(
        status="ready" if db_status == "connected" else "not_ready",
        timestamp=datetime.utcnow().isoformat(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        database=db_status,
        uptime="N/A",  # Would track actual uptime in production
    )


@router.get(
    "/ping",
    status_code=status.HTTP_200_OK,
    summary="Simple ping",
    description="Simple ping endpoint for basic connectivity check"
)
async def ping() -> dict:
    """
    Simple ping endpoint.
    Returns a simple pong response.
    """
    return {"message": "pong", "timestamp": datetime.utcnow().isoformat()}

