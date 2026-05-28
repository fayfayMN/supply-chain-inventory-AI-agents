# 🚀 AI Procurement & Inventory Intelligence Platform: Executive Overview

**Project Vision:** To evolve the Buyer/Purchasing function from a reactive, manual bottleneck into a **Predictive, Autonomous, and Governed Operational Intelligence Hub.**

---
<img width="814" height="937" alt="image" src="https://github.com/user-attachments/assets/258d3c6b-34ef-49ef-bfa5-bad84203de08" />

<img width="1111" height="578" alt="image" src="https://github.com/user-attachments/assets/bb758c76-c457-4c07-a80d-3df24b7e7d1b" />




## 🎯 The Core Problem Solved
Traditional procurement relies on historical averages, manual data juggling, and subjective judgment. This leads to:
*   **Sub-optimization:** Overstocking safety stock (costly) or understocking critical items (revenue loss).
*   **Latency:** Slow, manual PO approvals bottlenecking production.
*   **Blind Spots:** Inability to predict risks from external factors (weather, tariffs, geopolitical events).

**The Solution:** An AI-driven Operating System that automates monitoring, flags risk, proposes optimized actions, and manages the required governance gates.

---

## 🧠 Architectural Decomposition (The Four Pillars)

We have structured the solution into four interdependent layers to ensure enterprise-grade reliability:

1.  **AI Layer (Prediction):**
    *   **Focus:** Moving beyond simple trending. Uses ML (Prophet, XGBoost) on internal (Sales, BOM, Lead Time) and external (Weather, Inflation, etc.) data streams.
    *   **Output Example:** Instead of "Forecast = 12,000 units," the output is a **Probabilistic Range** with clear Risk Scoring (Stockout Risk: 32%, Overstock Risk: 14%).
2.  **Governance Layer (Control):**
    *   **Mechanism:** The `ExceptionGateway_StateMachine_v1.md` enforces the flow.
    *   **Function:** It determines the next step based on the calculated risk score (CRS).
    *   **Key Enhancement:** It introduces **Compensation Logic** (the Saga Pattern). If the ERP call fails, it automatically attempts to roll back any partial changes and reverts to a safe, known state (`APPROVED`).
3.  **Authorization Layer (Approval):**
    *   **Mechanism:** The `ExceptionGateway_ApprovalMatrix_v1.md`.
    *   **Function:** Defines clear escalation paths based on **Impact** (e.g., if CRS > 75, it requires Executive Council sign-off). This prevents unreviewed, high-impact spending.
4.  **Audit Layer (Accountability):**
    *   **Mechanism:** `ExceptionGateway_AuditRequirements_v1.md`.
    *   **Function:** Ensures every single action is logged immutably. If an auditor asks, the system can recreate the entire history: what was the score, who approved it, and what model version was running at the time.

---

## 🛠️ The Development & Handoff Toolkit

The entire system is encapsulated in a set of runnable, version-controlled files.

*   **Code Base:** The core logic resides in `system_core/`.
*   **Execution:** The `run_simulation_v2.py` script acts as the "Golden Path Test" to prove the system works end-to-end.
*   **Deployment Script:** `upload_project.sh` is the final script to commit this architecture to GitHub.

**Next Steps for Implementation:**
1.  Implement the Python service calls.
2.  Replace Mocks: Connect the services to live APIs (ERP/WMS).
3.  Deploy the final, integrated system.

---
**END OF DOCUMENTATION**
