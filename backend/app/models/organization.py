"""SHOMEI AI - Organization Models"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID, uuid4

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    UniqueConstraint,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import UUIDType as PG_UUID, JSONType as JSONB


class Organization(Base):
    """Organization model."""
    __tablename__ = "organizations"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    display_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tax_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="INR", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="Asia/Kolkata", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    settings: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    owner_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    owner: Mapped["User"] = relationship(back_populates="owned_organizations", lazy="selectin")
    members: Mapped[List["OrganizationMember"]] = relationship(back_populates="organization", lazy="selectin")
    documents: Mapped[List["Document"]] = relationship(back_populates="organization", lazy="selectin")
    reconciliation_rules: Mapped[List["ReconciliationRule"]] = relationship(back_populates="organization", lazy="selectin")
    reconciliation_cases: Mapped[List["ReconciliationCase"]] = relationship(back_populates="organization", lazy="selectin")
    investigation_cases: Mapped[List["InvestigationCase"]] = relationship(back_populates="organization", lazy="selectin")
    evidence_claims: Mapped[List["EvidenceClaim"]] = relationship(back_populates="organization", lazy="selectin")
    repair_simulations: Mapped[List["RepairSimulation"]] = relationship(back_populates="organization", lazy="selectin")
    blockchain_records: Mapped[List["BlockchainRecord"]] = relationship(back_populates="organization", lazy="selectin")
    model_versions: Mapped[List["ModelVersion"]] = relationship(back_populates="organization", lazy="selectin")
    audit_events: Mapped[List["AuditEvent"]] = relationship(back_populates="organization", lazy="selectin")

    __table_args__ = (
        Index("ix_organizations_owner_active", "owner_id", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<Organization(id={self.id}, name={self.name}, slug={self.slug})>"


class OrganizationMember(Base):
    """Organization membership model."""
    __tablename__ = "organization_members"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(50), default="viewer", nullable=False)
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    invited_by: Mapped[Optional[UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="members", lazy="selectin")
    user: Mapped["User"] = relationship(foreign_keys=[user_id], back_populates="memberships", lazy="selectin")
    inviter: Mapped[Optional["User"]] = relationship(foreign_keys=[invited_by], lazy="selectin")

    __table_args__ = (
        UniqueConstraint("organization_id", "user_id", name="uq_org_member"),
        Index("ix_org_members_org_role", "organization_id", "role"),
    )

    def __repr__(self) -> str:
        return f"<OrganizationMember(org_id={self.organization_id}, user_id={self.user_id}, role={self.role})>"