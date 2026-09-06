# app.py
# Streamlit console for the AI Supply-Chain Governance ExceptionGateway.
# Drives system_core/state_machine.py interactively — trigger, score (CRS),
# approve/reject, execute, and watch the Saga-pattern compensation/rollback.
#
# Run locally:  streamlit run app.py
# Deploy free:  push to GitHub, then share.streamlit.io -> New app -> app.py

import uuid
from datetime import datetime, timezone

import streamlit as st

from system_core.state_machine import ExceptionGatewayMachine, State
from system_core.mock_services import CRS_Engine

# --------------------------------------------------------------------------
# Page config + light styling
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Supply-Chain Governance Gateway",
    page_icon="🚦",
    layout="wide",
)

# Human-readable meaning + colour for each state
STATE_META = {
    "INITIATED": ("New exception opened, not yet evaluated.", "#64748b"),
    "EVALUATED": ("Trigger detected; ready for risk scoring.", "#0891b2"),
    "APPROVAL_REQUIRED": ("Risk moderate/high — needs human sign-off.", "#d97706"),
    "ESCALATED": ("Risk critical (CRS > 90) — Executive Council only.", "#dc2626"),
    "APPROVED": ("Cleared to generate a purchase order.", "#16a34a"),
    "REJECTED": ("Declined. Terminal state.", "#dc2626"),
    "PENDING_ERP_CONFIRMATION": ("PO sent to ERP — awaiting webhook.", "#7c3aed"),
    "EXECUTED": ("ERP confirmed the order.", "#16a34a"),
    "ROLLBACK_INITIATED": ("ERP failed — Saga compensation running.", "#ea580c"),
    "AUDITED": ("Cycle closed and logged immutably. Terminal state.", "#0f172a"),
}

# Friendly labels for the raw event names
EVENT_LABELS = {
    "TRIGGER_DETECTED": "▶ Detect trigger",
    "CRS_COMPLETE": "🧮 Run risk scoring (CRS)",
    "APPROVE": "✅ Approve",
    "REJECT": "⛔ Reject",
    "PO_GENERATED": "📄 Generate purchase order",
    "ERP_WEBHOOK_SUCCESS": "🔗 ERP confirms (success)",
    "ERP_WEBHOOK_FAILURE": "💥 ERP fails (trigger rollback)",
    "MANUAL_REVERT": "↩ Run compensation (revert)",
    "SHIPMENT_RECEIVED": "📦 Shipment received → audit",
}


# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
def new_machine() -> ExceptionGatewayMachine:
    ctx = {
        "transaction_ref_id": str(uuid.uuid4())[:8],
        "source_trigger": "Streamlit console",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    return ExceptionGatewayMachine(ctx)


def reset_state() -> None:
    st.session_state.machine = new_machine()
    st.session_state.history = []      # list of (state_after, event, message)
    st.session_state.audit = []        # list of audit record dicts


if "machine" not in st.session_state:
    reset_state()

machine: ExceptionGatewayMachine = st.session_state.machine


def do_transition(event: str, payload: dict | None = None) -> None:
    """Fire an event on the machine and record the outcome."""
    ok, msg = machine.transition(event, payload=payload)
    st.session_state.history.append((machine.get_current_state().name, event, msg))
    if ok:
        st.toast(msg, icon="✅")
    else:
        st.toast(msg, icon="⚠️")


def write_audit(outcome: str, final_state: str) -> None:
    record = {
        "EventID": str(uuid.uuid4())[:8],
        "Timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "TransactionRefID": machine.context.get("transaction_ref_id", "N/A"),
        "SystemModelVersion": "v1.0.0_GOVERNANCE",
        "FinalStateReached": final_state,
        "ApprovalSignatories": machine.context.get("approvers", []),
        "FinalOutcome": outcome,
    }
    st.session_state.audit.append(record)
    machine.log_audit(record)


# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("🚦 Governance Gateway")
    st.caption(
        "Interactive demo of the ExceptionGateway state machine — the "
        "control layer that governs autonomous procurement decisions."
    )
    st.divider()
    st.subheader("Transaction")
    st.code(machine.context.get("transaction_ref_id", "—"), language=None)
    if st.button("🔄 New transaction / reset", use_container_width=True):
        reset_state()
        st.rerun()
    st.divider()
    with st.expander("How the flow works"):
        st.markdown(
            "1. **Detect** a trigger (e.g. supplier price spike)\n"
            "2. **Score** the Composite Risk Score (CRS 0–100)\n"
            "3. **Route** by risk: auto-approve ≤30, buyer 31–60, "
            "multi-level 61–90, escalate >90\n"
            "4. **Approve / reject**\n"
            "5. **Execute** → PO → ERP confirmation\n"
            "6. **Compensate** (Saga rollback) if ERP fails\n"
            "7. **Audit** immutably on close"
        )

# --------------------------------------------------------------------------
# Header + current-state banner
# --------------------------------------------------------------------------
st.title("AI Supply-Chain Governance Console")

state_name = machine.get_current_state().name
meaning, colour = STATE_META.get(state_name, ("", "#334155"))

st.markdown(
    f"""
    <div style="padding:16px 20px;border-radius:12px;background:{colour};
                color:white;margin-bottom:4px;">
        <div style="font-size:0.8rem;opacity:0.85;letter-spacing:0.08em;">
            CURRENT STATE</div>
        <div style="font-size:1.7rem;font-weight:700;">{state_name}</div>
        <div style="font-size:0.95rem;opacity:0.95;">{meaning}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

col_actions, col_view = st.columns([1, 1.2], gap="large")

# --------------------------------------------------------------------------
# Left column: contextual actions for the available events
# --------------------------------------------------------------------------
with col_actions:
    st.subheader("Next actions")
    events = machine.available_events()

    if not events:
        st.success(f"**{state_name}** is a terminal state — the cycle is complete.")
        if state_name in ("AUDITED", "REJECTED") and not st.session_state.audit:
            outcome = "SUCCESS" if state_name == "AUDITED" else "REJECTED"
            write_audit(outcome, state_name)

    for event in events:
        label = EVENT_LABELS.get(event, event)

        # Events that need extra input get their own little form block
        if event == "CRS_COMPLETE":
            with st.container(border=True):
                st.markdown(f"**{label}**")
                use_engine = st.checkbox(
                    "Use mock CRS Engine (auto-fills a score of 55)", value=False
                )
                if use_engine:
                    result = CRS_Engine().calculate(machine.context)
                    crs = result["crs_score"]
                    rationale = result["rationale"]
                    components = result["component_scores"]
                    st.info(f"Engine returned CRS **{crs}** — {rationale}")
                else:
                    crs = st.slider("Composite Risk Score (CRS)", 0, 100, 55)
                    rationale = st.text_input(
                        "Rationale", "Manual scenario entered from console."
                    )
                    components = {}
                bucket = (
                    "Auto-approve" if crs <= 30
                    else "Buyer approval" if crs <= 60
                    else "Multi-level approval" if crs <= 90
                    else "Executive escalation"
                )
                st.caption(f"Routing: **{bucket}**")
                if st.button(label, key=f"btn_{event}", type="primary",
                             use_container_width=True):
                    do_transition(event, {
                        "crs_score": crs,
                        "rationale": rationale,
                        "component_scores": components,
                    })
                    st.rerun()

        elif event == "APPROVE":
            with st.container(border=True):
                role = st.selectbox(
                    "Approver role",
                    ["Buyer", "Procurement Manager", "Director", "Executive Council"],
                    key="approver_role",
                )
                if st.button(label, key=f"btn_{event}", type="primary",
                             use_container_width=True):
                    do_transition(event, {"approver_role": role})
                    st.rerun()

        elif event == "REJECT":
            with st.container(border=True):
                reason = st.text_input("Rejection reason", "Budget not justified",
                                       key="reject_reason")
                if st.button(label, key=f"btn_{event}", use_container_width=True):
                    do_transition(event, {"approver_role": "Reviewer", "reason": reason})
                    st.rerun()

        elif event == "PO_GENERATED":
            if st.button(label, key=f"btn_{event}", type="primary",
                         use_container_width=True):
                do_transition(event, {"po_id": f"PO-{uuid.uuid4().hex[:6].upper()}"})
                st.rerun()

        elif event == "ERP_WEBHOOK_FAILURE":
            if st.button(label, key=f"btn_{event}", use_container_width=True):
                do_transition(event, {"reason": "Connection timeout"})
                st.rerun()

        else:
            # TRIGGER_DETECTED, ERP_WEBHOOK_SUCCESS, MANUAL_REVERT, SHIPMENT_RECEIVED
            primary = event in ("ERP_WEBHOOK_SUCCESS", "SHIPMENT_RECEIVED",
                                 "TRIGGER_DETECTED")
            if st.button(label, key=f"btn_{event}", type="primary" if primary else "secondary",
                         use_container_width=True):
                payload = {"status": "MATCHED"} if "ERP" in event or "SHIPMENT" in event else {}
                do_transition(event, payload)
                st.rerun()

# --------------------------------------------------------------------------
# Right column: lifecycle diagram, context, history, audit
# --------------------------------------------------------------------------
with col_view:
    st.subheader("Lifecycle")
    # Highlight the current node in a Graphviz DOT diagram (rendered client-side)
    edges = """
        INITIATED -> EVALUATED
        EVALUATED -> APPROVAL_REQUIRED
        EVALUATED -> APPROVED
        EVALUATED -> ESCALATED
        APPROVAL_REQUIRED -> APPROVED
        APPROVAL_REQUIRED -> REJECTED
        ESCALATED -> APPROVED
        ESCALATED -> REJECTED
        APPROVED -> PENDING_ERP_CONFIRMATION
        PENDING_ERP_CONFIRMATION -> EXECUTED
        PENDING_ERP_CONFIRMATION -> ROLLBACK_INITIATED
        ROLLBACK_INITIATED -> APPROVED
        EXECUTED -> AUDITED
    """
    node_lines = []
    for name in STATE_META:
        if name == state_name:
            node_lines.append(
                f'{name} [style="filled",fillcolor="#2563eb",fontcolor="white",'
                f'penwidth=2,color="#1e3a8a"]'
            )
        else:
            node_lines.append(f'{name} [style="filled",fillcolor="#e2e8f0"]')
    dot = (
        "digraph G {\n rankdir=TB;\n node [shape=box,style=rounded,"
        'fontname="Helvetica",fontsize=10];\n'
        + "\n".join(node_lines) + "\n" + edges + "\n}"
    )
    st.graphviz_chart(dot, use_container_width=True)

    tab_ctx, tab_hist, tab_audit = st.tabs(["Context", "Event log", "Audit trail"])

    with tab_ctx:
        st.json(machine.context)

    with tab_hist:
        if not st.session_state.history:
            st.caption("No events yet — start by detecting a trigger.")
        else:
            for i, (state_after, event, msg) in enumerate(st.session_state.history, 1):
                st.markdown(f"**{i}. {event}** → `{state_after}`  \n{msg}")

    with tab_audit:
        if not st.session_state.audit:
            st.caption("Audit records are written when the cycle reaches a "
                       "terminal state (AUDITED or REJECTED).")
        else:
            for rec in st.session_state.audit:
                st.json(rec)

st.divider()
st.caption(
    "Demo of the governance / control layer. Mock services stand in for live "
    "ERP/WMS APIs and the ML risk engine. Core logic: `system_core/state_machine.py`."
)
