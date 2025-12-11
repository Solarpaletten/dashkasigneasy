"""
DASHKA SIGN EASY - Document Endpoints
Handles document upload, listing, retrieval, and deletion
"""

import hashlib
import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field

from app.api.v1.auth import CurrentUser

router = APIRouter()


# ============ SCHEMAS ============

class DocumentStatus:
    """Document status constants."""
    DRAFT = "draft"
    PENDING = "pending"
    SIGNED = "signed"
    EXPIRED = "expired"


class DocumentBase(BaseModel):
    """Base document schema."""
    title: str = Field(..., min_length=1, max_length=255)


class DocumentCreate(DocumentBase):
    """Schema for document creation (via form)."""
    pass


class DocumentResponse(BaseModel):
    """Schema for document response."""
    id: str
    title: str
    original_filename: str
    status: str
    page_count: int
    file_size: int
    checksum_sha256: str
    download_url: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Schema for paginated document list."""
    items: list[DocumentResponse]
    total: int
    page: int
    limit: int
    has_more: bool


class DocumentUploadResponse(BaseModel):
    """Schema for document upload response."""
    document: DocumentResponse
    message: str


# ============ MOCK DATA STORAGE ============
# TODO: Replace with actual database

_mock_documents: dict[str, dict] = {}


# ============ HELPERS ============

def calculate_checksum(content: bytes) -> str:
    """Calculate SHA256 checksum of file content."""
    return hashlib.sha256(content).hexdigest()


def get_pdf_page_count(content: bytes) -> int:
    """
    Get number of pages in PDF.
    
    TODO: Implement with PyMuPDF
    """
    # Mock: return 1 for now
    return 1


def validate_pdf(content: bytes, filename: str) -> None:
    """
    Validate that uploaded file is a valid PDF.
    
    Raises:
        HTTPException: If file is not a valid PDF
    """
    # Check magic bytes for PDF
    if not content.startswith(b"%PDF"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format. Only PDF files are supported.",
        )
    
    # Check file extension
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file extension. Only .pdf files are supported.",
        )


# ============ ENDPOINTS ============

@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    current_user: CurrentUser,
    file: Annotated[UploadFile, File(description="PDF document to upload")],
    title: Annotated[str | None, Form(description="Document title")] = None,
):
    """
    Upload a PDF document.
    
    Accepts PDF files up to 30MB.
    Returns document metadata including ID for further operations.
    """
    # Validate file
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided",
        )
    
    # Read file content
    content = await file.read()
    
    # Check file size (30MB limit)
    max_size = 30 * 1024 * 1024  # 30MB
    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size is {max_size // (1024 * 1024)}MB.",
        )
    
    # Validate PDF
    validate_pdf(content, file.filename)
    
    # Generate document ID
    doc_id = str(uuid.uuid4())
    
    # Calculate checksum
    checksum = calculate_checksum(content)
    
    # Get page count
    page_count = get_pdf_page_count(content)
    
    # Use filename as title if not provided
    doc_title = title or file.filename.rsplit(".", 1)[0]
    
    # Create document record
    now = datetime.now(timezone.utc)
    document = {
        "id": doc_id,
        "user_id": current_user["id"],
        "title": doc_title,
        "original_filename": file.filename,
        "status": DocumentStatus.DRAFT,
        "page_count": page_count,
        "file_size": len(content),
        "checksum_sha256": checksum,
        "created_at": now,
        "updated_at": now,
        # TODO: Store actual file in S3
        "_content": content,  # Temporary in-memory storage
    }
    
    # Save to mock storage
    _mock_documents[doc_id] = document
    
    return DocumentUploadResponse(
        document=DocumentResponse(
            id=doc_id,
            title=doc_title,
            original_filename=file.filename,
            status=DocumentStatus.DRAFT,
            page_count=page_count,
            file_size=len(content),
            checksum_sha256=checksum,
            created_at=now,
            updated_at=now,
        ),
        message="Document uploaded successfully",
    )


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    current_user: CurrentUser,
    status: Annotated[str | None, Query(description="Filter by status")] = None,
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    limit: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
):
    """
    List user's documents.
    
    Supports pagination and filtering by status.
    """
    # Filter documents by user
    user_docs = [
        doc for doc in _mock_documents.values()
        if doc["user_id"] == current_user["id"]
    ]
    
    # Filter by status if provided
    if status:
        user_docs = [doc for doc in user_docs if doc["status"] == status]
    
    # Sort by created_at descending
    user_docs.sort(key=lambda x: x["created_at"], reverse=True)
    
    # Paginate
    total = len(user_docs)
    start = (page - 1) * limit
    end = start + limit
    page_docs = user_docs[start:end]
    
    return DocumentListResponse(
        items=[
            DocumentResponse(
                id=doc["id"],
                title=doc["title"],
                original_filename=doc["original_filename"],
                status=doc["status"],
                page_count=doc["page_count"],
                file_size=doc["file_size"],
                checksum_sha256=doc["checksum_sha256"],
                created_at=doc["created_at"],
                updated_at=doc["updated_at"],
            )
            for doc in page_docs
        ],
        total=total,
        page=page,
        limit=limit,
        has_more=end < total,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    current_user: CurrentUser,
    document_id: str,
):
    """
    Get document details by ID.
    """
    document = _mock_documents.get(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    # Check ownership
    if document["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    return DocumentResponse(
        id=document["id"],
        title=document["title"],
        original_filename=document["original_filename"],
        status=document["status"],
        page_count=document["page_count"],
        file_size=document["file_size"],
        checksum_sha256=document["checksum_sha256"],
        created_at=document["created_at"],
        updated_at=document["updated_at"],
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    current_user: CurrentUser,
    document_id: str,
):
    """
    Delete a document.
    
    Only draft documents can be deleted.
    """
    document = _mock_documents.get(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    # Check ownership
    if document["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # Only allow deleting drafts
    if document["status"] != DocumentStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only draft documents can be deleted",
        )
    
    # Delete document
    del _mock_documents[document_id]
    
    return None


@router.get("/{document_id}/download")
async def download_document(
    current_user: CurrentUser,
    document_id: str,
    version: Annotated[str, Query(description="Version to download")] = "original",
):
    """
    Download document (original or signed version).
    
    Returns presigned URL for download.
    """
    document = _mock_documents.get(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    
    # Check ownership
    if document["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )
    
    # TODO: Generate presigned S3 URL
    # For now, return mock URL
    return {
        "download_url": f"https://storage.dashkasign.eu/{document_id}/{version}.pdf",
        "expires_in": 3600,
        "filename": document["original_filename"],
    }
