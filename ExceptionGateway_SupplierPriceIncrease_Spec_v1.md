# Exception Gateway Specification v1: Supplier Price Increase Detection

**Target Module:** Procurement Execution Agent $\rightarrow$ Exception Routing
**Goal:** To provide a decision support system that flags, analyzes, and recommends actions when a supplier proposes a material change (especially price, MOQ, or lead time) that deviates significantly from established operational parameters, ensuring a human expert makes the final, traceable decision.

---

## 1. Governance & Authority Matrix (The "Who Decides")

This section defines the decision-making authority and traceability requirements for every potential outcome.

**Decision Authority Tiers:**
*   **Tier 4 (Autonomous):** Low-Risk, Routine Changes. (AI can auto-approve.)
*   **Tier 3 (Recommendation Required):** Medium-Risk, Novel Combination. (AI recommends, Human Approves.)
*   **Tier 2 (Consultation Required):** High-Risk, Cross-Functional Impact. (AI escalates, Required stakeholders must review/approve.)
*   **Tier 1 (Block/Override):** Critical Failure, System Block. (AI halts workflow, Executive/Compliance mandatory override.)

**Decision Traceability Mandate:** Every final action *must* link back to the specific rule, model version, input data point, and the person/role that signed off on the decision.

## 2. System Inputs (Data Contract Definition)

The system must ingest and reconcile data from at least the following sources before running the process.

**A. Primary Transactional Data (Source of Truth: ERP/WMS)**
*   **Purchase Order (PO) History:** Original price, negotiated terms, committed MOQ, original lead time.
*   **Inventory Position:** Current On-Hand Quantity (OHQ), Safety Stock (SS) level, Days of Supply (DOS).
*   **Demand Forecast:** Most recent, confidence-scored forecast (from Forecast Agent).
*   **Material Master:** Material Lead Time variability, Criticality Rating (A/B/C).

**B. Supplier Input Data (The Trigger)**
*   **Proposal Artifact:** The document/API payload containing the change.
*   **Specific Signals:**
    *   `New_Unit_Price` vs. `Original_Unit_Price` $\rightarrow$ **Calculate Variance (%)**
    *   `New_MOQ` vs. `Original_MOQ` $\rightarrow$ **Calculate Ratio**
    *   `New_Lead_Time` vs. `Original_Lead_Time` $\rightarrow$ **Calculate Extension Days**
    *   `New_Terms`: (Net 60 vs. Net 30, etc.)

**C. Contextual Data (External Enrichment)**
*   **Commodity Index:** Current global cost index for primary materials (e.g., Resin, Steel).
*   **Logistics Data:** Current port congestion indices, major carrier spot rates.
*   **Company Policy:** Current approved supplier list, maximum allowed variance percentages (e.g., $\text{Max Price Variance} = 15\%$).

## 3. Analytical Processing Flow (The AI Logic)

This section details the sequence of automated checks.

### Step 3.1: Initial Signal Triage (Triage Layer)
*   **Rule:** Does the change breach any *Hard Constraint* defined in Company Policy (e.g., Price increase > 25% $\rightarrow$ FAIL)?
*   **Action:** If YES $\rightarrow$ Immediately escalate to Tier 1 or Tier 2 Review. If NO $\rightarrow$ proceed to Step 3.2.

### Step 3.2: Contextual Impact Assessment (Scoring Layer)
The system calculates the **Composite Risk Score (CRS)** using weights ($w_n$) derived from business criticality.

**CRS Calculation:**
$$\text{CRS} = w_1 P_{\text{Impact}} + w_2 L_{\text{Impact}} + w_3 S_{\text{Dependency}} + w_4 I_{\text{Risk}} + w_5 F_{\text{Vol}}$$

*   **$P_{\text{Impact}}$ (Price Impact):** $\frac{\text{New Price} - \text{Old Price}}{\text{Old Price}}$ (Weighted by **Margin Sensitivity**).
*   **$L_{\text{Impact}}$ (Lead Time Impact):** $\frac{\text{New LT} - \text{Old LT}}{\text{Old LT}}$ (Weighted by **Production Schedule Buffer**).
*   **$S_{\text{Dependency}}$ (Supplier Dependency):** Quantifies single-source risk (1/0 or weighted by historical performance).
*   **$I_{\text{Risk}}$ (Inventory Risk):** Calculated using the **Safety Stock Buffer** and **Forecast Confidence Score**.
*   **$F_{\text{Vol}}$ (Forecast Volatility):** Directly linked to the forecast's predicted variance.

**Threshold Mapping:**
*   If $CRS > \text{High Threshold} \rightarrow$ Tier 2/Tier 1 Escalation.
*   If $\text{Variance} \in [\text{Low Threshold}, \text{High Threshold}] \rightarrow$ Tier 3 Recommendation.
*   If $\text{Variance} < \text{Low Threshold} \rightarrow$ Tier 4 (Auto-Approve/Audit).

## 4. Human Escalation Package (The Output)

When the CRS lands in Tier 2 or below, the system must generate a structured package for the human buyer. **No raw data dumps.**

**Format:** A single, actionable dashboard/report containing:

1.  **Summary Alert:** A 3-sentence overview of the problem.
2.  **The Delta:** A clear table showing (Original Value $\rightarrow$ New Value $\rightarrow$ Impact %).
3.  **Consequence Simulation:** A short section detailing the *consequences* of choosing the main options (e.g., "If approved, Margin drops by X%; If rejected, Stockout risk increases by Y% in 6 weeks").
4.  **Structured Recommendation Options:** The matrix format previously defined.

## 5. Audit & Logging Requirements (The Guardrails)

*   **Mandatory Logging:** Log all 5 required inputs, the calculated CRS, the decision logic that triggered the escalation, the final human decision, and any manual adjustments made to the input data or final quantity/price.
*   **Audit Trigger:** Any manual override of the AI's recommended action *must* force the user to select a mandatory "Reason for Override" (e.g., "Strategic Partnership Value," "Market Prediction Miss," etc.).

---
**End of Specification Draft.**
