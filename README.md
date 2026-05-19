# 🤖 AI Procurement & Inventory Intelligence Platform

## 🎯 Project Overview: From Reactive Buyer to Predictive Strategist

This project aims to transform the traditional, manual Buyer/Purchasing Agent role into a **Proactive, Data-Driven Operational Strategist**. We are not building a simple forecasting tool; we are building an **AI Decision Operating System** for Procurement Risk Management.

**The Core Goal:** To maximize efficiency, minimize risk, and improve forecasting accuracy by automating monitoring, correlation, and exception handling, while keeping human authority over final decisioning.

---

## 🏗️ The Architectural Layers (The 4 Pillars)

The system is decomposed into four interacting, mandatory layers:

1.  **AI Layer (Prediction):** Uses ML/AI (Forecasting, NLP) to generate intelligence (e.g., predicting demand spikes, analyzing contract risk).
2.  **Workflow Layer (Coordination):** Manages the sequence of actions and decision points (The Skeleton).
3.  **Governance Layer (Control):** Enforces the business rules defining *when* human intervention is required (The Muscles).
4.  **Audit Layer (Accountability):** Creates an immutable, auditable record of every single decision, ensuring perfect traceability (The Nervous System).

---

## 🛠️ Core Technical Components & Artifacts

The system's logic is modularized into the following files:

| Artifact | Location | Purpose | Maturity Level |
| :--- | :--- | :--- | :--- |
| **State Machine** | `system_core/state_machine.py` | The central controller defining all legal states and allowed transitions. | **Implemented** |
| **Mock Services** | `system_core/mock_services.py` | Stubs for external dependencies (CRS Engine, Approvals, Logging). | **Implemented** |
| **CRS Engine** | *(Concept)* | The mathematical core that outputs a normalized risk score (0-100). | **Defined** |
| **Approval Matrix** | `ExceptionGateway_ApprovalMatrix_v1.md` | Maps CRS scores and triggers to required human roles/approvals. | **Documented** |
| **Audit Requirements** | `ExceptionGateway_AuditRequirements_v1.md` | Defines the exact, mandatory fields to log for regulatory compliance. | **Documented** |
| **Workflow State Machine** | `ExceptionGateway_StateMachine_v1.md` | The formal blueprint defining the process sequence. | **Documented** |
| **Simulation Test** | `run_simulation.py` | The executable test harness demonstrating the full E2E flow. | **Written** |

---

## 🧪 How to Run & Test the Governance Logic (The Proof of Concept)

This test proves the **governance layer** works, even if the live data or APIs are unavailable.

**Prerequisites:** Ensure all files listed above are present in the workspace.
**Execution:** Run the script:
`python run_simulation.py`

**Expected Outcome:** The script should successfully traverse from `INITIATED` $\to$ `EVALUATED` $\to$ `APPROVAL_REQUIRED` $\to$ `APPROVED` $\to$ `EXECUTED` $\to$ `AUDITED`, logging an audit event at each major step, proving the process resilience.

---

## 🚀 Next Steps for Full Production Readiness

1.  **Data Integration:** Connect the `CRS_Engine` to real, clean time-series data (e.g., using the M5 or Rossmann datasets).
2.  **API Integration:** Replace the mocks in `system_core/state_machine.py` with actual calls to SAP/Oracle/NetSuite APIs for the `EXECUTED` state.
3.  **Deployment:** Containerize the service using Docker/Kubernetes, exposing the state machine logic via a secure API endpoint.