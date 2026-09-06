# run_simulation_v2.py
#!/usr/bin/env python
# This script demonstrates the full End-to-End Governance Loop, including compensation logic.

import uuid
from datetime import datetime, timezone

# --- Imports (These must be available in the same directory) ---
from system_core.state_machine import ExceptionGatewayMachine, State
from system_core.mock_services import CRS_Engine, AuditLogger

def setup_simulation_environment():
    """Sets up mock components and the central machine for testing."""
    print("="*80)
    print("     [ START] AI Supply Chain Governance Simulation v2.0 (Compensation Test)")
    print("="*80)
    
    global crs_engine, audit_logger
    crs_engine = CRS_Engine()
    audit_logger = AuditLogger()
    
    initial_context = {
        "transaction_ref_id": str(uuid.uuid4())[:8],
        "source_trigger": "Manual Simulation Start",
        "timestamp_utc": datetime.now(timezone.utc).isoformat()
    }
    gateway_machine = ExceptionGatewayMachine(initial_context)
    
    print(f"\n[SETUP SUCCESS] Gateway Machine initialized. Current State: {gateway_machine.get_current_state()}")
    return gateway_machine

def simulate_successful_flow(machine: ExceptionGatewayMachine):
    """Simulates the ideal path: Trigger -> Evaluate -> Approve -> Execute -> Audit."""
    print("\n\n" + "="*20 + " STAGE 1: SUCCESS PATH (Green Path) " + "="*20)
    
    # 1. INITIATED -> EVALUATED
    print("\n--- STEP 1: Triggering ---")
    success, msg = machine.transition("TRIGGER_DETECTED")
    print(f"Result: Success={success}, Message={msg}")
    
    # 2. EVALUATED -> APPROVAL_REQUIRED (Forced via Mock Data)
    print("\n--- STEP 2: Evaluation & Approval ---")
    mock_payload = {
        "crs_score": 55, # Forces APPROVAL_REQUIRED (31-60)
        "rationale": "Test scenario: Standard risk.",
        "component_scores": {
            "PriceRisk": 65, "LeadTimeRisk": 80, "SupplierDependency": 75, "InventoryExposure": 40, "ForecastVolatility": 15
        }
    }
    success, msg = machine.transition("CRS_COMPLETE", payload=mock_payload)
    print(f"Result: Success={success}, Message={msg}")
    
    # 3. APPROVAL_REQUIRED -> APPROVED
    print("\n--- STEP 3: Human Approval ---")
    success, msg = machine.transition("APPROVE", payload={'approver_role': 'Buyer'})
    print(f"Result: Success={success}, Message={msg}")

    # 4. APPROVED -> PENDING_ERP_CONFIRMATION
    print("\n--- STEP 4: Preparing to Execute ---")
    success, msg = machine.transition("PO_GENERATED", payload={'po_id': 'PO-XYZ123', 'status': 'SUCCESS'})
    print(f"Result: Success={success}, Message={msg}")

    # 5. PENDING_ERP_CONFIRMATION -> EXECUTED (Success)
    print("\n--- STEP 5: ERP Confirmation (Success) ---")
    success, msg = machine.transition("ERP_WEBHOOK_SUCCESS", payload={'status': 'MATCHED'})
    print(f"Result: Success={success}, Message={msg}")
    
    # 6. EXECUTED -> AUDITED
    print("\n--- STEP 6: Final Audit ---")
    success, msg = machine.transition("SHIPMENT_RECEIVED", payload={'status': 'MATCHED'})
    print(f"Result: Success={success}, Message={msg}")
    
    # FINAL AUDIT LOG
    final_event_details = {
        "EventID": str(uuid.uuid4()),
        "Timestamp": datetime.now(timezone.utc).isoformat(),
        "TransactionRefID": machine.context['transaction_ref_id'],
        "SystemModelVersion": "v1.0.0_GOVERNANCE_FINAL",
        "InitiatingUser": "SYSTEM_RUNNER",
        "TriggerSource": "Simulation Test",
        "FinalStateReached": "AUDITED",
        "ApprovalSignatories": ["Buyer"],
        "FinalOutcome": "SUCCESS"
    }
    machine.log_audit(final_event_details)


def simulate_compensation_failure(machine: ExceptionGatewayMachine):
    """Simulates the worst-case scenario: PO failure during execution."""
    print("\n\n" + "="*20 + " STAGE 1: FAILURE PATH (Compensation Test) " + "="*20)
    
    # Set the machine back to APPROVED to simulate starting the fail test
    machine.state = State.APPROVED
    machine.context['transaction_ref_id'] = str(uuid.uuid4())[:8]
    
    # 1. APPROVED -> PENDING_ERP_CONFIRMATION
    print("\n--- STEP 1: Triggering Simulation of Failure ---")
    machine.transition("PO_GENERATED", payload={'po_id': 'PO-FAIL456', 'status': 'SUCCESS'})
    
    # 2. PENDING_ERP_CONFIRMATION -> ROLLBACK_INITIATED (The FAILURE)
    print("\n--- STEP 2: Simulated ERP Failure Event ---")
    success, msg = machine.transition("ERP_WEBHOOK_FAILURE", payload={'reason': 'Connection Timeout'})
    print(f"Result: Success={success}, Message={msg}")
    
    # 3. ROLLBACK_INITIATED -> APPROVED (Compensation)
    print("\n--- STEP 3: Executing Compensation (The Safety Net) ---")
    # This simulates the system calling the ERP API to void the draft PO
    success, msg = machine.transition("MANUAL_REVERT")
    print(f"Result: Success={success}, Message={msg}")
    
    # 4. Final Audit Log
    final_event_details = {
        "EventID": str(uuid.uuid4()),
        "Timestamp": datetime.now(timezone.utc).isoformat(),
        "TransactionRefID": machine.context['transaction_ref_id'],
        "SystemModelVersion": "v1.0.0_GOVERNANCE_FINAL",
        "InitiatingUser": "SYSTEM_RUNNER",
        "TriggerSource": "Simulation Test (Failure Test)",
        "FinalStateReached": "APPROVED",
        "ApprovalSignatories": ["System_Compensator"],
        "FinalOutcome": "ROLLED_BACK"
    }
    machine.log_audit(final_event_details)

if __name__ == "__main__":
    try:
        # === 1. TEST THE SUCCESS PATH ===
        machine_success = setup_simulation_environment()
        simulate_successful_flow(machine_success)

        print("\n\n" + "="*20 + " STAGE 1 COMPLETE: SUCCESS PATH TESTED " + "="*20)
        
        # --- Wait for user confirmation before running the failure test ---
        input("\n\nPress ENTER to run the Compensation Failure Test (Critical Test)...\n")
        
        # === 2. TEST THE COMPENSATION PATH ===
        machine_fail = setup_simulation_environment()
        simulate_compensation_failure(machine_fail)

    except Exception as e:
        print(f"\n\n[CRITICAL SIMULATION FAILURE] The test crashed: {e}")

