<!--
SHOMEI AI Audit Registry Smart Contract
Implements document evidence hashing and approval proof verification on EVM-compatible networks.
Uses SHA-256 for document integrity verification.
Does NOT store full documents - only minimal hashes and references.
-->

#pragma solidity ^0.8.20

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Counters.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";

/**
 * @title SHOMEIAuditRegistry
 * @notice Core contract for registering and verifying document evidence hashes
 * and authorized approval proofs on EVM-compatible networks.
 */
contract SHOMEIAuditRegistry is Ownable, ReentrancyGuard {
    using Counters for uint256;

    // eventi
    event DocumentHashRegistered(
        bytes32 indexed documentHash,
        address indexed organization,
        bytes32 indexed referenceId,
        string documentType,
        uint256 timestamp,
        uint8 confirmationCount
    );

    event ApprovalProofRecorded(
        bytes32 indexed documentHash,
        address indexed approver,
        bytes32 indexed proofId,
        uint256 timestamp,
        bool verified
    );

    event ContradictionPreserved(
        bytes32 indexed documentHash,
        string originalClaim,
        string resolution,
        bool preserved
    );

    event DocumentVerification(
        bytes32 indexed documentHash,
        address indexed verifier,
        bool isValid,
        uint256 blockNumber
    );

    // Configuration
    uint256 public constant MINIMUM_CONFIRMATIONS = 1;
    uint256 public constant MAX_METADATA_SIZE = 200; // bytes

    // ============================================================================
    // Document Hash Registration
    // ============================================================================

    // Counter for tracking document records
    Counters public _documentCounter;
    Counters public _approvalCounter;

    // Mapping: documentHash -> record metadata
    struct DocumentRecord {
        bytes32 documentHash;
        address organization;
        bytes32 referenceId;  // IPFS hash, document ID, or minimal reference
        string documentType;
        uint256 timestamp;
        uint8 confirmationCount;
        bool isVerified;
        bool isContradictionPreserved;
    }

    // Mapping: documentHash -> list of approval proofs
    mapping(bytes32 => DocumentRecord) public documentRecords;

    // Mapping: (documentHash, proofId) -> proof status
    mapping(bytes32 => mapping(bytes32 => bool)) public proofExists;

    // Emission tracking
    mapping(bytes32 => uint256) public confirmationCounts;

    // ============================================================================
    // registerDocumentHash
    // @notice Register a SHA-256 document hash for integrity verification
    // @param documentHash The SHA-256 hash of the document (64 hex characters)
    // @param referenceId Minimal reference identifier (IPFS hash, document ID, etc.)
    // @param documentType Type of financial document (invoice, po, grn, etc.)
    // @notice Emits DocumentHashRegistered event
    // @dev ONLY minimal references stored - full documents in private storage
    // ============================================================================
    function registerDocumentHash(
        bytes32 documentHash,
        bytes32 referenceId,
        string memory documentType
    ) external nonReentrant onlyOwner {
        require(
            keccak256(abi.encodePacker(documentHash)) == documentHash,
            "Invalid document hash format"
        );

        require(
            bytes(documentType).length > 0 && bytes(documentType).length <= 32,
            "Document type too long"
        );

        // Store or update document record
        DocumentRecord memory existing = documentRecords[documentHash];

        if (existing.documentHash == bytes32(0)) {
            // New registration
            _documentCounter.increment();
            confirmationCounts[documentHash] = 1;

            documentRecords[documentHash] = DocumentRecord({
                documentHash: documentHash,
                organization: msg.sender,
                referenceId: referenceId,
                documentType: documentType,
                timestamp: block.timestamp,
                confirmationCount: 1,
                isVerified: false,
                isContradictionPreserved: false
            });

            emit DocumentHashRegistered(
                documentHash,
                msg.sender,
                referenceId,
                documentType,
                block.timestamp,
                1
            );
        } else {
            // Existing hash - increment confirmations only if different organization
            if (existing.organization != msg.sender) {
                confirmationCounts[documentHash] = confirmationCounts[documentHash] + 1;
                documentRecords[documentHash].confirmationCount =
                    confirmationCounts[documentHash];
                documentRecords[documentHash].organization = msg.sender;
            }

            emit DocumentHashRegistered(
                documentHash,
                msg.sender,
                referenceId,
                documentType,
                block.timestamp,
                confirmationCounts[documentHash]
            );
        }
    }

    // ============================================================================
    // verifyDocumentHash
    // @notice Verify a document hash exists and has sufficient confirmations
    // @param documentHash The SHA-256 hash to verify
    // @return Is the hash valid and verified?
    // ============================================================================
    function verifyDocumentHash(bytes32 documentHash) external view returns (bool) {
        DocumentRecord memory record = documentRecords[documentHash];

        if (record.documentHash == bytes32(0)) {
            return false; // Hash not registered
        }

        // Check minimum confirmations
        if (record.confirmationCount < MINIMUM_CONFIRMATIONS) {
            return false;
        }

        // Check if marked as verified
        return record.isVerified;
    }

    // ============================================================================
    // recordApproval
    // @notice Record an approval proof for a documented transaction
    // @param documentHash The SHA-256 hash of the associated document
    // @param approver The address of the approving party
    // @param proofType Type of approval proof (supports, contradicts, etc.)
    // @notice Emits ApprovalProofRecorded event
    // ============================================================================
    function recordApproval(
        bytes32 documentHash,
        address approver,
        string memory proofType
    ) external nonReentrant onlyOwner {
        require(
            documentRecords[documentHash].documentHash != bytes32(0),
            "Document hash not registered"
        );

        require(
            bytes(proofType).length > 0 && bytes(proofType).length <= 32,
            "Proof type too long"
        );

        _approvalCounter.increment();

        bytes32 proofId = bytes32(keccak256(abi.encodePacked(
            documentHash, approver, _approvalCounter.current()
        )));

        proofExists[documentHash][proofId] = true;

        documentRecords[documentHash].isVerified = true;

        emit ApprovalProofRecorded(
            documentHash,
            approver,
            proofId,
            block.timestamp,
            true
        );
    }

    // ============================================================================
    // recordContradictionPreservation
    // @notice Record that original contradictory claims have been preserved
    // @param documentHash The associated document hash
    // @param originalClaim The original contradictory claim text
    // @param resolution The proposed resolution
    // @notice Emits ContradictionPreserved event
    // @dev This is the on-chain implementation of the Contradiction Firewall -
    //     original claims can never be deleted, only acknowledged or resolved
    // ============================================================================
    function recordContradictionPreservation(
        bytes32 documentHash,
        string memory originalClaim,
        string memory resolution
    ) external nonReentrant onlyOwner {
        require(
            documentRecords[documentHash].documentHash != bytes32(0),
            "Document hash not registered"
        );

        require(
            bytes(originalClaim).length > 0,
            "Original claim cannot be empty"
        );

        require(
            bytes(resolution).length > 0,
            "Resolution cannot be empty"
        );

        // Preserve the original claim - cannot be overwritten
        documentRecords[documentHash].isContradictionPreserved = true;

        emit ContradictionPreserved(
            documentHash,
            originalClaim,
            resolution,
            true
        );
    }

    // ============================================================================
    // getDocumentRecord
    // @notice Retrieve document record metadata
    // @param documentHash The SHA-256 hash to look up
    // @return DocumentRecord struct or zero address if not found
    // ============================================================================
    function getDocumentRecord(bytes32 documentHash)
        external
        view
        returns (
            address organization,
            string documentType,
            uint256 timestamp,
            uint8 confirmationCount,
            bool isVerified,
            bool isContradictionPreserved
        )
    {
        DocumentRecord memory record = documentRecords[documentHash];

        if (record.documentHash == bytes32(0)) {
            (address(0), "", uint256(0), uint8(0), bool(false), bool(false)) = (
                organization, documentType, timestamp, confirmationCount, isVerified, isContradictionPreserved
            );
            return;
        }

        organization = record.organization;
        documentType = record.documentType;
        timestamp = record.timestamp;
        confirmationCount = record.confirmationCount;
        isVerified = record.isVerified;
        isContradictionPreserved = record.isContradictionPreserved;
    }

    // ============================================================================
    // getApprovalRecord
    // @notice Retrieve approval proof record
    // @param documentHash The document hash
    // @param proofId The proof identifier
    // @return Whether the proof exists and its verification status
    // ============================================================================
    function getApprovalRecord(bytes32 documentHash, bytes32 proofId)
        external
        view
        returns (bool exists, bool verified)
    {
        exists = proofExists[documentHash][proofId];
        if (exists) {
            DocumentRecord memory record = documentRecords[documentHash];
            verified = record.isVerified;
        } else {
            verified = false;
        }
    }

    // ============================================================================
    // getConfirmationCount
    // @notice Get the number of confirmations for a document hash
    // @param documentHash The SHA-256 hash
    // @return Confirmation count
    // ============================================================================
    function getConfirmationCount(bytes32 documentHash)
        external
        view
        returns (uint8 count)
    {
        DocumentRecord memory record = documentRecords[documentHash];

        if (record.documentHash == bytes32(0)) {
            return 0;
        }

        return record.confirmationCount;
    }

    // ============================================================================
    // owner-only transfer
    // ============================================================================
    constructor() Ownable(msg.sender) {}

    // Renounce ownership only via explicit function
    function renounceOwnership() external onlyOwner {
        _renounceOwnership();
    }
}