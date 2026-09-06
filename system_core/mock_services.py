# system_core/mock_services.py
# Mock service layer — placeholder implementations for external systems
# (APIs, databases, ML models) so the state machine can be tested on logic flow
# independent of runtime dependencies.


class AuditLogger:
    """Mocks writing immutable audit records to an external audit database."""

    def log_event(self, event_data: dict):
        print("--- MOCK AUDIT LOGGING ---")
        print(f"Successfully logged event: {event_data['EventID']} for {event_data['TransactionRefID']}")
        print("-------------------------")


class ApprovalGate:
    """Mocks validating signatures against the Approval Matrix."""

    def __init__(self, approval_matrix_ref: str):
        self.matrix = approval_matrix_ref

    def check_approval(self, required_roles: list, signatures_provided: dict) -> bool:
        """Returns True if all required roles have provided a signature."""
        print(f"--- MOCK GATE CHECK ({self.matrix}) ---")
        if len(signatures_provided) >= len(required_roles):
            print("Approval Gate Passed: All required roles signed off.")
            return True
        print(f"Approval Gate Failed: Missing signatures for roles: {required_roles}")
        return False


class CRS_Engine:
    """Mocks the Composite Risk Score calculation engine."""

    def __init__(self):
        print("CRS Engine initialized. Ready to process raw data.")

    def calculate(self, context_data: dict) -> dict:
        """Returns a structured, normalized score and rationale."""
        print("--- MOCK CRS ENGINE RUNNING ---")
        simulated_score = 55  # lands in APPROVAL_REQUIRED range (31-60)

        result = {
            "crs_score": simulated_score,
            "rationale": (
                "Moderate increases in Lead Time and stable but non-optimal "
                "Price indexing drive the score."
            ),
            "component_scores": {
                "PriceRisk": 65,
                "LeadTimeRisk": 80,
                "SupplierDependency": 75,
                "InventoryExposure": 40,
                "ForecastVolatility": 15,
            },
        }
        print(f"CRS Calculation Complete. Score: {result['crs_score']}. Rationale: {result['rationale']}")
        return result
