"""SHOMEI AI - Review and Audit Coordinator Agent"""

from enum import Enum
from typing import Dict, Any, Optional, List
from uuid import UUID
from datetime import datetime

from langgraph.graph import StateGraph, END
from pydantic import BaseModel


class ReviewStatus(str, Enum):
    """Review decision status."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    DEFERRED = "deferred"


class ReviewPriority(str, Enum):
    """Review priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ReviewDecision(BaseModel):
    """A review/approval decision."""
    id: UUID
    case_id: UUID
    reviewer_id: UUID
    decision: ReviewStatus
    notes: str
    financial_impact: Decimal
    recorded_at: datetime
    audit_trail_entry: Dict[str, Any]


class AuditEventCoordination(BaseModel):
    """Coordinates audit events and review workflow."""
    review_id: UUID
    case_id: UUID
    events: List[Dict[str, Any]] = []
    approvals: List[ReviewDecision] = []
    rejection_reasons: List[str] = []
    correction_history: List[Dict[str, Any]] = []
    blockchain_proofs: List[Dict[str, Any]] = []


class ReviewAuditCoordinatorAgent:
    """Review and Audit Coordinator - prepares case summaries,
    requests human approval, records reviewer decisions, updates case
    status, and creates audit events for end-to-end traceability."""

    def __init__(self):
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for review and audit coordination."""
        workflow = StateGraph(AuditEventCoordination)

        # Add nodes
        workflow.add_node("prepare_summary", self._prepare_case_summary)
        workflow.add_node("request_approval", self._request_human_approval)
        workflow.add_node("record_decision", self._record_reviewer_decision)
        workflow.add_node("update_status", self._update_case_status)
        workflow.add_node("create_audit_event", self._create_coordinated_audit_event)
        workflow.add_node("generate_passport", self._generate_reconciliation_passport)

        # Set entry point
        workflow.set_entry_point("prepare_summary")

        # Add edges
        workflow.add_edge("prepare_summary", "request_approval")
        workflow.add_edge("request_approval", "record_decision")
        workflow.add_edge("record_decision", "update_status")
        workflow.add_edge("update_status", "create_audit_event")
        workflow.add_edge("create_audit_event", "generate_passport")
        workflow.add_edge("generate_passport", END)

        return workflow

    async def _prepare_case_summary(self, coordination: AuditEventCoordination) -> AuditEventCoordination:
        """Prepare a comprehensive case summary for review."""
        # Gather information from associated investigation and reconciliation
        case_id = coordination.events[0].get("case_id", "") if coordination.events else ""

        summary = {
            "case_id": case_id,
            "title": coordination.events[0].get("title", "Untitled") if coordination.events else "",
            "mismatch_amount": coordination.events[0].get("mismatch_amount", Decimal("0")) if coordination.events else Decimal("0"),
            "status": coordination.events[0].get("status", "open") if coordination.events else "open",
            "primary_hypothesis": coordination.events[0].get("primary_hypothesis", "none") if coordination.events else "none",
            "evidence_count": len(coordination.events) - 1 if coordination.events else 0,
            "contradictions_detected": len([e for e in coordination.events if e.get("is_contradiction", False)]) if coordination.events else 0,
            "recommendations": coordination.events[0].get("recommendations", []) if coordination.events else [],
        }

        coordination.events.append({
            "step": "prepare_summary",
            "timestamp": datetime.utcnow().isoformat(),
            "case_summary": summary,
            "summary_ready": True,
        })

        return coordination

    async def _request_human_approval(self, coordination: AuditEventCoordination) -> AuditEventCoordination:
        """Request human approval for financial changes."""
        # In a real system, this would:
        # - Create an approval task in the workflow system
        # - Send notification to appropriate reviewer
        # - Set deadline for decision
        # - Track approval status

        # Placeholder: mark as pending approval
        coordination.events.append({
            "step": "request_approval",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "approval_requested",
            "approval_required": True,
            "approver_role": "accountant",
            "estimated_decision_time": "48 hours",
        })

        return coordination

    async def _record_reviewer_decision(
        self, coordination: AuditEventCoordination,
        decision: ReviewStatus,
        notes: str = "",
        reviewer_id: UUID = UUID(int=0),
        financial_impact: Decimal = Decimal("0"),
    ) -> AuditEventCoordination:
        """Record the reviewer's decision."""
        decision_record = ReviewDecision(
            id=UUID(int=0),
            case_id=coordination.review_id,
            reviewer_id=reviewer_id,
            decision=decision,
            notes=notes,
            financial_impact=financial_impact,
            recorded_at=datetime.utcnow(),
        )

        # Add audit trail entry
        coordination.events.append({
            "step": "record_decision",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "reviewer_decision_recorded",
            "decision": decision.value,
            "notes": notes,
            "financial_impact": str(financial_impact),
        })

        coordination.approvals.append(decision_record)

        # Also record rejection reason if rejected
        if decision == ReviewStatus.REJECTED and notes:
            coordination.rejection_reasons.append(notes)

        return coordination

    async def _update_case_status(
        self, coordination: AuditEventCoordination,
        new_status: str,
    ) -> AuditEventCoordination:
        """Update the case status based on review decision."""
        # Determine new status
        if new_status == "approved":
            final_status = "resolved"
        elif new_status == "rejected":
            final_status = "under_investigation"  # Send back for more investigation
        else:
            final_status = new_status

        coordination.events.append({
            "step": "update_status",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "case_status_updated",
            "new_status": final_status,
        })

        return coordination

    async def _create_coordinated_audit_event(
        self, coordination: AuditEventCoordination
    ) -> AuditEventCoordination:
        """Create a comprehensive audit event recording the full workflow."""
        audit_event = {
            "event_type": "reconciliation_review_completed",
            "description": f"Reconciliation case {coordination.review_id} reviewed and decision recorded",
            "involved_parties": [
                {"role": "system", "name": "SHOMEI AI"},
                {"role": "reviewer", "name": "Human Accountant"},
            ],
            "actions_taken": [e.get("action", "") for e in coordination.events if "step" in e],
            "decisions_made": [a.decision.value for a in coordination.approvals],
            "financial_impacts": [str(a.financial_impact) for a in coordination.approvals],
            "timestamp": datetime.utcnow().isoformat(),
            "correlation_id": str(coordination.review_id),
        }

        coordination.events.append({
            "step": "create_audit_event",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "audit_event_created",
            "audit_event_id": audit_event["event_type"],
        })

        # Store the audit event
        coordination.events.append(audit_event)

        return coordination

    async def _generate_reconciliation_passport(
        self, coordination: AuditEventCoordination
    ) -> AuditEventCoordination:
        """Generate a Reconciliation Passport - versioned investigation record.

        The passport contains:
        * Transaction identity
        * Document references
        * Extracted financial fields
        * Evidence relationships
        * Contradictions
        * Agent actions
        * Repair simulations
        * Human decisions
        * Audit events
        * Blockchain proofs
        """
        # Collect all information from the workflow
        passport = {
            "passport_id": str(coordination.review_id),
            "generated_at": datetime.utcnow().isoformat(),
            "transaction_identity": coordination.events[0].get("transaction_identity", {})
            if coordination.events
            else {},
            "document_references": coordination.events[0].get("document_references", {})
            if coordination.events
            else {},
            "extracted_financial_fields": coordination.events[0].get("extracted_fields", {})
            if coordination.events
            else {},
            "evidence_relationships": {
                "total_contradictions": len([
                    e for e in coordination.events
                    if e.get("is_contradiction", False)
                ]) if coordination.events else 0,
                "contradiction_ids": [
                    e.get("contradiction_id", "")
                    for e in coordination.events
                    if e.get("is_contradiction", False)
                ] if coordination.events else [],
            },
            "agent_actions": {
                "steps_completed": len([
                    e for e in coordination.events
                    if e.get("step") in [
                        "prepare_summary", "request_approval",
                        "record_decision", "update_status",
                        "create_audit_event", "generate_passport"
                    ]
                ]) if coordination.events else 0,
                "agents_activated": [
                    "IntakeTriage",
                    "DocumentUnderstanding",
                    "EntityResolution",
                    "ContradictionSentinel",
                    "ActiveInvestigation",
                    "ReviewAuditCoordinator",
                ],
            },
            "human_decisions": {
                "approvals_recorded": len(coordination.approvals),
                "decisions": [
                    {
                        "decision": a.decision.value,
                        "notes": a.notes,
                        "reviewer_id": str(a.reviewer_id),
                        "recorded_at": a.recorded_at.isoformat(),
                    }
                    for a in coordination.approvals
                ],
            },
            "audit_events": [
                {
                    "type": e.get("step", ""),
                    "timestamp": e.get("timestamp", ""),
                    "action": e.get("action", ""),
                }
                for e in coordination.events
                if e.get("step") in [
                    "prepare_summary", "request_approval",
                    "record_decision", "update_status",
                    "create_audit_event"
                ]
            ],
            "blockchain_proofs": coordination.events[0].get("blockchain_proofs", [])
            if coordination.events
            else [],
        }

        coordination.events.append({
            "step": "generate_passport",
            "timestamp": datetime.utcnow().isoformat(),
            "action": "reconciliation_passport_generated",
            "passport_id": passport["passport_id"],
        })

        coordination.passport = passport

        return coordination

    async def coordinate(
        self,
        review_id: UUID,
        case_id: UUID,
        initial_events: List[Dict[str, Any]] = None,
    ) -> AuditEventCoordination:
        """Run the full review and audit coordination workflow."""

        initial_coordination = AuditEventCoordination(
            review_id=review_id,
            case_id=case_id,
            events=initial_events or [],
        )

        result = await self.workflow.ainvoke(initial_coordination)
        return result


# Export agent instance
review_audit_coordinator_agent = ReviewAuditCoordinatorAgent()