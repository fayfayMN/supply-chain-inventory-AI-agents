# ExceptionGateway State Machine Specification v1.0

**Purpose:** To define the immutable sequence of states and transitions for any purchasing decision, ensuring all actions are traceable, auditable, and adhere to defined escalation paths. This artifact serves as the single source of truth for the system's operational physics.

**Goal:** To move from conceptual design to executable workflow definition.

---

## 1. Core Components Overview

This machine is composed of interacting components:
1.  **Sensor Input:** The CRS Engine's output (The Signal).
2.  **Controller:** The current State Machine logic (The Skeleton).
3.  **Gatekeepers:** The Approval Matrix (The Muscles).
4.  **Recorder:** The Audit Requirements (The Nervous System).

---

## 2. Defined States (The Nodes)

The system can exist in one, and only one, of the following defined states:

1.  **INITIATED:** The process is triggered (e.g., by an alert). *Initial State.*
2.  **EVALUATED:** The AI has completed its analysis and calculated the Composite Risk Score (CRS).
3.  **APPROVAL_REQUIRED:** The CRS falls into a range requiring human review.
4.  **ESCALATED:** The process has bypassed standard review due to hard-coded risk conditions (e.g., sole-source, regulatory breach).
5.  **APPROVED:** All required human authorities have signed off on the proposed action.
6.  **REJECTED:** A human stakeholder has vetoed the recommendation, requiring a documented manual rework path.
7.  **EXECUTED:** The physical action has been successfully recorded in the destination ERP/WMS system (The Action).
8.  **AUDITED:** The process is fully closed, and all transactional data has been committed to the immutable audit log. *Final State.*

---

## 3. State Transitions (The Edges)

Transitions are triggered by an **Event**, which must satisfy **Governing Rules** at the time of transition.

### Phase A: Discovery & Scoring (The Input Path)

| From State | Triggering Event | Governing Rule(s) | To State | Action Dependency |
| :--- | :--- | :--- | :--- | :--- |
| `INITIATED` | System Trigger | N/A | `EVALUATED` | Log initial trigger (`TriggerSource` in Audit Log). |
| `EVALUATED` | CRS Calculation Complete | **CRS < 30** | `EXECUTED` | *Auto-Approve Path*. Skip manual gates. |
| `EVALUATED` | CRS Calculation Complete | **CRS 31–60** | `APPROVAL_REQUIRED` | Check Approval Matrix $\to$ Buyer Level. |
| `EVALUATED` | CRS Calculation Complete | **CRS 61–90** | `APPROVAL_REQUIRED` | Check Approval Matrix $\to$ Multi-level Check. |
| `EVALUATED` | CRS Calculation Complete | **CRS > 90 OR Hard Override Triggered** | `ESCALATED` | Bypass standard review path. |
| `EVALUATED` | System Check | **Regulatory/Sole-Source Flag Set** | `ESCALATED` | Overrides all CRS scoring. |

### Phase B: Governance (Human Interaction)

| From State | Triggering Event | Governing Rule(s) | To State | Action Dependency |
| :--- | :--- | :--- | :--- | :--- |
| `APPROVAL_REQUIRED` | All required signatures collected | Validation against Approval Matrix | `APPROVED` | Marks the record as approved pending execution. |
| `APPROVAL_REQUIRED` / `ESCALATED` | Any required signatory denies | Documented Rationale required | `REJECTED` | Halts forward progress. |
| `ESCALATED` | Senior Body Sign-off | Validation against Hard-Coded Overrides | `APPROVED` | Final executive acceptance. |

### Phase C: Closure (Execution & Logging)

| From State | Triggering Event | Governing Rule(s) | To State | Action Dependency |
| :--- | :--- | :--- | :--- | :--- |
| `APPROVED` | ERP Confirmation | System confirms PO ID written | `EXECUTED` | Must use the ERP API hook. |
| `EXECUTED` | Supplier Confirmation/Delivery Receipt | Physical status confirmation | `AUDITED` | Marks the entire cycle as closed and auditable. |
| `REJECTED` | Manual Rework Submission | New Plan accepted by Buyer | `INITIATED` | Allows the process to loop back for a fresh cycle evaluation. |

---

## 4. Next Steps: From Specification to Implementation

This document now locks down the **Behavior** of the system. The next logical steps are:

1.  **Code Implementation:** Translate the state transitions into executable code (e.g., a Python State Pattern implementation, referencing `crs_engine_v2.py`).
2.  **Integration Points:** Define the precise API contract for interaction with the external ERP/WMS (the `EXECUTED` $\to$ `AUDITED` step).

**This completes the high-level architectural design.** The next phase must be building the technical plumbing to make this logic run.