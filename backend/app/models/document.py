"""SHOMEI AI - Document Models"""

import enum
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Text,
    Integer,
    Enum as SQLEnum,
    Numeric,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import UUIDType as PG_UUID, JSONType as JSONB


class DocumentType(str, enum.Enum):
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


class DocumentStatus(str, enum.Enum):
    """Document processing status."""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    OCR_COMPLETE = "ocr_complete"
    EXTRACTION_COMPLETE = "extraction_complete"
    VALIDATED = "validated"
    FAILED = "failed"
    ARCHIVED = "archived"


class Document(Base):
    """Document model."""
    __tablename__ = "documents"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    uploaded_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False, index=True)

    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)

    document_type: Mapped[DocumentType] = mapped_column(SQLEnum(DocumentType), default=DocumentType.OTHER, nullable=False, index=True)
    status: Mapped[DocumentStatus] = mapped_column(SQLEnum(DocumentStatus), default=DocumentStatus.UPLOADED, nullable=False, index=True)

    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[List[str]] = mapped_column(JSONB, default=list, nullable=False)

    sha256_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    storage_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    page_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    ocr_language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    processing_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    extracted_fields: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    confidence_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 3), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="documents", lazy="selectin")
    uploaded_by_user: Mapped["User"] = relationship(back_populates="uploaded_documents", lazy="selectin")
    versions: Mapped[List["DocumentVersion"]] = relationship(back_populates="document", lazy="selectin", cascade="all, delete-orphan")
    extracted_fields_list: Mapped[List["ExtractedField"]] = relationship(back_populates="document", lazy="selectin", cascade="all, delete-orphan")
    reconciliation_cases_source: Mapped[List["ReconciliationCase"]] = relationship(
        foreign_keys="ReconciliationCase.source_document_id",
        back_populates="source_document",
        lazy="selectin",
    )
    reconciliation_cases_target: Mapped[List["ReconciliationCase"]] = relationship(
        foreign_keys="ReconciliationCase.target_document_id",
        back_populates="target_document",
        lazy="selectin",
    )
    evidence_claims: Mapped[List["EvidenceClaim"]] = relationship(back_populates="source_document", lazy="selectin")

    __table_args__ = (
        Index("ix_documents_org_type_status", "organization_id", "document_type", "status"),
        Index("ix_documents_org_created", "organization_id", "created_at"),
        CheckConstraint("file_size > 0", name="ck_documents_file_size_positive"),
    )

    def __repr__(self) -> str:
        return f"<Document(id={self.id}, type={self.document_type}, status={self.status})>"


class DocumentVersion(Base):
    """Document version model for immutable original storage."""
    __tablename__ = "document_versions"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    document_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    change_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    document: Mapped["Document"] = relationship(back_populates="versions", lazy="selectin")
    creator: Mapped["User"] = relationship(lazy="selectin")

    __table_args__ = (
        UniqueConstraint("document_id", "version_number", name="uq_document_version"),
        Index("ix_document_versions_doc_created", "document_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<DocumentVersion(doc_id={self.document_id}, version={self.version_number})>"


class ExtractedField(Base):
    """Extracted field from document with provenance."""
    __tablename__ = "extracted_fields"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    document_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)

    field_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    value: Mapped[Any] = mapped_column(JSONB, nullable=False)
    raw_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    confidence: Mapped[Decimal] = mapped_column(Numeric(4, 3), nullable=False)

    source_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    page_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    bounding_box: Mapped[Optional[Dict[str, float]]] = mapped_column(JSONB, nullable=True)

    validation_status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    validation_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    validated_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    validated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    model_version: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    extraction_method: Mapped[str] = mapped_column(String(50), default="ocr_slm", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    document: Mapped["Document"] = relationship(back_populates="extracted_fields_list", lazy="selectin")
    validator: Mapped[Optional["User"]] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_extracted_fields_doc_field", "document_id", "field_name"),
        Index("ix_extracted_fields_validation", "validation_status"),
    )

    def __repr__(self) -> str:
        return f"<ExtractedField(doc_id={self.document_id}, field={self.field_name}, conf={self.confidence})>"