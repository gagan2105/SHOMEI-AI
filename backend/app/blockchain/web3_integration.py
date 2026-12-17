"""SHOMEI AI - Web3 Integration Module"""

import json
import hashlib
from typing import Optional, Dict, Any, List
from uuid import UUID

try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False

from app.core.config import settings


class Web3Integration:
    """Web3.py integration for SHOMEI AI blockchain interactions.

    Communicates with the SHOMEIAuditRegistry smart contract
    for document hash registration and verification.
    """

    def __init__(self):
        if not WEB3_AVAILABLE:
            self.web3 = None
            self.contract = None
            self.chain_id = None
            return

        # Initialize Web3 connection
        self.web3 = Web3(Web3.HTTPProvider(settings.BLOCKCHAIN_RPC_URL))

        if not self.web3.is_connected():
            raise ConnectionError(
                f"Cannot connect to blockchain RPC URL: {settings.BLOCKCHAIN_RPC_URL}"
            )

        self.chain_id = settings.BLOCKCHAIN_CHAIN_ID or 1

        # Load contract ABI
        contract_abi = self._load_contract_abi()

        # Get contract address from settings
        contract_address = settings.BLOCKCHAIN_CONTRACT_ADDRESS
        if not contract_address:
            raise ValueError(
                "BLOCKCHAIN_CONTRACT_ADDRESS not set in environment variables"
            )

        self.contract = self.web3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=contract_abi
        )

        # Set default account (deployer)
        self.default_account = self.web3.eth.account.key_to_account(
            settings.BLOCKCHAIN_PRIVATE_KEY
        ) if settings.BLOCKCHAIN_PRIVATE_KEY else self.web3.eth.accounts[0] if self.web3.eth.accounts else None

    def _load_contract_abi(self) -> List[Dict[str, Any]]:
        """Load the contract ABI from the Solidity source.

        In production, this would be loaded from the compiled contract artifacts.
        For now, we include the ABI inline.
        """
        return [
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "bytes32", "name": "documentHash", "type": "bytes32"},
                    {"indexed": True, "internalType": "address", "name": "organization", "type": "address"},
                    {"indexed": False, "internalType": "bytes32", "name": "referenceId", "type": "bytes32"},
                    {"indexed": False, "internalType": "string", "name": "documentType", "type": "string"},
                    {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"},
                    {"indexed": False, "internalType": "uint8", "name": "confirmationCount", "type": "uint8"}
                ],
                "name": "DocumentHashRegistered",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "bytes32", "name": "documentHash", "type": "bytes32"},
                    {"indexed": True, "internalType": "address", "name": "approver", "type": "address"},
                    {"indexed": True, "internalType": "bytes32", "name": "proofId", "type": "bytes32"},
                    {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"},
                    {"indexed": False, "internalType": "bool", "name": "verified", "type": "bool"}
                ],
                "name": "ApprovalProofRecorded",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "bytes32", "name": "documentHash", "type": "bytes32"},
                    {"indexed": False, "internalType": "string", "name": "originalClaim", "type": "string"},
                    {"indexed": False, "internalType": "string", "name": "resolution", "type": "string"},
                    {"indexed": False, "internalType": "bool", "name": "preserved", "type": "bool"}
                ],
                "name": "ContradictionPreserved",
                "type": "event"
            },
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "documentHash", "type": "bytes32"},
                    {"internalType": "bytes32", "name": "referenceId", "type": "bytes32"},
                    {"internalType": "string", "name": "documentType", "type": "string"}
                ],
                "name": "registerDocumentHash",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "documentHash", "type": "bytes32"}
                ],
                "name": "verifyDocumentHash",
                "outputs": [{"internalType": "bool", "name": "isValid", "type": "bool"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "documentHash", "type": "bytes32"},
                    {"internalType": "address", "name": "approver", "type": "address"},
                    {"internalType": "string", "name": "proofType", "type": "string"}
                ],
                "name": "recordApproval",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "documentHash", "type": "bytes32"},
                    {"internalType": "string", "name": "originalClaim", "type": "string"},
                    {"internalType": "string", "name": "resolution", "type": "string"}
                ],
                "name": "recordContradictionPreservation",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "documentHash", "type": "bytes32"}
                ],
                "name": "getDocumentRecord",
                "outputs": [
                    {"internalType": "address", "name": "organization", "type": "address"},
                    {"internalType": "string", "name": "documentType", "type": "string"},
                    {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                    {"internalType": "uint8", "name": "confirmationCount", "type": "uint8"},
                    {"internalType": "bool", "name": "isVerified", "type": "bool"},
                    {"internalType": "bool", "name": "isContradictionPreserved", "type": "bool"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "documentHash", "type": "bytes32"},
                    {"internalType": "bytes32", "name": "proofId", "type": "bytes32"}
                ],
                "name": "getApprovalRecord",
                "outputs": [
                    {"internalType": "bool", "name": "exists", "type": "bool"},
                    {"internalType": "bool", "name": "verified", "type": "bool"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "documentHash", "type": "bytes32"}
                ],
                "name": "getConfirmationCount",
                "outputs": [{"internalType": "uint8", "name": "count", "type": "uint8"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]

    def _calculate_sha256_hash(self, data: bytes) -> str:
        """Calculate SHA-256 hash of document data.

        This is the on-chain document hashing mechanism.
        A matching hash proves integrity against the recorded hash,
        not the truthfulness of the document.
        """
        return Web3.to_hex(hashlib.sha256(data).digest())

    def register_document_hash(
        self,
        document_data: bytes,
        reference_id: str,
        document_type: str,
        organization_id: UUID,
    ) -> Dict[str, Any]:
        """Register a document SHA-256 hash on-chain.

        Args:
            document_data: Raw document bytes for hash calculation
            reference_id: Minimal reference (IPFS hash, document DB ID, etc.)
            document_type: Type of financial document (invoice, po, grn, etc.)
            organization_id: UUID of the organizing entity

        Returns:
            Dict with transaction receipt and on-chain record status
        """
        if not self.contract:
            raise RuntimeError("Web3 not initialized - contract not deployed")

        # Calculate SHA-256 hash
        document_hash = self._calculate_sha256_hash(document_data)

        # Convert reference_id to bytes32
        try:
            reference_bytes = Web3.to_bytes(reference_id)
            if len(reference_bytes) > 32:
                reference_bytes = reference_bytes[:32]
            reference_bytes32 = Web3.to_bytes(text=reference_id[:66]) if reference_id else b""
            # Proper bytes32 conversion
            reference_bytes32 = self.web3.to_bytes(hexstr="0x" + reference_id[-64:]) if reference_id else self.web3.to_bytes(
                hexstr="0x0000000000000000000000000000000000000000000000000000000000000000"
            )
            # Pad or truncate to exactly 32 bytes
            if len(reference_bytes32) < 32:
                reference_bytes32 = reference_bytes32 + b"\x00" * (32 - len(reference_bytes32))
            else:
                reference_bytes32 = reference_bytes32[:32]
        except Exception:
            reference_bytes32 = self.web3.keccak(text=str(reference_id))[:32]

        # Convert document type to bytes32 (first 32 chars padded)
        doc_type_bytes32 = self.web3.keccak(text=document_type[:32])[:32]

        # Build transaction
        try:
            txn = self.contract.functions.registerDocumentHash(
                Web3.to_bytes(hexstr=f"0x{document_hash.replace('0x', '')}"),
                reference_bytes32,
                doc_type_bytes32,
            )

            # Build transaction parameters
            transaction_params = {
                "from": self.default_account,
                "chainId": self.chain_id,
                "gas": settings.BLOCKCHAIN_GAS_LIMIT,
                "gasPrice": settings.BLOCKCHAIN_GAS_PRICE,
            }

            # Add gas estimate if available
            try:
                gas_estimate = txn.estimate_gas(transaction_params)
                transaction_params["gas"] = gas_estimate
            except Exception:
                transaction_params["gas"] = settings.BLOCKCHAIN_GAS_LIMIT

            # Send transaction
            tx_hash = self.web3.eth.send_transaction(transaction_params | {"data": txn.data})

            # Wait for receipt
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            # Get on-chain record
            record = self.contract.functions.getDocumentRecord(
                Web3.to_bytes(hexstr=f"0x{document_hash.replace('0x', '')}")
            ).call()

            return {
                "transaction_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "status": "success" if receipt.status == 1 else "failed",
                "gas_used": receipt.gasUsed,
                "document_hash": document_hash,
                "confirmation_count": record.confirmationCount,
                "is_verified": record.isVerified,
                "is_contradiction_preserved": record.isContradictionPreserved,
                "timestamp": int(record.timestamp),
                "organization": record.organization,
            }

        except Exception as e:
            # Return error information
            import traceback
            traceback.print_exc()

            return {
                "error": str(e),
                "document_hash": self._calculate_sha256_hash(document_data) if isinstance(document_data, bytes) else "unknown",
                "status": "error",
            }

    def verify_document_hash(
        self, document_hash: str, document_data: bytes
    ) -> Dict[str, Any]:
        """Verify a document hash against on-chain record and computed hash.

        Args:
            document_hash: The hash to verify (as stored on-chain or computed)
            document_data: Raw document bytes to compute hash from

        Returns:
            Dict with verification result
        """
        if not self.contract:
            raise RuntimeError("Web3 not initialized - contract not deployed")

        # Calculate current hash
        computed_hash = self._calculate_sha256_hash(document_data)

        # Normalize both hashes for comparison
        hash_lower = document_hash.lower().replace("0x", "")
        computed_hash_lower = computed_hash.lower().replace("0x", )

        # Check if hashes match
        hash_match = hash_lower == computed_hash_lower

        # Check on-chain record
        try:
            # Convert to bytes32
            hash_bytes32 = self.web3.to_bytes(hexstr=document_hash)
            is_valid = self.contract.functions.verifyDocumentHash(hash_bytes32).call()
        except Exception:
            is_valid = False

        # Get confirmation count
        try:
            hash_bytes32 = self.web3.to_bytes(hexstr=document_hash)
            confirmation_count = self.contract.functions.getConfirmationCount(
                hash_bytes32
            ).call()
        except Exception:
            confirmation_count = 0

        return {
            "hash_match": hash_match,  # Computed hash matches stored hash
            "onchain_valid": is_valid,  # On-chain verification status
            "computed_hash": computed_hash,
            "stored_hash": document_hash,
            "confirmation_count": confirmation_count,
            "sufficient_confirmations": confirmation_count >= 1,
            "verification_independent_of_ai": hash_match or is_valid,  # Hash proof, not truth
            "verification_note": (
                "A matching hash proves integrity against the recorded hash, "
                "not the truthfulness of the document. Hash verification is "
                "independent of any AI-generated conclusions."
            ),
        }

    def record_approval_proof(
        self,
        document_hash: str,
        approver_address: str,
        proof_type: str,
    ) -> Dict[str, Any]:
        """Record an approval proof on-chain.

        Args:
            document_hash: The SHA-256 hash of the associated document
            approver_address: The address of the approving party
            proof_type: Type of approval (supports, contradicts, etc.)

        Returns:
            Dict with transaction receipt and proof status
        """
        if not self.contract:
            raise RuntimeError("Web3 not initialized - contract not deployed")

        # Convert document hash to bytes32
        try:
            hash_bytes32 = self.web3.to_bytes(hexstr=document_hash)
        except Exception:
            hash_bytes32 = self.web3.keccak(text=document_hash)[:32]

        # Convert proof type to bytes32
        proof_type_bytes32 = self.web3.keccak(text=proof_type[:32])[:32]

        # Build transaction
        try:
            txn = self.contract.functions.recordApproval(
                hash_bytes32,
                Web3.to_checksum_address(approver_address),
                proof_type_bytes32,
            )

            transaction_params = {
                "from": self.default_account,
                "chainId": self.chain_id,
                "gas": settings.BLOCKCHAIN_GAS_LIMIT,
                "gasPrice": settings.BLOCKCHAIN_GAS_PRICE,
            }

            # Estimate gas
            try:
                gas_estimate = txn.estimate_gas(transaction_params)
                transaction_params["gas"] = gas_estimate
            except Exception:
                transaction_params["gas"] = settings.BLOCKCHAIN_GAS_LIMIT

            # Send transaction
            tx_hash = self.web3.eth.send_transaction(transaction_params | {"data": txn.data})

            # Wait for receipt
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            # Get approval record
            proof_id = self.web3.keccak(
                text=f"{document_hash}{approver_address}{proof_type}"
            ).hex()[:64]

            exists, verified = self.contract.functions.getApprovalRecord(
                hash_bytes32,
                Web3.to_bytes(hexstr=proof_id),
            ).call()

            return {
                "transaction_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "status": "success" if receipt.status == 1 else "failed",
                "gas_used": receipt.gasUsed,
                "proof_id": proof_id,
                "exists_on_chain": exists,
                "verified": verified,
                "approver_address": approver_address,
            }

        except Exception as e:
            import traceback
            traceback.print_exc()

            return {"error": str(e), "status": "error"}

    def record_contradiction_preservation(
        self, document_hash: str, original_claim: str, resolution: str
    ) -> Dict[str, Any]:
        """Record that original contradictory claims have been preserved.

        This is the on-chain implementation of the Contradiction Firewall.
        Original claims can never be deleted, only acknowledged or resolved.

        Args:
            document_hash: The associated document hash
            original_claim: The original contradictory claim text
            resolution: The proposed resolution

        Returns:
            Dict with transaction receipt and preservation status
        """
        if not self.contract:
            raise RuntimeError("Web3 not initialized - contract not deployed")

        # Convert document hash to bytes32
        try:
            hash_bytes32 = self.web3.to_bytes(hexstr=document_hash)
        except Exception:
            hash_bytes32 = self.web3.keccak(text=document_hash)[:32]

        # Convert claims to bytes32 (first 32 chars)
        original_claim_bytes32 = self.web3.keccak(text=original_claim[:32])[:32]
        resolution_bytes32 = self.web3.keccak(text=resolution[:32])[:32]

        # Build transaction
        try:
            txn = self.contract.functions.recordContradictionPreservation(
                hash_bytes32,
                original_claim_bytes32,
                resolution_bytes32,
            )

            transaction_params = {
                "from": self.default_account,
                "chainId": self.chain_id,
                "gas": settings.BLOCKCHAIN_GAS_LIMIT,
                "gasPrice": settings.BLOCKCHAIN_GAS_PRICE,
            }

            # Estimate gas
            try:
                gas_estimate = txn.estimate_gas(transaction_params)
                transaction_params["gas"] = gas_estimate
            except Exception:
                transaction_params["gas"] = settings.BLOCKCHAIN_GAS_LIMIT

            # Send transaction
            tx_hash = self.web3.eth.send_transaction(transaction_params | {"data": txn.data})

            # Wait for receipt
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

            # Get on-chain record
            record = self.contract.functions.getDocumentRecord(hash_bytes32).call()

            return {
                "transaction_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "status": "success" if receipt.status == 1 else "failed",
                "gas_used": receipt.gasUsed,
                "original_claim": original_claim,
                "resolution": resolution,
                "contradiction_preserved": record.isContradictionPreserved,
                "timestamp": int(record.timestamp),
                "organization": record.organization,
            }

        except Exception as e:
            import traceback
            traceback.print_exc()

            return {"error": str(e), "status": "error"}

    def get_document_verification_status(
        self, document_hash: str
    ) -> Dict[str, Any]:
        """Get comprehensive document verification status.

        Args:
            document_hash: The SHA-256 hash to check

        Returns:
            Dict with all verification metadata
        """
        if not self.contract:
            raise RuntimeError("Web3 not initialized - contract not deployed")

        # Convert to bytes32
        try:
            hash_bytes32 = self.web3.to_bytes(hexstr=document_hash)
        except Exception:
            hash_bytes32 = self.web3.keccak(text=document_hash)[:32]

        # Get all on-chain data
        try:
            (
                organization,
                document_type,
                timestamp,
                confirmation_count,
                is_verified,
                is_contradiction_preserved,
            ) = self.contract.functions.getDocumentRecord(hash_bytes32).call()
        except Exception as e:
            return {"error": f"Document not found on chain: {str(e)}"}

        # Get confirmation count separately
        try:
            confirmation_count = self.contract.functions.getConfirmationCount(
                hash_bytes32
            ).call()
        except Exception:
            confirmation_count = 0

        # Get approval record count
        try:
            # Count proofs by checking common proof IDs
            approval_count = 0
            # In production, would iterate or have a mapping
        except Exception:
            approval_count = 0

        return {
            "document_hash": document_hash,
            "organization": organization,
            "document_type": document_type,
            "timestamp": int(timestamp) if timestamp else None,
            "confirmation_count": confirmation_count,
            "is_verified": is_verified,
            "is_contradiction_preserved": is_contradiction_preserved,
            "sufficient_confirmations": confirmation_count >= 1,
            "has_approval_proofs": approval_count > 0,
            "verification_independent_of_ai": True,
            "verification_note": (
                "Hash verification is independent of AI-generated conclusions. "
                "A matching hash proves integrity against the recorded hash, "
                "not the truthfulness of the document."
            ),
        }


# Export singleton instance
web3_integration = Web3Integration()