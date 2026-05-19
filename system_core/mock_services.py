# system_core/mock_services.py

## MOCK SERVICES LAYER

These classes provide placeholder functionality for external systems (APIs, databases, complex models) so that the State Machine can be tested purely on its logic flow, decoupling it from runtime errors.

### 1. MockAuditLogger
class AuditLogger:
    """Mocks writing immutable audit records."""
    def log_event(self, event_data: dict):
        print("--- MOCK AUDIT LOGGING ---")
        print(f"Successfully logged event: {event_data['EventID']} for {event_data['TransactionRefID']}")
        print("-------------------------")
        # In production: calls Write/Commit to Audit Database.

### 2. MockApprovalGate
class ApprovalGate:
    """Mocks validating signatures against the Approval Matrix."""
    def __init__(self, approval_matrix_ref: str):
        self.matrix = approval_matrix_ref
        
    def check_approval(self, required_roles: list, signatures_provided: dict) -> bool:
        """Checks if all required roles have provided a signature/approval."""
        print(f"--- MOCK GATE CHECK ({self.matrix}) ---")
        # Simplified check: assume success if the right number of roles are present.
        if len(signatures_provided) >= len(required_roles):
            print("✅ Approval Gate Passed: All required roles signed off.")
            return True
        print(f"❌ Approval Gate Failed: Missing signatures for roles: {required_roles}")
        return False

### 3. MockCRS_Engine
class CRS_Engine:
    """Mocks the complex calculation, returning a structured, normalized score and rationale."""
    def __init__(self):
        print("CRS Engine initialized. Ready to process raw data.")
        
    def calculate(self, context_data: dict) -> dict:
        """
        Input: Context containing raw data snippets.
        Output: A dictionary containing the normalized score and rationale.
        """
        print("--- MOCK CRS ENGINE RUNNING ---")
        # Placeholder logic to simulate a run that lands in the 'Approval Required' zone for testing.
        simulated_score = 55 # Intentionally setting it in the 31-60 range
        
        result = {
            "crs_score": simulated_score,
            "rationale": "The score was determined by moderate increases in Lead Time and stable, but non-optimal, Price indexing.",
            "component_scores": {
                "PriceRisk": 65,
                "LeadTimeRisk": 80,
                "SupplierDependency": 75,
                "InventoryExposure": 40,
                "ForecastVolatility": 15
            }
        }
        print(f"CRS Calculation Complete. Score: {result['crs_score']}. Rationale: {result['rationale']}")
        return result