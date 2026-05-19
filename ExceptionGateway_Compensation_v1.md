# ExceptionGateway Compensation & Rollback Specification v1.0

**Purpose:** To define the mandatory fallback logic for scenarios where a transition occurs across system boundaries (e.g., API calls to ERP/WMS) but the confirmation of the action fails. This prevents the system from entering an inaccurate state (`EXECUTED` without evidence). This is the failsafe mechanism.

**Core Principle:** The system must always assume the *worst-case* failure until explicit, multi-system confirmation is received. **State changes based on external actions must use asynchronous, callback-driven confirmation.**

---

## 1. Revised State Machine Flow (Incorporating Compensation)

The primary change impacts the transition from `APPROVED` $\to$ `EXECUTED`.

**Old Path:** `APPROVED` $\xrightarrow{\text{API Call}} `EXECUTED`
**New Path:** `APPROVED` $\xrightarrow{\text{API Call}} `PENDING_ERP_CONFIRMATION` $\xrightarrow{\text{Webhook/Callback}} `EXECUTED`

### New State: PENDING_ERP_CONFIRMATION
When the PO is sent, the state moves here. The system **stops** active processing and waits for an external signal (a webhook or polling result).

### New State: ROLLBACK_INITIATED
This state is entered only if the confirmation fails or times out.

**The Full, Revised Transition Chain:**

*   `APPROVED` $\xrightarrow{\text{API Call}} `PENDING_ERP_CONFIRMATION`
*   `PENDING_ERP_CONFIRMATION` $\xrightarrow{\text{ERP Webhook: SUCCESS}}$ `EXECUTED`
*   `PENDING_ERP_CONFIRMATION` $\xrightarrow{\text{ERP Webhook: FAILURE}}$ `ROLLBACK_INITIATED`
*   `ROLLBACK_INITIATED` $\xrightarrow{\text{System Action}}$ `APPROVED` (The state reverts, and the transaction is logged as `FAILED_AUTO_REVERT`).

---

## 2. Compensation Logic Details (The Rollback Rules)

This section defines the specific actions that must happen when entering the `ROLLBACK_INITIATED` state.

### A. Primary Compensation (PO Write Failure)
*   **Trigger:** ERP API returns timeout/connection error/partial success.
*   **Action 1 (System):** Immediately issue a rollback API call to the ERP to void any pending draft records created by our system.
*   **Action 2 (State):** Force the state transition back to `APPROVED` (but log it as `REQUIRES_RE_ATTEMPT`).
*   **Audit Logging:** Crucially, the audit record must log the attempt failure, the compensation action taken, and the reason (e.g., "ERP Timeout on PO XYZ123").

### B. Secondary Compensation (Data Inconsistency)
*   **Trigger:** The ERP accepts the PO, but the confirmation webhook payload shows a critical mismatch (e.g., *our system* sent $100, but the ERP accepted $10).
*   **Action 1 (System):** Do *not* transition to `EXECUTED`. Instead, transition to `APPROVAL_REQUIRED` (but flag it as **MANUAL CORRECTION NEEDED**).
*   **Action 2 (Human):** Force the system to notify the Finance/Buyer roles with a detailed discrepancy report, overriding the CRS.

---

## 3. Summary of Impact

By adding these two states (`PENDING_ERP_CONFIRMATION` and `ROLLBACK_INITIATED`), we move from a *Linear Process* to a **Transactional Saga Pattern**. The system is now resilient to external service failures, which is a massive leap in enterprise reliability.

**Next Steps:**
The logic is now robustly specified. The next step is to refactor the `system_core/state_machine.py` to incorporate this new state logic, making the simulation test more accurate. This completes the full cycle from concept to a resilient, documented, and testable design.