"""SHOMEI AI - Blockchain Models"""

import enum
from datetime import datetime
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
    BigInteger,
    Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.types import UUIDType as PG_UUID, JSONType as JSONB


class BlockchainNetwork(str, enum.Enum):
    """Supported blockchain networks."""
    ETHEREUM = "ethereum"
    POLYGON = "polygon"
    ARBITRUM = "arbitrum"
    OPTIMISM = "optimism"
    BASE = "base"
    LOCAL = "local"
    SEPOLIA = "sepolia"
    MUMBAI = "mumbai"


class BlockchainRecordType(str, enum.Enum):
    """Blockchain record type."""
    DOCUMENT_HASH = "document_hash"
    APPROVAL_PROOF = "approval_proof"
    INVESTIGATION_SNAPSHOT = "investigation_snapshot"
    REPAIR_APPLICATION = "repair_application"


class BlockchainRecord(Base):
    """Blockchain record model - tracks documents and approvals on-chain."""
    __tablename__ = "blockchain_records"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)

    record_type: Mapped[BlockchainRecordType] = mapped_column(SQLEnum(BlockchainRecordType), nullable=False, index=True)
    reference_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)  # document_id, investigation_id, etc.

    document_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)  # SHA-256 hex
    record_metadata: Mapped[Dict[str, Any]] = mapped_column("metadata", JSONB, default=dict, nullable=False)

    network: Mapped[BlockchainNetwork] = mapped_column(SQLEnum(BlockchainNetwork), nullable=False)

    transaction_hash: Mapped[Optional[str]] = mapped_column(String(66), nullable=True, index=True)  # 0x + 64 hex
    block_number: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    block_hash: Mapped[Optional[str]] = mapped_column(String(66), nullable=True)

    gas_used: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    gas_price: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)

    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)  # pending, confirmed, failed
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    confirmations: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    required_confirmations: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="blockchain_records", lazy="selectin")

    __table_args__ = (
        Index("ix_blockchain_records_org_network", "organization_id", "network"),
        Index("ix_blockchain_records_ref", "reference_id", "record_type"),
    )

    def __repr__(self) -> str:
        return f"<BlockchainRecord(id={self.id}, type={self.record_type}, network={self.network})>"


class BlockchainContract(Base):
    """Blockchain contract configuration model."""
    __tablename__ = "blockchain_contracts"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    network: Mapped[BlockchainNetwork] = mapped_column(SQLEnum(BlockchainNetwork), unique=True, nullable=False)

    contract_address: Mapped[str] = mapped_column(String(42), nullable=False)  # 0x + 40 hex
    contract_abi: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    deployed_at_block: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    deployed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    gas_limit: Mapped[int] = mapped_column(BigInteger, default=5000000, nullable=False)
    gas_price: Mapped[int] = mapped_column(BigInteger, default=20000000000, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("ix_blockchain_contracts_network", "network"),
    )

    def __repr__(self) -> str:
        return f"<BlockchainContract(network={self.network}, address={self.contract_address})>"


class BlockchainTransaction(Base):
    """Blockchain transaction log model."""
    __tablename__ = "blockchain_transactions"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)

    transaction_hash: Mapped[str] = mapped_column(String(66), unique=True, nullable=False, index=True)
    network: Mapped[BlockchainNetwork] = mapped_column(SQLEnum(BlockchainNetwork), nullable=False)

    from_address: Mapped[str] = mapped_column(String(42), nullable=False)
    to_address: Mapped[Optional[str]] = mapped_column(String(42), nullable=True)

    block_number: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    block_hash: Mapped[Optional[str]] = mapped_column(String(66), nullable=True)
    transaction_index: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    gas_used: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    gas_price: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    transaction_fee: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)

    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)  # pending, confirmed, failed, reverted
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    method_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    method_args: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=True)
    method_result: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=True)

    logs: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_blockchain_tx_org_network", "organization_id", "network"),
        Index("ix_blockchain_tx_block", "network", "block_number"),
    )

    def __repr__(self) -> str:
        return f"<BlockchainTransaction(hash={self.transaction_hash[:10]}..., network={self.network})>"