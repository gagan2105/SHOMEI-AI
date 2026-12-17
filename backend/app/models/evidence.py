"""SHOMEI AI - Evidence Models"""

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
    Enum as SQLEnum,
    Numeric,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import UUIDType as PG_UUID, JSONType as JSONB


class EvidenceType(str, enum.Enum):
    """Evidence type enumeration."""
    DOCUMENT = "document"
    TRANSACTION = "transaction"
    COMMUNICATION = "communication"
    EXTERNAL_RECORD = "external_record"
    AGENT_FINDING = "agent_finding"
    HUMAN_NOTE = "human_note"


class EvidenceStatus(str, enum.Enum):
    """Evidence status."""
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    CONFLICTING = "conflicting"
    ARCHIVED = "archived"


class EvidenceClaim(Base):
    """Evidence claim model - extracted financial claims with provenance."""
    __tablename__ = "evidence_claims"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)

    claim_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    field_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    claimed_value: Mapped[Any] = mapped_column(JSONB, nullable=False)
    source_document_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    source_reference: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    confidence: Mapped[Decimal] = mapped_column(Numeric(4, 3), nullable=False)
    extraction_method: Mapped[str] = mapped_column(String(50), default="ocr_slm", nullable=False)

    status: Mapped[EvidenceStatus] = mapped_column(SQLEnum(EvidenceStatus), default=EvidenceStatus.ACTIVE, nullable=False)
    validated_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    validated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="evidence_claims", lazy="selectin")
    source_document: Mapped["Document"] = relationship(back_populates="evidence_claims", lazy="selectin")
    validator: Mapped[Optional["User"]] = relationship(lazy="selectin")
    source_links: Mapped[List["EvidenceLink"]] = relationship(
        foreign_keys="EvidenceLink.source_claim_id",
        back_populates="source_claim",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    target_links: Mapped[List["EvidenceLink"]] = relationship(
        foreign_keys="EvidenceLink.target_claim_id",
        back_populates="target_claim",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    contradiction_as_1: Mapped[List["Contradiction"]] = relationship(
        foreign_keys="Contradiction.claim_1_id",
        back_populates="claim_1",
        lazy="selectin",
    )
    contradiction_as_2: Mapped[List["Contradiction"]] = relationship(
        foreign_keys="Contradiction.claim_2_id",
        back_populates="claim_2",
        lazy="selectin",
    )

    __table_args__ = (
        Index("ix_evidence_claims_org_type_field", "organization_id", "claim_type", "field_name"),
        Index("ix_evidence_claims_doc_field", "source_document_id", "field_name"),
        Index("ix_evidence_claims_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<EvidenceClaim(id={self.id}, field={self.field_name}, value={self.claimed_value})>"


class EvidenceLink(Base):
    """Evidence link model - relationships between evidence claims."""
    __tablename__ = "evidence_links"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)

    source_claim_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("evidence_claims.id", ondelete="CASCADE"), nullable=False, index=True)
    target_claim_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("evidence_claims.id", ondelete="CASCADE"), nullable=False, index=True)

    relationship_type: Mapped[str] = mapped_column(String(50), nullable=False)  # supports, contradicts, derives_from, etc.
    strength: Mapped[Decimal] = mapped_column(Numeric(4, 3), default=Decimal("0.5"), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # Relationships
    source_claim: Mapped["EvidenceClaim"] = relationship(
        foreign_keys=[source_claim_id], back_populates="source_links", lazy="selectin"
    )
    target_claim: Mapped["EvidenceClaim"] = relationship(
        foreign_keys=[target_claim_id], back_populates="target_links", lazy="selectin"
    )
    creator: Mapped["User"] = relationship(lazy="selectin")

    __table_args__ = (
        UniqueConstraint("source_claim_id", "target_claim_id", "relationship_type", name="uq_evidence_link"),
        Index("ix_evidence_links_source", "source_claim_id"),
        Index("ix_evidence_links_target", "target_claim_id"),
    )

    def __repr__(self) -> str:
        return f"<EvidenceLink(src={self.source_claim_id}, tgt={self.target_claim_id}, type={self.relationship_type})>"


class Contradiction(Base):
    """Contradiction model - conflicting evidence claims."""
    __tablename__ = "contradictions"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    investigation_case_id: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("investigation_cases.id", ondelete="SET NULL"), nullable=True, index=True)

    claim_1_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("evidence_claims.id", ondelete="CASCADE"), nullable=False, index=True)
    claim_2_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("evidence_claims.id", ondelete="CASCADE"), nullable=False, index=True)

    field_name: Mapped[str] = mapped_column(String(100), nullable=False)
    value_1: Mapped[Any] = mapped_column(JSONB, nullable=False)
    value_2: Mapped[Any] = mapped_column(JSONB, nullable=False)
    difference: Mapped[Optional[Decimal]] = mapped_column(Numeric(15, 2), nullable=True)

    severity: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False)  # open, acknowledged, resolved, superseded
    resolution: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resolved_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    investigation_case: Mapped[Optional["InvestigationCase"]] = relationship(lazy="selectin")
    claim_1: Mapped["EvidenceClaim"] = relationship(
        foreign_keys=[claim_1_id], back_populates="contradiction_as_1", lazy="selectin"
    )
    claim_2: Mapped["EvidenceClaim"] = relationship(
        foreign_keys=[claim_2_id], back_populates="contradiction_as_2", lazy="selectin"
    )
    resolver: Mapped[Optional["User"]] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_contradictions_case_status", "investigation_case_id", "status"),
        Index("ix_contradictions_claims", "claim_1_id", "claim_2_id"),
    )

    def __repr__(self) -> str:
        return f"<Contradiction(id={self.id}, field={self.field_name}, severity={self.severity})>"