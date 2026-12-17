"""SHOMEI AI - Blockchain Schemas"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class BlockchainNetwork(str, Enum):
    """Supported blockchain networks."""
    ETHEREUM = "ethereum"
    POLYGON = "polygon"
    ARBITRUM = "arbitrum"
    OPTIMISM = "optimism"
    BASE = "base"
    LOCAL = "local"
    SEPOLIA = "sepolia"
    MUMBAI = "mumbai"


class BlockchainRecordType(str, Enum):
    """Blockchain record type."""
    DOCUMENT_HASH = "document_hash"
    APPROVAL_PROOF = "approval_proof"
    INVESTIGATION_SNAPSHOT = "investigation_snapshot"
    REPAIR_APPLICATION = "repair_application"


class BlockchainRecordBase(BaseModel):
    """Base blockchain record schema."""
    record_type: BlockchainRecordType
    reference_id: UUID  # document_id, investigation_id, repair_id, etc.
    document_hash: str = Field(..., pattern="^[a-fA-F0-9]{64}$")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class BlockchainRecordCreate(BlockchainRecordBase):
    """Blockchain record creation request."""
    network: BlockchainNetwork = BlockchainNetwork.LOCAL


class BlockchainRecordResponse(BlockchainRecordBase):
    """Blockchain record response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    network: BlockchainNetwork
    transaction_hash: Optional[str] = None
    block_number: Optional[int] = None
    block_hash: Optional[str] = None
    gas_used: Optional[int] = None
    gas_price: Optional[int] = None
    status: str = "pending"  # pending, confirmed, failed
    error_message: Optional[str] = None
    created_at: datetime
    confirmed_at: Optional[datetime] = None


class DocumentVerificationRequest(BaseModel):
    """Document verification request."""
    document_id: UUID
    network: BlockchainNetwork = BlockchainNetwork.LOCAL


class DocumentVerificationResponse(BaseModel):
    """Document verification response."""
    document_id: UUID
    document_hash: str
    is_verified: bool
    blockchain_record: Optional[BlockchainRecordResponse] = None
    verification_time: datetime
    network: BlockchainNetwork


class ApprovalProofRequest(BaseModel):
    """Approval proof registration request."""
    investigation_case_id: UUID
    repair_simulation_id: Optional[UUID] = None
    approver_id: UUID
    approval_action: str = Field(..., pattern="^(approve|reject)$")
    notes: Optional[str] = None
    network: BlockchainNetwork = BlockchainNetwork.LOCAL


class ApprovalProofResponse(BaseModel):
    """Approval proof response."""
    proof_id: UUID
    transaction_hash: str
    block_number: int
    approver_address: str
    timestamp: datetime
    is_verified: bool


class BlockchainStatusResponse(BaseModel):
    """Blockchain connection status."""
    network: BlockchainNetwork
    is_connected: bool
    latest_block: Optional[int] = None
    chain_id: Optional[int] = None
    contract_address: Optional[str] = None
    gas_price: Optional[int] = None