# ExceptionGateway Audit Requirements v1.0

**Purpose:** To define the immutable, comprehensive logging schema for every single state transition within the Exception Gateway system. This fulfills the requirement for a comprehensive Audit Log, enabling "Decision Replay" for compliance, dispute resolution, and model version tracking. This is the "Nervous System" of the operational platform.

**Core Principle:** **No action, no log entry.** Every transition that affects a PO, inventory level, or spend authorization *must* result in an entry matching this schema.

---

## 1. Core Audit Schema Fields

Every audit record (row/document) must contain the following immutable fields:

| Field Name | Data Type | Description | Mandatory | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `EventID` | UUID/String | Unique identifier for this specific decision instance. | YES | Must be generated upon state entry. |
| `Timestamp` | DateTime | UTC time the *decision* was recorded/finalized. | YES | Records the moment the system reached the new state. |
| `TransactionRefID` | String | The unique ID of the original purchasing request/PO. | YES | Links the audit to the physical business transaction. |
| `SystemModelVersion` | String | The exact version of the logic that generated the initial recommendation. | YES | E.g., `CRS_v2.1.1`. Essential for reproducibility. |
| `InitiatingUser` | User ID | The user or system account that first triggered the process. | YES | Who started the request. |
| `TriggerSource` | String | The initial event that kicked off the process (e.g., `LowStockAlert`, `ManualManualReview`, `ForecastBoost`). | YES | Context for *why* the system woke up. |
| `FinalStateReached` | String | The final state in the state machine (e.g., `APPROVED`, `REJECTED`, `AUDITED`). | YES | Confirms the outcome. |

---

## 2. State-Specific Data Capture Requirements (The Payload)

The required fields change depending on which *transition* occurred. These fields must be captured and associated with the `EventID`.

### A. Data Captured on `EVALUATED` (CRS Calculation)

*   `CRS_Component_Scores`: JSON object mapping each risk factor to its score (e.g., `{"Price": 70, "LeadTime": 95, ...}`).
*   `Calculated_CRS`: The final resulting score (e.g., 75).
*   `Recommendation_State`: The target state suggested by the model (e.g., `APPROVAL_REQUIRED`).
*   `ModelRationale`: The LLM-generated explanation supporting the CRS result (Must be captured).

### B. Data Captured on `APPROVAL_REQUIRED` $\to$ `APPROVED` (Human Approval)

*   `Approver_Signatures`: JSON object mapping role to User ID and Timestamp.
*   `Approval_Overrides`: Array of any mandatory/optional overrides applied by approvers.
*   `Rationale_Comments`: Concatenated, time-ordered comments from all approvers documenting acceptance or modification of terms.

### C. Data Captured on `ESCALATED` (Hard Guardrail Trigger)

*   `Override_Condition_Met`: String identifying the exact rule triggered (e.g., "Sole-Source Supplier").
*   `Overridden_State_Attempted`: The state the CRS *would have* dictated.
*   `Escalation_Justification`: The high-level business justification for the escalation (e.g., "Regulatory Mandate").

### D. Data Captured on `EXECUTED` (System Action)

*   `ERP_Confirmation_ID`: The ID returned by the connected ERP/WMS system confirming the action.
*   `Actual_Change_Details`: Snapshot of the data written to the ERP (e.g., final PO cost, agreed volume).

---

## 3. Decision Replay Capability

The entire audit log, when filtered by `TransactionRefID` and limited by a time window, must allow a user to reconstruct the *entire decision journey*, including:
1. The initial raw inputs.
2. The model version used.
3. The calculated risk score and underlying component scores.
4. The decision path taken (which states were traversed).
5. The human accountability points (who signed off and why).