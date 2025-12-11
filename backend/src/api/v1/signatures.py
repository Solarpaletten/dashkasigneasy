"""
DASHKA SIGN EASY - Signature Endpoints
Handles signature creation, placement, and document signing
"""

import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.api.v1.auth import CurrentUser

router = APIRouter()


# ============ SCHEMAS ============

class SignatureType:
    """Signature type constants."""
    DRAW = "draw"
    TEXT = "text"
    UPLOAD = "upload"


class SignaturePosition(BaseModel):
    """Schema for signature position on document."""
    page: int = Field(..., ge=1, description="Page number (1-indexed)")
    x: float = Field(..., ge=0, le=1, description="X position (0-1 relative to page width)")
    y: float = Field(..., ge=0, le=1, description="Y position (0-1 relative to page height)")
    width: float = Field(..., gt=0, le=1, description="Width (relative)")
    height: float = Field(..., gt=0, le=1, description="Height (relative)")


class SignatureData(BaseModel):
    """Schema for signature data."""
    type: str = Field(..., description="Signature type: draw, text, or upload")
    data: str = Field(..., description="Base64 encoded image or text content")


class SavedSignature(BaseModel):
    """Schema for saved signature."""
    id: str
    type: str
    image_url: str
    is_default: bool
    created_at: datetime


class SignatureCreate(BaseModel):
    """Schema for creating saved signature."""
    type: str = Field(..., description="Signature type")
    data: str = Field(..., description="Base64 encoded image or text")
    is_default: bool = False


class PrepareSignatureRequest(BaseModel):
    """Schema for preparing signature placement."""
    positions: list[SignaturePosition] = Field(..., min_length=1)


class SignDocumentRequest(BaseModel):
    """Schema for signing document."""
    signature: SignatureData
    positions: list[SignaturePosition] = Field(..., min_length=1)


class SignDocumentResponse(BaseModel):
    """Schema for sign document response."""
    document_id: str
    status: str
    signed_at: datetime
    download_url: str
    audit_trail: dict


# ============ MOCK STORAGE ============
# TODO: Replace with database

_mock_signatures: dict[str, dict] = {}


# ============ ENDPOINTS ============

@router.get("", response_model=list[SavedSignature])
async def list_signatures(current_user: CurrentUser):
    """
    List user's saved signatures.
    
    Returns all signatures saved by the user for reuse.
    """
    user_sigs = [
        SavedSignature(
            id=sig["id"],
            type=sig["type"],
            image_url=sig["image_url"],
            is_default=sig["is_default"],
            created_at=sig["created_at"],
        )
        for sig in _mock_signatures.values()
        if sig["user_id"] == current_user["id"]
    ]
    
    # Sort by default first, then by created_at
    user_sigs.sort(key=lambda x: (not x.is_default, x.created_at), reverse=True)
    
    return user_sigs


@router.post("", response_model=SavedSignature, status_code=status.HTTP_201_CREATED)
async def create_signature(
    current_user: CurrentUser,
    signature_data: SignatureCreate,
):
    """
    Save a new signature for reuse.
    
    Accepts drawn, text, or uploaded signature.
    """
    # Validate type
    if signature_data.type not in [SignatureType.DRAW, SignatureType.TEXT, SignatureType.UPLOAD]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid signature type. Must be one of: {SignatureType.DRAW}, {SignatureType.TEXT}, {SignatureType.UPLOAD}",
        )
    
    # Generate ID
    sig_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    
    # If setting as default, unset other defaults
    if signature_data.is_default:
        for sig in _mock_signatures.values():
            if sig["user_id"] == current_user["id"]:
                sig["is_default"] = False
    
    # TODO: Process and store signature image
    # For now, store base64 data directly (would be S3 URL in production)
    image_url = f"https://storage.dashkasign.eu/signatures/{sig_id}.png"
    
    # Create signature record
    signature = {
        "id": sig_id,
        "user_id": current_user["id"],
        "type": signature_data.type,
        "image_url": image_url,
        "is_default": signature_data.is_default,
        "created_at": now,
        "_data": signature_data.data,  # Temporary storage
    }
    
    _mock_signatures[sig_id] = signature
    
    return SavedSignature(
        id=sig_id,
        type=signature_data.type,
        image_url=image_url,
        is_default=signature_data.is_default,
        created_at=now,
    )


@router.delete("/{signature_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_signature(
    current_user: CurrentUser,
    signature_id: str,
):
    """
    Delete a saved signature.
    """
    signature = _mock_signatures.get(signature_id)
    
    if not signature:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Signature not found",
        )
    
    if signature["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    del _mock_signatures[signature_id]
    return None


@router.patch("/{signature_id}/default", response_model=SavedSignature)
async def set_default_signature(
    current_user: CurrentUser,
    signature_id: str,
):
    """
    Set signature as default.
    """
    signature = _mock_signatures.get(signature_id)
    
    if not signature:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Signature not found",
        )
    
    if signature["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # Unset other defaults
    for sig in _mock_signatures.values():
        if sig["user_id"] == current_user["id"]:
            sig["is_default"] = False
    
    # Set this as default
    signature["is_default"] = True
    
    return SavedSignature(
        id=signature["id"],
        type=signature["type"],
        image_url=signature["image_url"],
        is_default=signature["is_default"],
        created_at=signature["created_at"],
    )


# ============ DOCUMENT SIGNING ENDPOINTS ============
# These are under /documents/{id} but logically belong to signatures

@router.post("/documents/{document_id}/prepare")
async def prepare_signature(
    current_user: CurrentUser,
    document_id: str,
    request: PrepareSignatureRequest,
):
    """
    Prepare signature placement on document.
    
    Validates positions and prepares document for signing.
    Does NOT apply the signature yet.
    """
    # TODO: Validate document exists and belongs to user
    # TODO: Validate positions are within page bounds
    
    return {
        "document_id": document_id,
        "positions": [pos.model_dump() for pos in request.positions],
        "status": "prepared",
        "message": "Document prepared for signing. Call /sign to apply signature.",
    }


@router.post("/documents/{document_id}/sign", response_model=SignDocumentResponse)
async def sign_document(
    current_user: CurrentUser,
    document_id: str,
    request: SignDocumentRequest,
):
    """
    Apply signature to document.
    
    This endpoint:
    1. Embeds visual signature (clean PNG only, NO date/metadata)
    2. Applies PAdES-B cryptographic signature
    3. Returns signed document
    
    IMPORTANT: No date, timestamp, or metadata is visible on the document.
    All cryptographic data is embedded inside PDF structure only.
    """
    # TODO: Implement actual signing with CryptoEngine
    # 1. Fetch document from storage
    # 2. Process signature image (SignatureImageGenerator)
    # 3. Embed visual signature (PyMuPDF)
    # 4. Apply PAdES signature (pyHanko)
    # 5. Store signed document
    # 6. Update document status
    # 7. Create audit log
    
    now = datetime.now(timezone.utc)
    
    # Mock response
    return SignDocumentResponse(
        document_id=document_id,
        status="signed",
        signed_at=now,
        download_url=f"https://storage.dashkasign.eu/{document_id}/signed.pdf",
        audit_trail={
            "signed_at": now.isoformat(),
            "signer_id": current_user["id"],
            "signer_email": current_user["email"],
            "signature_type": request.signature.type,
            "positions": [pos.model_dump() for pos in request.positions],
            "crypto_type": "PAdES-B",
            "ip_address": "127.0.0.1",  # TODO: Get from request
        },
    )
