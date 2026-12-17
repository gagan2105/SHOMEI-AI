"""SHOMEI AI - Reconciliation Planner Agent"""

from enum import Enum
from typing import Dict, Any, Optional, List
from uuid import UUID
from decimal import Decimal

from langgraph.graph import StateGraph, END
from pydantic import BaseModel


class ReconciliationScope(str, Enum):
    """Scope of reconciliation planning."""
    INVOICE_TO_PO = "invoice_to_po"
    INVOICE_TO_GRN = "invoice_to_grn"
    INVOICE_TO_BANK = "invoice_to_bank"
    PO_TO_GRN = "po_to_grn"
    FULL_CYCLE = "full_cycle"


class RulePriority(str, Enum):
    """Priority levels for reconciliation rules."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class PlannerState(BaseModel):
    """State for the reconciliation planner agent."""
    case_id: UUID
    documents: List[UUID] = []  # Document IDs involved
    reconciliation_type: ReconciliationScope = ReconciliationScope.FULL_CYCLE
    selected_rules: List[Dict[str, Any]] = []
    comparison_plan: Dict[str, Any] = {}
    expected_outcomes: List[str] = []
    investigation_questions: List[str] = []
    priority: str = "medium"
    estimated_duration_minutes: int = 30


class ReconciliationPlannerAgent:
    """Reconciliation Planner Agent - determines which records to compare,
    selects appropriate reconciliation rules, and plans multi-document
    verification."""

    def __init__(self):
        self.workflow = self._build_workflow()

    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow for reconciliation planning."""
        workflow = StateGraph(PlannerState)

        # Add nodes
        workflow.add_node("determine_scope", self._determine_reconciliation_scope)
        workflow.add_node("select_rules", self._select_reconciliation_rules)
        workflow.add_node("create_plan", self._create_comparison_plan)
        workflow.add_node("generate_questions", self._generate_investigation_questions)

        # Set entry point
        workflow.set_entry_point("determine_scope")

        # Add edges
        workflow.add_edge("determine_scope", "select_rules")
        workflow.add_edge("select_rules", "create_plan")
        workflow.add_edge("create_plan", "generate_questions")
        workflow.add_edge("generate_questions", END)

        return workflow

    async def _determine_reconciliation_scope(
        self, state: PlannerState
    ) -> PlannerState:
        """Determine the reconciliation scope based on available documents."""
        docs = state.documents

        if len(docs) < 2:
            state.reconciliation_type = ReconciliationScope.FULL_CYCLE
            return state

        # Determine scope based on document types (would come from triage)
        # For now, use a simplified heuristic
        document_types = set()
        for doc_id in docs:
            # In production, fetch document types from DB
            document_types.add("invoice")  # Placeholder

        # Map types to reconciliation scope
        if len(document_types) >= 2:
            # Multiple document types - full cycle
            state.reconciliation_type = ReconciliationScope.FULL_CYCLE
        elif "invoice" in document_types and len(docs) == 2:
            # Two documents - invoice to something
            state.reconciliation_type = ReconciliationScope.INVOICE_TO_PO
        else:
            state.reconciliation_type = ReconciliationScope.FULL_CYCLE

        return state

    async def _select_rules(
        self, state: PlannerState
    ) -> PlannerState:
        """Select appropriate reconciliation rules based on scope and document types."""
        scope = state.reconciliation_type
        rules = []

        # Select rules based on reconciliation scope
        if scope == ReconciliationScope.INVOICE_TO_PO:
            rules = [
                {
                    "rule_id": "amount_tolerance",
                    "priority": RulePriority.HIGH,
                    "description": "Compare invoice and PO amounts within tolerance",
                    "fields": ["amount"],
                    "tolerance_percent": 5.0,
                    "tolerance_absolute": 1.0,
                },
                {
                    "rule_id": "vendor_match",
                    "priority": RulePriority.HIGH,
                    "description": "Verify vendor names match",
                    "fields": ["vendor"],
                    "match_level": "exact",
                },
                {
                    "rule_id": "date_within_tolerance",
                    "priority": RulePriority.MEDIUM,
                    "description": "Check dates within 30 days",
                    "fields": ["date"],
                    "tolerance_days": 30,
                },
            ]
        elif scope == ReconciliationScope.INVOICE_TO_GRN:
            rules = [
                {
                    "rule_id": "grn_amount_match",
                    "priority": RulePriority.CRITICAL,
                    "description": "Compare invoice total with GRN quantity × rate",
                    "fields": ["amount", "quantity"],
                },
                {
                    "rule_id": "invoice_grn_vendor",
                    "priority": RulePriority.HIGH,
                    "description": "Match vendor across invoice and GRN",
                    "fields": ["vendor"],
                },
            ]
        elif scope == ReconciliationScope.INVOICE_TO_BANK:
            rules = [
                {
                    "rule_id": "bank_amount_match",
                    "priority": RulePriority.CRITICAL,
                    "description": "Compare invoice with bank payment amount",
                    "fields": ["amount"],
                },
                {
                    "rule_id": "payment_vendor_match",
                    "priority": RulePriority.HIGH,
                    "description": "Verify payment vendor matches invoice",
                    "fields": ["vendor"],
                },
                {
                    "rule_id": "payment_date_range",
                    "priority": RulePriority.MEDIUM,
                    "description": "Check payment date within invoice date range",
                    "fields": ["date"],
                },
            ]
        elif scope == ReconciliationScope.PO_TO_GRN:
            rules = [
                {
                    "rule_id": "po_grn_quantity",
                    "priority": RulePriority.HIGH,
                    "description": "Compare PO quantity with GRN received quantity",
                    "fields": ["quantity"],
                },
                {
                    "rule_id": "po_grn_vendor",
                    "priority": RulePriority.MEDIUM,
                    "description": "Match vendor on PO and GRN",
                    "fields": ["vendor"],
                },
            ]
        else:  # FULL_CYCLE
            rules = [
                {
                    "rule_id": "full_cycle_amount_consistency",
                    "priority": RulePriority.CRITICAL,
                    "description": "Ensure amount consistency across PO, invoice, GRN, and bank",
                    "fields": ["amount"],
                },
                {
                    "rule_id": "full_cycle_vendor_chain",
                    "priority": RulePriority.HIGH,
                    "description": "Verify vendor consistency: PO → invoice → GRN → bank",
                    "fields": ["vendor"],
                },
                {
                    "rule_id": "full_cycle_date_alignment",
                    "priority": RulePriority.MEDIUM,
                    "description": "Align dates across all documents",
                    "fields": ["date"],
                },
            ]

        state.selected_rules = rules
        return state

    async def _create_comparison_plan(
        self, state: PlannerState
    ) -> PlannerState:
        """Create a detailed comparison plan based on selected rules."""
        rules = state.selected_rules
        plan = {
            "comparisons": [],
            "order": [],
            "parallel_groups": [],
        }

        for i, rule in enumerate(rules):
            comparison = {
                "rule_id": rule["rule_id"],
                "priority": rule["priority"],
                "fields": rule.get("fields", []),
                "parameters": {
                    k: v for k, v in rule.items()
                    if k not in ["rule_id", "priority", "fields", "description"]
                },
                "order": i,
            }
            plan["comparisons"].append(comparison)

        # Order by priority (critical first)
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        plan["order"] = sorted(
            [c["rule_id"] for c in plan["comparisons"]],
            key=lambda rid: priority_order.get(
                next(r["priority"] for r in rules if r["rule_id"] == rid), 99
            ),
        )

        # Group parallel comparisons
        plan["parallel_groups"] = self._group_parallel_comparisons(plan["order"], rules)

        state.comparison_plan = plan
        return state

    @staticmethod
    def _group_parallel_comparisons(
        ordered_rules: List[str],
        rules: List[Dict[str, Any]],
    ) -> List[List[str]]:
        """Group rules that can run in parallel."""
        groups = []
        done = set()

        for rule_id in ordered_rules:
            # Find this rule
            rule = next((r for r in rules if r["rule_id"] == rule_id), None)
            if not rule:
                continue

            # Check if any field depends on another rule's result
            can_run_parallel = True
            for done_rule in done:
                done_rule_rule = next(
                    (r for r in rules if r["rule_id"] == done_rule), None
                )
                if done_rule_rule and "depends_on" in done_rule_rule:
                    if rule_id in done_rule_rule["depends_on"]:
                        can_run_parallel = False
                        break

            # Add to appropriate group
            if can_run_parallel:
                # Find or create a group
                added = False
                for group in groups:
                    if rule_id not in group:
                        group.append(rule_id)
                        added = True
                        break
                if not added:
                    groups.append([rule_id])
            done.add(rule_id)

        return groups

    async def _generate_investigation_questions(
        self, state: PlannerState
    ) -> PlannerState:
        """Generate investigation questions based on identified gaps."""
        plan = state.comparison_plan
        questions = []

        # Based on mismatched fields or missing matches
        for comparison in plan.get("comparisons", []):
            rule_id = comparison["rule_id"]
            if not comparison.get("result", {}).get("matched", True):
                # Generate question based on rule
                if rule_id == "amount_tolerance":
                    questions.append(
                        f"Amount mismatch detected: what is the actual payable amount?"
                    )
                elif rule_id == "vendor_match":
                    questions.append(
                        f"Vendor name discrepancy: are these the same entity?"
                    )
                elif rule_id == "grn_amount_match":
                    questions.append(
                        f"GRN quantity differs from invoice: verify received quantity"
                    )
                elif rule_id == "bank_amount_match":
                    questions.append(
                        f"Bank payment amount differs from invoice: confirm payment"
                    )

        state.investigation_questions = questions
        return state

    async def plan(
        self,
        case_id: UUID,
        documents: List[UUID],
        reconciliation_type: str = "full_cycle",
    ) -> PlannerState:
        """Run the full reconciliation planning workflow."""
        initial_state = PlannerState(
            case_id=case_id,
            documents=documents,
            reconciliation_type=ReconciliationScope(reconciliation_type),
        )

        result = await self.workflow.ainvoke(initial_state)
        return result


# Export agent instance
reconciliation_planner_agent = ReconciliationPlannerAgent()