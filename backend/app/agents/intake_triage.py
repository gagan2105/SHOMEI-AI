"""SHOMEI AI - Intake and Triage Agent"""

from enum import Enum
from typing import Dict, Any, Optional
from uuid import UUID

from langgraph.graph import StateGraph, END
from pydantic import BaseModel


class DocumentType(str, Enum):
    """Document types for triage."""
    INVOICE = "invoice"
    PURCHASE_ORDER = "purchase_order"
    GOODS_RECEIPT = "goods_receipt"
    BANK_STATEMENT = "bank_statement"
    PAYMENT_RECEIPT = "payment_receipt"
    CREDIT_NOTE = "credit_note"
    DEBIT_NOTE = "debit_note"


class ProcessingPriority(str, Enum):
    """Processing priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TriageState(BaseModel):
    """State for the triage agent."""
    document_id: UUID
    document_type: DocumentType
    extracted_fields: Dict[str, Any]
    priority: ProcessingPriority = ProcessingPriority.MEDIUM
    duplicate_detected: bool = False
    routing_decision: Optional[str] = None
    confidence: float = 0.5


class IntakeTriageAgent:
    """Intake and Triage Agent - identifies document types, detects duplicates,
    classifies processing priority, and routes documents."""

    def __init__(self):
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for intake and triage."""
        workflow = StateGraph(TriageState)

        # Add nodes
        workflow.add_node("identify_type", self._identify_document_type)
        workflow.add_node("detect_duplicate", self._detect_duplicate)
        workflow.add_node("classify_priority", self._classify_priority)
        workflow.add_node("route_document", self._route_document)

        # Set entry point
        workflow.set_entry_point("identify_type")

        # Add edges
        workflow.add_edge("identify_type", "detect_duplicate")
        workflow.add_edge("detect_duplicate", "classify_priority")
        workflow.add_edge("classify_priority", "route_document")
        workflow.add_edge("route_document", END)

        return workflow

    async def _identify_document_type(self, state: TriageState) -> TriageState:
        """Identify the document type from extracted fields."""
        fields = state.extracted_fields

        # Heuristic-based type identification
        text = fields.get("raw_text", "").lower() if "raw_text" in fields else ""

        if not text:
            state.document_type = DocumentType.OTHER
            return state

        # Invoice keywords
        invoice_keywords = ["invoice", "tax invoice", "tax invoice", "fapiao"]
        po_keywords = ["purchase order", "po", "po number", "po no."]
        grn_keywords = ["goods received", "grn", "goods receipt"]
        bank_keywords = ["bank statement", "payment receipt", "advice"]

        score = {
            DocumentType.INVOICE: sum(1 for k in invoice_keywords if k in text),
            DocumentType.PURCHASE_ORDER: sum(1 for k in po_keywords if k in text),
            DocumentType.GOODS_RECEIPT: sum(1 for k in grn_keywords if k in text),
            DocumentType.BANK_STATEMENT: sum(1 for k in bank_keywords if k in text),
        }

        # Also check extracted fields
        if "invoice_number" in fields or "amount" in fields:
            score[DocumentType.INVOICE] += 2
        if "po_number" in fields:
            score[DocumentType.PURCHASE_ORDER] += 2
        if "grn_number" in fields:
            score[DocumentType.GOODS_RECEIPT] += 2

        # Determine highest score
        best_type = max(score, key=score.get)
        state.document_type = best_type if score[best_type] > 0 else DocumentType.OTHER
        state.confidence = score[best_type] / max(sum(score.values()), 1)

        return state

    async def _detect_duplicate(self, state: TriageState) -> TriageState:
        """Detect duplicate uploads."""
        # In production, this would query the database for similar documents
        # For now, use a simple heuristic based on hash
        document_hash = state.extracted_fields.get("sha256_hash", "")

        # Placeholder: mark as not duplicate for now
        state.duplicate_detected = False
        state.routing_decision = "process" if not state.duplicate_detected else "flag_as_duplicate"

        return state

    async def _classify_priority(self, state: TriageState) -> TriageState:
        """Classify processing priority based on document type and content."""
        doc_type = state.document_type
        fields = state.extracted_fields

        # Start with medium priority
        priority = ProcessingPriority.MEDIUM

        # High priority indicators
        amount = safe_decimal(fields.get("amount", 0))
        if amount and amount > 100000:  # Large amounts
            priority = ProcessingPriority.HIGH
        elif amount and amount > 1000:  # Medium amounts
            priority = ProcessingPriority.MEDIUM
        else:
            priority = ProcessingPriority.LOW

        # Critical indicators
        if "credit_note" in str(fields).lower() and "missing" in str(fields).lower():
            priority = ProcessingPriority.CRITICAL

        state.priority = priority

        return state

    async def _route_document(self, state: TriageState) -> TriageState:
        """Route document to appropriate workflow."""
        routing = {
            DocumentType.INVOICE: "reconciliation_workflow",
            DocumentType.PURCHASE_ORDER: "reconciliation_workflow",
            DocumentType.GOODS_RECEIPT: "grn_workflow",
            DocumentType.BANK_STATEMENT: "bank_reconciliation_workflow",
            DocumentType.CREDIT_NOTE: "credit_note_workflow",
            DocumentType.DEBIT_NOTE: "debit_note_workflow",
            DocumentType.OTHER: "general_processing",
        }

        state.routing_decision = routing.get(state.document_type, "general_processing")

        # Add investigation flag for high-priority or duplicate cases
        if state.priority in [ProcessingPriority.HIGH, ProcessingPriority.CRITICAL]:
            state.routing_decision += "_investigation"

        return state

    async def triage(self, document_id: UUID, extracted_fields: Dict[str, Any]) -> TriageState:
        """Run the full triage workflow on a document."""
        initial_state = TriageState(
            document_id=document_id,
            document_type=DocumentType.OTHER,
            extracted_fields=extracted_fields,
        )

        # Run the workflow
        result = await self.workflow.ainvoke(initial_state)
        return result


# Helper function
def safe_decimal(value: Any) -> Any:
    """Safely convert to Decimal."""
    from decimal import Decimal, InvalidOperation
    try:
        return Decimal(str(value)) if value is not None else None
    except (InvalidOperation, TypeError, ValueError):
        return None