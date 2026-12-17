"""SHOMEI AI - Document Routes"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

from app.schemas.document import (
    DocumentCreate,
    DocumentResponse,
    DocumentUploadResponse,
    DocumentExtractionResponse,
    ExtractedField,
    DocumentListParams,
)
from app.schemas.base import PaginationParams, SuccessResponse, ErrorResponse
from app.core.config import settings
from app.core.database import get_db, init_db
from app.core.security import create_token_pair, get_token_expiry, verify_token
from app.core.permissions import get_permission_context, Role, Permission
from app.services.document import process_document_upload, get_document_extraction
from app.repositories.document import DocumentRepository
from typing import List, Optional, Dict, Any
from uuid import UUID

router = APIRouter()


@router.post(
    "/documents/upload",
    response_model=DocumentUploadResponse,
    tags=["Documents"],
    summary="Upload a document",
)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    document_type: Optional[str] = Form(None),
    organization_id: UUID = ...,
    current_user: dict = ...,
):
    """Upload a financial document for processing."""
    try:
        result = await process_document_upload(
            file=file,
            description=description,
            document_type=document_type,
            organization_id=organization_id,
            uploaded_by=current_user["user_id"],
            background_tasks=background_tasks,
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/documents",
    response_model=SuccessResponse[List[DocumentResponse]],
    tags=["Documents"],
    summary="List documents",
)
async def list_documents(
    pagination: PaginationParams = ...,
    document_type: Optional[DocumentType] = ...,
    status: Optional[DocumentStatus] = ...,
    search: Optional[str] = ...,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: AsyncSession = ...,
):
    """List documents with filtering and pagination."""
    try:
        repo = DocumentRepository(db)
        documents, total = await repo.list_with_pagination(
            organization_id=organization_id,
            document_type=document_type,
            status=status,
            search=search,
            skip=(pagination.page - 1) * pagination.page_size,
            limit=pagination.page_size,
            sort_by=pagination.sort_by,
            sort_order=pagination.sort_order,
        )
        return SuccessResponse(
            data=documents,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=(total + pagination.page_size - 1) // pagination.page_size,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/documents/{document_id}",
    response_model=SuccessResponse[DocumentResponse],
    tags=["Documents"],
    summary="Get document details",
)
async def get_document(
    document_id: UUID,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: AsyncSession = ...,
):
    """Get a specific document by ID."""
    try:
        repo = DocumentRepository(db)
        document = await repo.get_by_id(document_id)
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        if document.organization_id != organization_id:
            raise HTTPException(status_code=403, detail="Access denied")
        return SuccessResponse(data=document)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/documents/{document_id}/extraction",
    response_model=SuccessResponse[DocumentExtractionResponse],
    tags=["Documents"],
    summary="Get document extraction results",
)
async def get_document_extraction(
    document_id: UUID,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: AsyncSession = ...,
):
    """Get extraction results for a document."""
    try:
        repo = DocumentRepository(db)
        extraction = await repo.get_extraction(document_id)
        if not extraction:
            raise HTTPException(status_code=404, detail="Extraction not found")
        return SuccessResponse(data=extraction)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/documents/{document_id}/extract",
    response_model=SuccessResponse[DocumentExtractionResponse],
    tags=["Documents"],
    summary="Trigger document extraction",
)
async def trigger_extraction(
    document_id: UUID,
    background_tasks: BackgroundTasks,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: AsyncSession = ...,
):
    """Trigger OCR and SLM extraction for a document."""
    try:
        from app.services.document import extract_document_fields
        result = await extract_document_fields(
            document_id=document_id,
            organization_id=organization_id,
            db=db,
            background_tasks=background_tasks,
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/documents/{document_id}/validate",
    response_model=SuccessResponse[Dict[str, Any]],
    tags=["Documents"],
    summary="Validate extracted fields",
)
async def validate_extraction(
    document_id: UUID,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: AsyncSession = ...,
):
    """Validate extracted fields using deterministic rules."""
    try:
        from app.services.document import validate_extracted_fields
        result = await validate_extracted_fields(document_id, organization_id, db)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/documents",
    response_model=SuccessResponse[List[ExtractedField]],
    tags=["Documents"],
    summary="List extracted fields",
)
async def list_extracted_fields(
    document_id: UUID,
    validation_status: Optional[str] = ...,
    organization_id: UUID = ...,
    current_user: dict = ...,
    db: AsyncSession = ...,
):
    """List extracted fields for a document."""
    try:
        repo = DocumentRepository(db)
        fields = await repo.list_fields(document_id, validation_status)
        return SuccessResponse(data=fields)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))