# system_core/state_machine.py
# ExceptionGateway State Machine — implements the full governance lifecycle
# per ExceptionGateway_StateMachine_v1.md and ExceptionGateway_Compensation_v1.md

from enum import Enum, auto
from typing import Any, Callable


class State(Enum):
    INITIATED = auto()
    EVALUATED = auto()
    APPROVAL_REQUIRED = auto()
    ESCALATED = auto()
    APPROVED = auto()
    REJECTED = auto()
    PENDING_ERP_CONFIRMATION = auto()
    EXECUTED = auto()
    ROLLBACK_INITIATED = auto()
    AUDITED = auto()


class ExceptionGatewayMachine:
    def __init__(self, context: dict):
        self.state = State.INITIATED
        self.context = context
        self._audit_log: list[dict] = []
        self._on_transition: Callable | None = None

    def get_current_state(self) -> State:
        return self.state

    def available_events(self) -> list[str]:
        """Return the list of events that are valid from the current state."""
        return [event for (state, event) in self._transitions if state == self.state]

    def is_terminal(self) -> bool:
        """True when no further transitions are possible (REJECTED, AUDITED, …)."""
        return len(self.available_events()) == 0

    def on_transition(self, callback: Callable) -> None:
        self._on_transition = callback

    def transition(self, event: str, payload: dict | None = None) -> tuple[bool, str]:
        payload = payload or {}
        handler = self._transitions.get((self.state, event))
        if handler is None:
            return False, (
                f"Invalid transition: event '{event}' is not allowed "
                f"from state '{self.state.name}'"
            )
        return handler(payload)

    def log_audit(self, event_details: dict) -> None:
        self._audit_log.append(event_details)
        print(f"--- AUDIT LOGGED ---")
        print(f"  EventID:    {event_details.get('EventID', 'N/A')}")
        print(f"  RefID:      {event_details.get('TransactionRefID', 'N/A')}")
        print(f"  FinalState: {event_details.get('FinalStateReached', 'N/A')}")
        print(f"  Outcome:    {event_details.get('FinalOutcome', 'N/A')}")
        print(f"---------------------")

    def _set_state(self, new_state: State) -> None:
        old = self.state
        self.state = new_state
        if self._on_transition:
            self._on_transition(old, new_state)

    # ------------------------------------------------------------------
    # Transition handlers
    # ------------------------------------------------------------------

    def _handle_trigger_detected(self, payload: dict) -> tuple[bool, str]:
        self._set_state(State.EVALUATED)
        return True, "Trigger detected — moved from INITIATED to EVALUATED."

    def _handle_crs_complete(self, payload: dict) -> tuple[bool, str]:
        crs = payload.get("crs_score", 0)
        self.context["crs_score"] = crs
        self.context["crs_rationale"] = payload.get("rationale", "")
        self.context["component_scores"] = payload.get("component_scores", {})

        if crs <= 30:
            # Low risk: auto-approve, but still run through the PO/ERP flow so
            # a purchase order is actually generated and confirmed.
            self.context["auto_approved"] = True
            self.context.setdefault("approvers", []).append("SYSTEM_AUTO")
            self._set_state(State.APPROVED)
            return True, f"CRS={crs} — Auto-approved (low risk). Moved to APPROVED."
        elif 31 <= crs <= 60:
            self._set_state(State.APPROVAL_REQUIRED)
            return True, f"CRS={crs} — APPROVAL_REQUIRED (Buyer level)."
        elif 61 <= crs <= 90:
            self._set_state(State.APPROVAL_REQUIRED)
            return True, f"CRS={crs} — APPROVAL_REQUIRED (Multi-level check)."
        else:
            self._set_state(State.ESCALATED)
            return True, f"CRS={crs} — ESCALATED. Requires Executive Council sign-off."

    def _handle_approve(self, payload: dict) -> tuple[bool, str]:
        role = payload.get("approver_role", "Unknown")
        self.context.setdefault("approvers", []).append(role)
        self._set_state(State.APPROVED)
        return True, f"Approved by {role}. Moved to APPROVED."

    def _handle_reject(self, payload: dict) -> tuple[bool, str]:
        role = payload.get("approver_role", "Unknown")
        self.context["rejected_by"] = role
        self.context["reject_reason"] = payload.get("reason", "No reason provided")
        self._set_state(State.REJECTED)
        return True, f"Rejected by {role}. Moved to REJECTED (terminal)."

    def _handle_po_generated(self, payload: dict) -> tuple[bool, str]:
        po_id = payload.get("po_id", "UNKNOWN")
        self.context["po_id"] = po_id
        self._set_state(State.PENDING_ERP_CONFIRMATION)
        return True, f"PO {po_id} generated — awaiting ERP confirmation."

    def _handle_erp_webhook_success(self, payload: dict) -> tuple[bool, str]:
        self._set_state(State.EXECUTED)
        return True, f"ERP confirmed (status={payload.get('status')}) — moved to EXECUTED."

    def _handle_erp_webhook_failure(self, payload: dict) -> tuple[bool, str]:
        reason = payload.get("reason", "Unknown failure")
        self.context["failure_reason"] = reason
        self._set_state(State.ROLLBACK_INITIATED)
        return True, f"ERP failure ({reason}) — compensation rollback initiated."

    def _handle_manual_revert(self, payload: dict) -> tuple[bool, str]:
        self.context["compensated"] = True
        self.context["revert_reason"] = payload.get("reason", "Manual revert")
        self._set_state(State.APPROVED)
        return True, "Compensation complete — reverted to APPROVED."

    def _handle_shipment_received(self, payload: dict) -> tuple[bool, str]:
        self._set_state(State.AUDITED)
        return True, "Shipment confirmed — governance cycle closed (AUDITED)."

    # ------------------------------------------------------------------
    # Transition table
    # ------------------------------------------------------------------

    @property
    def _transitions(self) -> dict:
        return {
            # Phase A: Discovery & Scoring
            (State.INITIATED, "TRIGGER_DETECTED"): self._handle_trigger_detected,
            (State.EVALUATED, "CRS_COMPLETE"): self._handle_crs_complete,
            # Phase B: Governance
            (State.APPROVAL_REQUIRED, "APPROVE"): self._handle_approve,
            (State.APPROVAL_REQUIRED, "REJECT"): self._handle_reject,
            # Escalated (CRS > 90): Executive Council can approve or reject
            (State.ESCALATED, "APPROVE"): self._handle_approve,
            (State.ESCALATED, "REJECT"): self._handle_reject,
            # Phase C: Execution with compensation
            (State.APPROVED, "PO_GENERATED"): self._handle_po_generated,
            (State.PENDING_ERP_CONFIRMATION, "ERP_WEBHOOK_SUCCESS"): self._handle_erp_webhook_success,
            (State.PENDING_ERP_CONFIRMATION, "ERP_WEBHOOK_FAILURE"): self._handle_erp_webhook_failure,
            (State.ROLLBACK_INITIATED, "MANUAL_REVERT"): self._handle_manual_revert,
            # Phase D: Closure
            (State.EXECUTED, "SHIPMENT_RECEIVED"): self._handle_shipment_received,
        }
