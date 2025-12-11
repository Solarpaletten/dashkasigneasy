"""
DASHKA SIGN EASY - Main Application Entry Point
FastAPI application with modular routing
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.api.v1.router import api_router
from app.db.session import engine

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer() if settings.is_production else structlog.dev.ConsoleRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan handler.
    Startup and shutdown events.
    """
    # Startup
    logger.info(
        "Starting DASHKA SIGN EASY",
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )
    
    # You could initialize connections here
    # await init_db()
    # await init_redis()
    
    yield
    
    # Shutdown
    logger.info("Shutting down DASHKA SIGN EASY")
    await engine.dispose()


def create_application() -> FastAPI:
    """
    Application factory.
    Creates and configures FastAPI application.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Modern e-signing platform with PAdES support. Clean signatures, no metadata on documents.",
        openapi_url=f"{settings.API_PREFIX}/openapi.json" if not settings.is_production else None,
        docs_url=f"{settings.API_PREFIX}/docs" if not settings.is_production else None,
        redoc_url=f"{settings.API_PREFIX}/redoc" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API router
    app.include_router(api_router, prefix=settings.API_PREFIX)

    # Root health check (outside API prefix for load balancers)
    @app.get("/health", tags=["Health"])
    async def health_check():
        """
        Health check endpoint.
        Returns application status for monitoring.
        """
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
        }

    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        """Handle unexpected exceptions."""
        logger.error(
            "Unhandled exception",
            path=request.url.path,
            method=request.method,
            error=str(exc),
            exc_info=exc,
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "error_id": None,  # Could add request ID here
            },
        )

    return app


# Create application instance
app = create_application()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info",
    )
