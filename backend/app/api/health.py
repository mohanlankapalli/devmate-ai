"""
Health check endpoint.

GET /health

Returns the application status, name, and version.
Used by Docker health checks and monitoring tools to confirm the service is running.
No authentication required.
"""

from fastapi import APIRouter
from app.core.config import get_settings

router = APIRouter()


@router.get(
    "/health",
    summary="Health Check",
    description="Returns the current health status of the API. Used by Docker and monitoring tools.",
    tags=["Health"],
)
def health_check() -> dict[str, str]:
    """
    Confirm the API is running.

    Returns:
        A dict with status, app name, and version.
    """
    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
    }
