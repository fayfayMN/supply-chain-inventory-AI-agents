# ExceptionGateway Approval Matrix v1.0

**Purpose:** To formally map required human authorization gates against the calculated risk score (CRS) and specific operational triggers. This defines the 'muscles' that move the system skeleton.

**Core Principle:** Authorization is not just about a department; it is about **Impact**. The required signatories scale based on the potential impact of the decision being automated.

---

## 1. Approval Tiers (Defined by CRS & Trigger)

This matrix dictates the required signatories based on the calculated Composite Risk Score (CRS) upon reaching the `APPROVAL_REQUIRED` state.

| CRS Range | Triggering Condition | Required Approvers (Authority) | Decision Action | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **CRS < 30** | Auto-Approval (Low Risk) | None | **Auto-Approve** | System proceeds directly to `EXECUTED` (Pending system confirmation). |
| **CRS 31–60** | Standard Risk | 1. Buyer | **Buyer Approval** | Standard operational purchase. Low/Medium financial exposure. |
| **CRS 61–75** | Elevated Risk | 1. Buyer, 2. Finance Dept. | **Co-Signature Required** | Indicates potential margin or commodity pricing risk. |
| **CRS 76–90** | High Risk | 1. Buyer, 2. Finance, 3. Production Mgr. | **Three-Way Signature** | Indicates major impact on cash flow or production schedule. |
| **CRS > 90** | Extreme Risk | 1. Buyer, 2. Finance, 3. Production Mgr., 4. Executive Sourcing Council | **Executive Veto Required** | Requires the highest level of organizational buy-in. |

---

## 2. Hard-Coded Overrides (Bypassing CRS Logic)

These conditions force a transition directly to a high-level review state, regardless of the initial CRS calculation, because the risk is structural, not score-based.

| Condition | Required Approvers | State Forced To | Rationale |
| :--- | :--- | :--- | :--- |
| **Sole-Source Supplier Identified** | 1. Director Level Review | `ESCALATED` | Loss of supply continuity is a systemic risk above the calculated monetary risk. |
| **FDA/ITAR Material** | 1. Compliance Officer | `ESCALATED` | Regulatory compliance failure carries existential risk, trumping all cost/forecasting models. |
| **Contract Violation Flag** | 1. Legal Counsel | `ESCALATED` | Immediate legal review required to assess financial liability. |
| **Extreme Volatility** | 1. Global Ops Head | `ESCALATED` | When global factors (geopolitics) are noted, a senior veto is needed. |

---

## 3. Workflow Integration Map

| State Transition | Primary Trigger Source | Approval Gate Required? | Primary Reviewer(s) |
| :--- | :--- | :--- | :--- |
| `INITIATED` $\to$ `EVALUATED` | System Trigger | No | N/A |
| `EVALUATED` $\to$ `APPROVAL_REQUIRED` | CRS Calculation | Yes (Per Range) | Defined in Section 1 |
| `APPROVAL_REQUIRED` $\to$ `APPROVED` | Signature Collection | Yes (Sequential) | Defined in Section 1 |
| `APPROVAL_REQUIRED` $\to$ `ESCALATED` | Manual/System Override | Yes (Hard Code) | Defined in Section 2 |
| `APPROVED` $\to$ `EXECUTED` | ERP Confirmation | No | N/A |

---

**Conclusion:** This matrix formalizes the *Authority* behind the process. It ensures that our audit trail (next) can trace exactly *why* a decision was made—was it the model, or was it the designated expert signing off?