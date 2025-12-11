"""
DASHKA SIGN EASY - API Router v1
Main router that includes all endpoint modules
"""

from fastapi import APIRouter

from app.api.v1 import auth, documents, signatures, billing

api_router = APIRouter()

# Include sub-routers
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"],
)

api_router.include_router(
    documents.router,
    prefix="/documents",
    tags=["Documents"],
)

api_router.include_router(
    signatures.router,
    prefix="/signatures",
    tags=["Signatures"],
)

api_router.include_router(
    billing.router,
    prefix="/billing",
    tags=["Billing"],
)


# API Info endpoint
@api_router.get("/", tags=["Info"])
async def api_info():
    """
    API information endpoint.
    Returns basic API metadata.
    """
    return {
        "api": "DASHKA SIGN EASY",
        "version": "1.0.0",
        "docs": "/api/v1/docs",
        "endpoints": {
            "auth": "/api/v1/auth",
            "documents": "/api/v1/documents",
            "signatures": "/api/v1/signatures",
            "billing": "/api/v1/billing",
        },
    }
