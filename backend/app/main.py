"""
FastAPI application factory.

This module creates and configures the FastAPI app instance.
All routers are registered here. No business logic lives in this file.

Start the server:
    uvicorn app.main:app --reload

Swagger UI:  http://localhost:8000/docs
ReDoc:       http://localhost:8000/redoc
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health
from app.core.config import get_settings


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.

    Separating app creation into a factory function makes it easy to
    create isolated app instances in tests without side effects.

    Returns:
        A fully configured FastAPI instance.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "DevMate AI is an AI-powered DevOps assistant. "
            "Ask DevOps questions and get answers powered by Gemini AI."
        ),
        docs_url="/docs",       # Swagger UI
        redoc_url="/redoc",     # ReDoc
        openapi_url="/openapi.json",
    )

    # --- CORS Middleware ---
    # Allows the React frontend (running on a different port) to call this API.
    # cors_origins is configured in core/config.py via the CORS_ORIGINS env var.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Routers ---
    # Register each router with its URL prefix.
    # Sprint 2 will add: app.include_router(chat.router, prefix="/api")
    app.include_router(health.router)

    return app


# Create the app instance used by uvicorn.
app = create_app()
