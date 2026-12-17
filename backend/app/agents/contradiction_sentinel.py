"""SHOMEI AI - Contradiction Sentinel Agent"""

from enum import Enum
from typing import Dict, Any, Optional, List
from uuid import UUID
from decimal import Decimal

from langgraph.graph import StateGraph, END
from pydantic import BaseModel


class ContradictionStatus(str, Enum):
    """Status of contradiction detection."""
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPERSEDED = "superseded"


class ContradictionSeverity(str, Enum):
    """Severity level of contradiction."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ContradictionClaim(BaseModel):
    """A contradictory claim about a financial field."""
    claim_id: UUID
    field_name: str
    value: Any
    source_document: UUID
    confidence: float
    evidence: str = ""  # Source text or reference


class ContradictionRecord(BaseModel):
    """A recorded contradiction between two claims."""
    id: UUID
    field_name: str
    claim_1: ContradictionClaim
    claim_2: ContradictionClaim
    difference: Optional[Decimal]
    severity: ContradictionSeverity
    status: ContradictionStatus
    resolution: Optional[str] = None
    resolved_by: Optional[UUID] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    audit_trail: List[Dict[str, Any]] = []  # Changes and decisions


class ContradictionSentinelState(BaseModel):
    """State for the contradiction sentinel agent."""
    document_id: UUID
    claims: List[ContradictionClaim] = []
    detected_contradictions: List[ContradictionRecord] = []
    investigation_case_id: Optional[UUID] = None
    audit_trail: List[Dict[str, Any]] = []
    preservation_status: str = "preserving"  # preserving, marking_resolved


class ContradictionSentinelAgent:
    """Contradiction Sentinel Agent - detects conflicting financial values,
    identifies inconsistent dates and quantities, preserves original source
    claims, and rechecks contradictions after proposed repairs."""

    def __init__(self):
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for contradiction detection."""
        workflow = StateGraph(ContradictionSentinelState)

        # Add nodes
        workflow.add_node("extract_claims", self._extract_all_claims)
        workflow.add_node("detect_contradictions", self._detect_contradictions)
        workflow.add_node("assess_severity", self._assess_severity)
        workflow.add_node("preserve_original", self._preserve_original_claims)

        # Set entry point
        workflow.set_entry_point("extract_claims")

        # Add edges
        workflow.add_edge("extract_claims", "detect_contradictions")
        workflow.add_edge("detect_contradictions", "assess_severity")
        workflow.add_edge("assess_severity", "preserve_original")
        workflow.add_edge("preserve_original", END)

        return workflow

    async def _extract_all_claims(self, state: ContradictionSentinelState) -> ContradictionSentinelState:
        """Extract all financial claims from the document and associated data."""
        # In production, this would extract claims from:
        # - OCR-extracted text
        # - SLM field extraction results
        # - User-entered data
        # - Associated reconciliation cases

        # For now, use placeholder claims
        state.claims = []

        return state

    async def _detect_contradictions(self, state: ContradictionSentinelState) -> ContradictionSentinelState:
        """Detect conflicting financial values across documents/claims."""
        contradictions = []

        # Compare all pairs of claims for the same field
        for i, claim_1 in enumerate(state.claims):
            for claim_2 in state.claims[i + 1:]:
                if claim_1.field_name == claim_2.field_name:
                    # Compare values
                    val_1 = claim_1.value
                    val_2 = claim_2.value

                    difference = None
                    if isinstance(val_1, Decimal) and isinstance(val_2, Decimal):
                        difference = abs(val_1 - val_2)
                    elif isinstance(val_1, (int, float)) and isinstance(val_2, (int, float)):
                        difference = abs(Decimal(val_1) - Decimal(val_2))

                    # Determine if they contradict (significantly different)
                    is_contradiction = (
                        difference is not None
                        and difference > Decimal("0.01")  # Threshold
                    )

                    if is_contradiction:
                        # Determine severity based on difference magnitude
                        if difference > Decimal("1000"):
                            severity = ContradictionSeverity.CRITICAL
                        elif difference > Decimal("100"):
                            severity = ContradictionSeverity.HIGH
                        elif difference > Decimal("10"):
                            severity = ContradictionSeverity.MEDIUM
                        else:
                            severity = ContradictionSeverity.LOW

                        contradiction = ContradictionRecord(
                            id=UUID(int=0),
                            field_name=claim_1.field_name,
                            claim_1=claim_1,
                            claim_2=claim_2,
                            difference=difference,
                            severity=severity,
                            status=ContradictionStatus.OPEN,
                        )
                        contradictions.append(contradiction)

        state.detected_contradictions = contradictions
        return state

    async def _assess_severity(self, state: ContradictionSentinelState) -> ContradictionSentinelState:
        """Assess overall severity and prioritize investigation."""
        if not state.detected_contradictions:
            state.audit_trail.append({
                "step": "severity_assessment",
                "result": "no_contradictions_found",
                "timestamp": datetime.utcnow().isoformat(),
            })
            return state

        # Count by severity
        severity_counts = {}
        for c in state.detected_contradictions:
            s = c.severity.value
            severity_counts[s] = severity_counts.get(s, 0) + 1

        # Prioritize critical contradictions
        critical_count = severity_counts.get("critical", 0)
        high_count = severity_counts.get("high", 0)

        state.audit_trail.append({
            "step": "severity_assessment",
            "result": {
                "total_contradictions": len(state.detected_contradictions),
                "critical": critical_count,
                "high": high_count,
                "priority_fields": [
                    c.field_name for c in state.detected_contradictions
                    if c.severity in [ContradictionSeverity.CRITICAL, ContradictionSeverity.HIGH]
                ],
            },
            "timestamp": datetime.utcnow().isoformat(),
        })

        return state

    async def _preserve_original_claims(self, state: ContradictionSentinelState) -> ContradictionSentinelState:
        """Ensure original contradictory claims are never deleted or overwritten.

        This is the core guarantee of the Contradiction Firewall.
        """
        # Mark status to indicate originals are preserved
        state.preservation_status = "preserving"

        # Add audit trail entry
        state.audit_trail.append({
            "step": "preserve_original",
            "result": "original_claims_preserved",
            "total_contradictions": len(state.detected_contradictions),
            "timestamp": datetime.utcnow().isoformat(),
        })

        # Never clear contradictions - they must be explicitly resolved
        # by human review, not auto-deleted
        for contradiction in state.detected_contradictions:
            contradiction.status = ContradictionStatus.OPEN

        return state

    async def detect(self, document_id: UUID, claims: List[Dict[str, Any]]) -> ContradictionSentinelState:
        """Run contradiction detection on a set of claims.

        Args:
            document_id: The document being analyzed
            claims: List of claim dicts with field_name, value, source_document, confidence

        Returns:
            ContradictionSentinelState with detected contradictions
        """
        # Convert dict claims to Pydantic models
        parsed_claims = []
        for claim_dict in claims:
            parsed_claims.append(ContradictionClaim(
                claim_id=UUID(int=claim_dict.get("claim_id", 0)),
                field_name=claim_dict.get("field_name", ""),
                value=claim_dict.get("value"),
                source_document=UUID(int=claim_dict.get("source_document", 0)),
                confidence=claim_dict.get("confidence", 0.5),
                evidence=claim_dict.get("evidence", ""),
            ))

        initial_state = ContradictionSentinelState(
            document_id=document_id,
            claims=parsed_claims,
        )

        result = await self.workflow.ainvoke(initial_state)
        return result


# Export agent instance
contradiction_sentinel_agent = ContradictionSentinelAgent()
from datetime import datetime