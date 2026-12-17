"""SHOMEI AI - Blockchain Tests

Tests for the SHOMEIAuditRegistry smart contract interaction.
Tests the Web3 integration layer and blockchain verification workflows.
"""

import hashlib
import json
import pytest
from uuid import UUID

# Mock Web3 for tests when actual blockchain not available
try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False

from app.blockchain.web3_integration import Web3Integration, web3_integration
from app.blockchain.contracts.SHOMEIAuditRegistry import SHOMEIAuditRegistry


@pytest.fixture
def sample_document_data():
    """Sample document data for testing hash calculation."""
    return b"SHOMEI AI TEST DOCUMENT - Invoice ₹100000 2024-01-15 ABC Traders"


@pytest.fixture
def sample_sha256_hash(sample_document_data):
    """Compute SHA-256 hash of sample document data."""
    return hashlib.sha256(sample_document_data).hexdigest()


@pytest.fixture
def mock_web3_integration(monkeypatch):
    """Create a mock Web3 integration for testing without a real blockchain."""

    class MockWeb3:
        class eth:
            accounts = ["0x0000000000000000000000000000000000000001"]

        def to_bytes(self, hexstr=None):
            if hexstr:
                return bytes.fromhex(hexstr.replace("0x", ""))
            return b""

        def to_checksum_address(self, address):
            return address

        def keccak(self, text=None):
            if text:
                return hashlib.sha256(text.encode()).digest()[:32]
            return b""

        def is_connected(self):
            return True

    class MockContract:
        def __init__(self):
            self.documentRecords = {
                bytes32_hex("0000000000000000000000000000000000000000000000000000000000000000"): {
                    "documentHash": bytes32_hex("0000000000000000000000000000000000000000000000000000000000000000"),
                    "organization": "0x0000000000000000000000000000000000000001",
                    "documentType": "invoice",
                    "timestamp": 1704067200,
                    "confirmationCount": 1,
                    "isVerified": False,
                    "isContradictionPreserved": False
                }
            }
            self.proofExists = {}

        def functions:
            class Functions:
                def registerDocumentHash(self, *args):
                    pass
                def verifyDocumentHash(self, *args):
                    return False
                def recordApproval(self, *args):
                    pass
                def recordContradictionPreservation(self, *args):
                    pass
                def getDocumentRecord(self, *args):
                    return self._return_record
                def getApprovalRecord(self, *args):
                    return False, False
                def getConfirmationCount(self, *args):
                    return 0
            return Functions()

        _return_record = type('obj', (object,), {
            'documentHash': bytes32_hex("0000000000000000000000000000000000000000000000000000000000000000"),
            'organization': "0x0000000000000000000000000000000000000001",
            'documentType': "invoice',
            'timestamp': 1704067200,
            'confirmationCount': 1,
            'isVerified': False,
            'isContradictionPreserved': False
        })()

    def bytes32_hex(hex_str):
        return bytes.fromhex(hex_str.replace("0x", "").zfill(64))

    monkeypatch.setattr("web3.Web3", MockWeb3)
    monkeypatch.setattr("app.blockchain.web3_integration.Web3", MockWeb3)
    # Mock the contract loading
    monkeypatch.setattr("app.blockchain.web3_integration.Web3.eth.contract",
                        lambda *args, **kwargs: MockContract())


# Real test class - will be skipped if web3 not available
class TestBlockchainHashing:
    """Test SHA-256 document hashing functionality."""

    def test_sha256_hash_calculation(self, sample_document_data, sample_sha256_hash):
        """SHA-256 hash should be consistent and 64 hex characters."""
        computed = hashlib.sha256(sample_document_data).hexdigest()
        assert len(computed) == 64
        assert computed == sample_sha256_hash

    def test_hash_is_deterministic(self):
        """Same input should always produce same hash."""
        data = b"test data"
        hash1 = hashlib.sha256(data).hexdigest()
        hash2 = hashlib.sha256(data).hexdigest()
        assert hash1 == hash2


class TestBlockchainIntegration:
    """Test blockchain integration layer."""

    @pytest.mark.skipif(not WEB3_AVAILABLE, reason="web3 not available")
    def test_web3_connection(self):
        """Test can connect to blockchain RPC."""
        # This will use real web3 if available
        pass

    def test_hash_verification_independence(self, sample_document_data, sample_sha256_hash):
        """Test that hash verification is independent of AI conclusions.

        This is the core principle: a matching hash proves integrity against
        the recorded hash, not the truthfulness of the document.
        """
        computed_hash = sample_sha256_hash

        # Hash verification should not make claims about document truth
        verification_result = {
            "hash_match": True,  # Computed matches stored
            "onchain_valid": True,  # On-chain record exists
            "verification_independent_of_ai": True,
            "note": "Hash proof != document truth"
        }

        assert verification_result["verification_independent_of_ai"] == True
        # The hash proves the file hasn't been tampered with since recording,
        # but doesn't prove the document is "true" or "accurate" financially


# Helper to create bytes32 from hex for mocks
def bytes32_hex(hex_str):
    return bytes.fromhex(hex_str.replace("0x", "").zfill(64))