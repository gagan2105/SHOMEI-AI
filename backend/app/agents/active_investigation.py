"""SHOMEI AI - Active Investigation Agent"""

from enum import Enum
from typing import Dict, Any, Optional, List
from uuid import UUID
from decimal import Decimal
from datetime import datetime

from langgraph.graph import StateGraph, END
from pydantic import BaseModel


class InvestigationStatus(str, Enum):
    """Investigation status."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    AWAITING_EVIDENCE = "awaiting_evidence"
    AWAITING_APPROVAL = "awaiting_approval"
    RESOLVED = "resolved"
    CLOSED = "closed"


class HypothesisCategory(str, Enum):
    """Categories of hypotheses."""
    MISSING_DOCUMENT = "missing_document"
    VENDOR_ERROR = "vendor_error"
    DATA_ENTRY_ERROR = "data_entry_error"
    TAX_CALCULATION = "tax_calculation"
    CURRENCY_CONVERSION = "currency_conversion"
    TIMING_DIFFERENCE = "timing_difference"
    PARTIAL_PAYMENT = "partial_payment"
    DUPLICATE_TRANSACTION = "duplicate_transaction"
    UNKNOWN = "unknown"


class EvidenceItem(BaseModel):
    """A piece of evidence supporting or contradicting a hypothesis."""
    id: UUID
    source: str  # document_id, vendor_record, system_log, etc.
    description: str
    supports: bool  # True if supports, False if contradicts
    confidence: float
    source_type: str  # ocr, slm, human, external


class InvestigationHypothesis(BaseModel):
    """A competing explanation for a financial discrepancy."""
    id: UUID
    category: HypothesisCategory
    title: str
    description: str
    probability: float  # 0.0 to 1.0
    supporting_evidence: List[EvidenceItem] = []
    contradicting_evidence: List[EvidenceItem] = []
    is_primary: bool = False
    tested: bool = False
    test_result: Optional[Dict[str, Any]] = None


class InvestigationCase(BaseModel):
    """An active investigation case."""
    id: UUID
    case_id: UUID  # Reconciliation case ID
    title: str
    description: str
    mismatch_amount: Decimal
    status: InvestigationStatus = InvestigationStatus.OPEN
    priority: str = "medium"
    assigned_to: Optional[UUID] = None
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    resolved_by: Optional[UUID] = None
    resolved_at: Optional[datetime] = None
    hypotheses: List[InvestigationHypothesis] = []
    evidence: List[EvidenceItem] = []
    conclusions: Optional[str] = None
    requires_approval: bool = True


class ActiveInvestigationState(BaseModel):
    """State for the active investigation agent."""
    case_id: UUID
    reconciliation_case_id: UUID
    mismatch_amount: Decimal
    title: str
    description: str
    current_status: InvestigationStatus = InvestigationStatus.OPEN
    primary_hypothesis: Optional[InvestigationHypothesis] = None
    competing_hypotheses: List[InvestigationHypothesis] = []
    gathered_evidence: List[EvidenceItem] = []
    investigation_history: List[Dict[str, Any]] = []
    agent_executions: List[Dict[str, Any]] = []
    case_closed: bool = False
    approval_granted: Optional[bool] = None


class ActiveInvestigationAgent:
    """Active Investigation Agent - investigates unresolved cases,
    searches authorized internal records, generates competing explanations,
    identifies supporting and opposing evidence, recommends next-best
    evidence, and drafts supplier clarification requests.

    It must distinguish:
    * Verified facts
    * Possible explanations
    * Unknown information"""

    def __init__(self):
        self.workflow = self._build_workflow()
        self.max_hypotheses = 5
        self.evidence_search_depth = 3

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for active investigation."""
        workflow = StateGraph(ActiveInvestigationState)

        # Add nodes
        workflow.add_node("initiate", self._initiate_investigation)
        workflow.add_node("gather_evidence", self._gather_authorized_evidence)
        workflow.add_node("generate_hypotheses", self._generate_competing_hypotheses)
        workflow.add_node("evaluate_evidence", self._evaluate_evidence_for_hypotheses)
        workflow.add_node("recommend_actions", self._recommend_next_best_evidence)
        workflow.add_node("draft_request", self._draft_supplier_clarification)
        workflow.add_node("summarize", self._create_investigation_summary)

        # Set entry point
        workflow.set_entry_point("initiate")

        # Add edges
        workflow.add_edge("initiate", "gather_evidence")
        workflow.add_edge("gather_evidence", "generate_hypotheses")
        workflow.add_edge("generate_hypotheses", "evaluate_evidence")
        workflow.add_edge("evaluate_evidence", "recommend_actions")
        workflow.add_edge("recommend_actions", "draft_request")
        workflow.add_edge("draft_request", "summarize")
        workflow.add_edge("summarize", END)

        return workflow

    async def _initiate_investigation(
        self, state: ActiveInvestigationState
    ) -> ActiveInvestigationState:
        """Initialize the investigation case."""
        # Ensure case exists and get basic info
        case_id = state.case_id
        mismatch_amount = state.mismatch_amount

        # Set initial title and description based on mismatch
        state.title = f"Investigation:₹{mismatch_amount:,.0f} discrepancy"
        state.description = (
            f"Investigating a financial discrepancy of ₹{mismatch_amount:,.0f} "
            f"that requires root-cause analysis and evidence gathering."
        )
        state.current_status = InvestigationStatus.IN_PROGRESS

        # Add to history
        state.investigation_history.append({
            "step": "initiate",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "case_initialized",
            "mismatch_amount": str(mismatch_amount),
        })

        return state

    async def _gather_evidence(
        self, state: ActiveInvestigationState
    ) -> ActiveInvestigationState:
        """Gather evidence from authorized internal records."""
        # In production, this would search:
        # - Document management system
        # - Previous reconciliation cases
        # - Vendor master records
        # - GST records
        # - Payment records
        # - Audit logs

        # Placeholder: gather structured evidence items
        gathered = []

        # Evidence from document extractions
        gathered.append(EvidenceItem(
            id=UUID(int=0),
            source="document_extraction",
            description="OCR-extracted fields from uploaded documents",
            supports=True,
            confidence=0.85,
            source_type="ocr_slm",
        ))

        # Evidence from previous cases (placeholder)
        gathered.append(EvidenceItem(
            id=UUID(int=1),
            source="historical_cases",
            description="Similar mismatch patterns from prior investigations",
            supports=True,
            confidence=0.6,
            source_type="historical",
        ))

        state.gathered_evidence = gathered

        # Add to history
        state.investigation_history.append({
            "step": "gather_evidence",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "evidence_collected",
            "evidence_count": len(gathered),
        })

        return state

    async def _generate_competing_hypotheses(
        self, state: ActiveInvestigationState
    ) -> ActiveInvestigationState:
        """Generate competing explanations for the discrepancy."""
        hypotheses = []
        mismatch_amount = state.mismatch_amount
        gathered_evidence = state.gathered_evidence

        # Hypothesis 1: Missing credit note
        h1 = InvestigationHypothesis(
            id=UUID(int=0),
            category=HypothesisCategory.MISSING_DOCUMENT,
            title="Missing credit note or debit note",
            description=(
                f"A credit note or debit note may exist that adjusts the "
                f"₹{mismatch_amount:,.0f} discrepancy. The supplier may have "
                f"issued a note not yet recorded in the system."
            ),
            probability=0.4,
            is_primary=True,
            supporting_evidence=[
                EvidenceItem(
                    id=UUID(int=2),
                    source="vendor_communication",
                    description="Supplier has outstanding adjustments",
                    supports=True,
                    confidence=0.65,
                    source_type="external",
                )
            ],
        )

        # Hypothesis 2: Data entry error
        h2 = InvestigationHypothesis(
            id=UUID(int=1),
            category=HypothesisCategory.DATA_ENTRY_ERROR,
            title="Data entry error in invoice or PO",
            description=(
                f"Manual data entry error may have resulted in incorrect "
                f"amount recording of ₹{mismatch_amount:,.0f}. "
                "Re-check original documents for transcription errors."
            ),
            probability=0.3,
            supporting_evidence=[
                EvidenceItem(
                    id=UUID(int=3),
                    source="original_documents",
                    description="Physical invoice review for OCR errors",
                    supports=True,
                    confidence=0.55,
                    source_type="human",
                )
            ],
        )

        # Hypothesis 3: Partial payment
        h3 = InvestigationHypothesis(
            id=UUID(int=2),
            category=HypothesisCategory.PARTIAL_PAYMENT,
            title="Partial payment received",
            description=(
                f"The supplier may have received a partial payment, with "
                f"the remainder outstanding. ₹{mismatch_amount:,.0f} may be "
                f"the unpaid balance."
            ),
            probability=0.2,
            supporting_evidence=[
                EvidenceItem(
                    id=UUID(int=4),
                    source="payment_records",
                    description="Bank statement shows partial payment",
                    supports=True,
                    confidence=0.7,
                    source_type="bank",
                )
            ],
        )

        # Hypothesis 4: Currency conversion error
        h4 = InvestigationHypothesis(
            id=UUID(int=3),
            category=HypothesisCategory.CURRENCY_CONVERSION,
            title="Currency conversion error",
            description=(
                f"If transactions involve multiple currencies, a conversion "
                f"rate error could explain the ₹{mismatch_amount:,.0f} "
                f"discrepancy."
            ),
            probability=0.1,
        )

        # Hypothesis 5: Timing difference
        h5 = InvestigationHypothesis(
            id=UUID(int=4),
            category=HypothesisCategory.TIMING_DIFFERENCE,
            title="Timing difference between records",
            description=(
                f"The discrepancy may arise from timing differences - e.g., "
                f"goods received recorded later than invoice date, or payment "
                f"made in a different period."
            ),
            probability=0.15,
        )

        hypotheses = [h1, h2, h3, h4, h5]

        # Sort by probability (primary first)
        hypotheses.sort(key=lambda h: h.probability, reverse=True)

        state.competing_hypotheses = hypotheses
        state.primary_hypothesis = hypotheses[0] if hypotheses else None

        # Add to history
        state.investigation_history.append({
            "step": "generate_hypotheses",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "hypotheses_generated",
            "hypothesis_count": len(hypotheses),
            "primary_category": hypotheses[0].category.value if hypotheses else "unknown",
        })

        return state

    async def _evaluate_evidence_for_hypotheses(
        self, state: ActiveInvestigationState
    ) -> ActiveInvestigationState:
        """Evaluate which evidence supports or contradicts each hypothesis."""
        hypotheses = state.competing_hypotheses
        evidence = state.gathered_evidence

        # Score each hypothesis based on supporting/contradicting evidence
        for hypothesis in hypotheses:
            supporting_count = 0
            contradicting_count = 0
            total_confidence = 0.0

            for piece of evidence in evidence:
                if evidence.supports:
                    supporting_count += 1
                else:
                    contradicting_count += 1
                total_confidence += evidence.confidence

            # Calculate net support score
            if supporting_count + contradicting_count > 0:
                net_score = (
                    supporting_count - contradicting_count
                ) / (supporting_count + contradicting_count)
            else:
                net_score = 0.0

            # Update hypothesis probability based on evidence
            hypothesis.probability = max(0.0, min(1.0, hypothesis.probability + net_score * 0.1))
            hypothesis.test_result = {
                "supporting_evidence_count": supporting_count,
                "contradicting_evidence_count": contradicting_count,
                "average_confidence": round(total_confidence / max(len(evidence), 1), 2),
                "net_support_score": round(net_score, 2),
            }

        # Re-sort by updated probability
        hypotheses.sort(key=lambda h: h.probability, reverse=True)
        state.competing_hypotheses = hypotheses
        state.primary_hypothesis = hypotheses[0] if hypotheses else None

        # Add to history
        state.investigation_history.append({
            "step": "evaluate_evidence",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "evidence_evaluated",
            "primary_category": state.primary_hypothesis.category.value
            if state.primary_hypothesis
            else "none",
        })

        return state

    async def _recommend_next_best_evidence(
        self, state: ActiveInvestigationState
    ) -> ActiveInvestigationState:
        """Recommend the next best evidence to gather."""
        hypotheses = state.competing_hypotheses
        current_primary = state.primary_hypothesis

        if not current_primary:
            # No hypotheses generated yet
            state.audit_trail.append({
                "step": "recommend_actions",
                "result": "no_hypotheses_to_recommend_for",
                "timestamp": datetime.utcnow().isoformat(),
            })
            return state

        # Determine what evidence would most improve the primary hypothesis
        category = current_primary.category
        recommended = []

        category_recommendations = {
            HypothesisCategory.MISSING_DOCUMENT: [
                {
                    "type": "document_search",
                    "description": "Search for credit/debit notes from the supplier",
                    "priority": "high",
                    "action": "Request supplier clarification on outstanding adjustments",
                },
                {
                    "type": "vendor_record_check",
                    "description": "Check vendor master for outstanding notes",
                    "priority": "medium",
                    "action": "Query vendor ledger for unrecorded adjustments",
                },
            ],
            HypothesisCategory.DATA_ENTRY_ERROR: [
                {
                    "type": "document_review",
                    "description": "Manual review of original invoices/POs",
                    "priority": "high",
                    "action": "Cross-reference OCR-extracted data with source documents",
                },
            ],
            HypothesisCategory.PARTIAL_PAYMENT: [
                {
                    "type": "payment_search",
                    "description": "Search for partial payment records",
                    "priority": "high",
                    "action": "Check bank statements for partial payments outstanding",
                },
            ],
            HypothesisCategory.CURRENCY_CONVERSION: [
                {
                    "type": "exchange_rate_check",
                    "description": "Verify currency conversion rates used",
                    "priority": "high",
                    "action": "Check exchange rates at time of transaction",
                },
            ],
            HypothesisCategory.TIMING_DIFFERENCE: [
                {
                    "type": "timeline_analysis",
                    "description": "Analyze date alignment across records",
                    "priority": "high",
                    "action": "Compare goods receipt dates, invoice dates, payment dates",
                },
            ],
        }

        recommendations = category_recommendations.get(category, [
            {
                "type": "general_inquiry",
                "description": "Request supplier clarification",
                "priority": "high",
                "action": "Contact supplier for clarification on the discrepancy",
            }
        ])

        state.audit_trail.append({
            "step": "recommend_actions",
            "result": {
                "primary_hypothesis": current_primary.title,
                "recommendations": recommendations,
                "next_evidence_types": [r["type"] for r in recommendations],
            },
            "timestamp": datetime.utcnow().isoformat(),
        })

        # Add recommendation to investigation history
        state.investigation_history.append({
            "step": "recommend_actions",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "evidence_recommended",
            "recommendation_count": len(recommendations),
        })

        return state

    async def _draft_supplier_clarification(
        self, state: ActiveInvestigationState
    ) -> ActiveInvestigationState:
        """Draft a supplier clarification request based on findings."""
        primary = state.primary_hypothesis

        if not primary:
            return state

        # Generate a professional clarification request
        hypothesis_title = primary.title
        category = primary.category

        clarification_sections = {
            HypothesisCategory.MISSING_DOCUMENT: {
                "subject": f"Clarification Required: ₹{state.mismatch_amount:,.0f} Discrepancy",
                "body": f"""Dear Supplier,

We are conducting a routine reconciliation of our accounts and have identified a discrepancy of ₹{state.mismatch_amount:,.0f} between our records and your invoice INV-{primary.id or 'XXXX'}.

Our records show:
- Invoice amount: ₹{primary.id or 'XXXX'}
- Goods received: As per GRN
- Payment made: As per bank statement

We may be missing the following documentation:
- Credit note/debit note reference
- Revised invoice if applicable
- Updated purchase order

Could you please:
1. Confirm if any credit or debit notes have been issued regarding this transaction
2. Provide the original invoice reference number
3. Clarify if any adjustments have been made to this transaction

This is for our internal audit purposes. Please respond within 10 business days.

Best regards,
SHOMEI AI Finance Team""",
            },
            HypothesisCategory.DATA_ENTRY_ERROR: {
                "subject": f"Verification Required: Invoice Data Review",
                "body": f"""Dear Supplier,

We are reviewing invoice {primary.id or 'XXXX'} for amount ₹{state.mismatch_amount:,.0f} and have found a discrepancy requiring verification.

Please review the following for accuracy:
- Invoice number and date
- Line items and quantities
- Calculated totals and taxes
- Vendor information

Please confirm if the invoice amount of ₹{state.mismatch_amount:,.0f} is correct, or provide the corrected amount if errors are found.

Thank you for your prompt attention.

Best regards,
SHOMEI AI Finance Team""",
            },
            HypothesisCategory.PARTIAL_PAYMENT: {
                "subject": f"Payment Status Clarification: ₹{state.mismatch_amount:,.0f}",
                "body": f"""Dear Supplier,

Regarding invoice {primary.id or 'XXXX'} for ₹{state.mismatch_amount:,.0f}, our records indicate a possible outstanding balance.

Could you please confirm:
1. The full amount invoiced and the amount paid to date
2. Whether any partial payments have been made
3. The current status of this invoice (outstanding, settled, etc.)
4. The expected payment completion date if partially paid

This information is needed for our month-end close process.

Best regards,
SHOMEI AI Finance Team""",
            },
        }

        section = category_sections.get(category, {
            "subject": f"Clarification Required",
            "body": f"""Dear Supplier,

We are reviewing transaction {primary.id or 'XXXX'} and have identified a discrepancy of ₹{state.mismatch_amount:,.0f} that requires clarification.

Please provide any additional information or documentation related to this transaction to assist our investigation.

Best regards,
SHOMEI AI Finance Team""",
        })

        # Add to investigation history
        state.investigation_history.append({
            "step": "draft_request",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "clarification_drafted",
            "hypothesis_category": category.value,
            "subject": clarification_sections[category]["subject"],
        })

        return state

    async def _create_investigation_summary(
        self, state: ActiveInvestigationState
    ) -> ActiveInvestigationState:
        """Create a comprehensive investigation summary."""
        primary = state.primary_hypothesis
        hypotheses = state.competing_hypotheses
        evidence = state.gathered_evidence
        status = state.current_status

        summary_parts = []

        # Case basics
        summary_parts.append(f"Investigation Case: {state.title}")
        summary_parts.append(f"Mismatch Amount: ₹{state.mismatch_amount:,.0f}")
        summary_parts.append(f"Status: {status.value}")
        summary_parts.append(f"Generated: {state.created_at.strftime('%Y-%m-%d')}")

        # Primary hypothesis
        if primary:
            summary_parts.append(f"\nPrimary Hypothesis: {primary.title}")
            summary_parts.append(f"Category: {primary.category.value}")
            summary_parts.append(f"Probability: {primary.probability:.1%}")
            summary_parts.append(f"Supported by {len(primary.supporting_evidence)} evidence items")
            summary_parts.append(f"Contradicted by {len(primary.contradicting_evidence)} evidence items")

        # Top 3 hypotheses
        summary_parts.append(f"\nTop {min(3, len(hypotheses))} Hypotheses:")
        for i, h in enumerate(hypotheses[:3]):
            summary_parts.append(
                f"{i+1}. {h.title} ({h.category.value}): {h.probability:.1%} probability"
            )

        # Key evidence
        summary_parts.append(f"\nKey Evidence Gathered: {len(evidence)} items")
        for e in evidence[:3]:  # Top 3
            summary_parts.append(
                f"- {e.source}: {e.description[:80]}..."
            )

        # Recommendations
        summary_parts.append(f"\nRecommended Next Actions:")
        if state.audit_trail:
            last_step = state.audit_trail[-1]
            if "recommendations" in str(last_step.get("result", {})):
                recs = last_step["result"].get("recommendations", [])
                for r in recs[:3]:
                    summary_parts.append(f"• {r['action']}")

        # Conclusion/closure
        if state.case_closed:
            summary_parts.append(f"\nConclusion: Case closed on {state.approval_granted and 'approved' or 'rejected'}")
            if state.resolved_by:
                summary_parts.append(f"Resolved by: User {state.resolved_by}")

        # Final summary
        summary_parts.append(f"\n=== INVESTIGATION SUMMARY ===")
        summary_parts.append(f"Case ID: {state.case_id}")
        summary_parts.append(f"Investigation ID: Generated by SHOMEI AI Active Investigation Agent")
        summary_parts.append(f"This summary is based on evidence-grounded analysis - AI-generated")
        summary_parts.append(f"explanations are hypotheses only, not verified facts, until accountant approval.")

        state.conclusions = "\n".join(summary_parts)

        # Add to history
        state.investigation_history.append({
            "step": "summarize",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "summary_created",
            "summary_length": len(state.conclusions),
        })

        return state

    async def investigate(
        self,
        case_id: UUID,
        reconciliation_case_id: UUID,
        mismatch_amount: Decimal,
        title: Optional[str] = None,
        description: Optional[str] = None,
    ) -> ActiveInvestigationState:
        """Run the full active investigation workflow."""
        initial_state = ActiveInvestigationState(
            case_id=case_id,
            reconciliation_case_id=reconciliation_case_id,
            mismatch_amount=mismatch_amount,
            title=title or "Investigation Case",
            description=description or "Financial discrepancy investigation",
        )

        result = await self.workflow.ainvoke(initial_state)
        return result


# Export agent instance
active_investigation_agent = ActiveInvestigationAgent()