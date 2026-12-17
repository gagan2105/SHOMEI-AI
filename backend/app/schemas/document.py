"""SHOMEI AI - Document Schemas"""

from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class DocumentType(str, Enum):
    """Document type enumeration."""
    INVOICE = "invoice"
    PURCHASE_ORDER = "purchase_order"
    GOODS_RECEIPT = "goods_receipt"
    BANK_STATEMENT = "bank_statement"
    PAYMENT_RECEIPT = "payment_receipt"
    CREDIT_NOTE = "credit_note"
    DEBIT_NOTE = "debit_note"
    PURCHASE_REGISTER = "purchase_register"
    GST_RECORD = "gst_record"
    VENDOR_RECORD = "vendor_record"
    OTHER = "other"


class DocumentStatus(str, Enum):
    """Document processing status."""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    OCR_COMPLETE = "ocr_complete"
    EXTRACTION_COMPLETE = "extraction_complete"
    VALIDATED = "validated"
    FAILED = "failed"
    ARCHIVED = "archived"


class DocumentBase(BaseModel):
    """Base document schema."""
    filename: str = Field(..., min_length=1, max_length=255)
    original_filename: str = Field(..., min_length=1, max_length=255)
    content_type: str
    file_size: int = Field(..., gt=0)
    document_type: DocumentType = DocumentType.OTHER
    description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class DocumentCreate(DocumentBase):
    """Document creation request."""
    pass


class DocumentUpdate(BaseModel):
    """Document update request."""
    document_type: Optional[DocumentType] = None
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    status: Optional[DocumentStatus] = None


class DocumentResponse(DocumentBase):
    """Document response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    uploaded_by: UUID
    status: DocumentStatus
    sha256_hash: str
    storage_path: str
    storage_url: Optional[HttpUrl] = None
    page_count: Optional[int] = None
    ocr_language: Optional[str] = None
    processing_error: Optional[str] = None
    extracted_fields: Optional[Dict[str, Any]] = None
    confidence_score: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime] = None


class DocumentUploadResponse(BaseModel):
    """Document upload response."""
    document: DocumentResponse
    upload_url: Optional[str] = None
    upload_fields: Optional[Dict[str, str]] = None


class DocumentListParams(BaseModel):
    """Document list query parameters."""
    document_type: Optional[DocumentType] = None
    status: Optional[DocumentStatus] = None
    search: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    tags: Optional[List[str]] = None


class ExtractedField(BaseModel):
    """Extracted field from document."""
    field_name: str
    value: Any
    confidence: Decimal = Field(..., ge=0, le=1)
    source_text: Optional[str] = None
    page_number: Optional[int] = None
    bounding_box: Optional[Dict[str, float]] = None
    validation_status: str = "pending"
    validation_error: Optional[str] = None


class DocumentExtractionResponse(BaseModel):
    """Document extraction response."""
    document_id: UUID
    document_type: DocumentType
    fields: List[ExtractedField]
    raw_text: Optional[str] = None
    processing_time_ms: int
    model_version: str