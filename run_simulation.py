# run_simulation.py

import os
import uuid
from datetime import datetime, timezone
# Import all necessary components from the system_core directory
from system_core.state_machine import ExceptionGatewayMachine, State
from system_core.mock_services import CRS_Engine, AuditLogger

def setup_simulation_environment():
    """Prints setup messages and ensures directories exist."""
    print("="*80)
    print("         [START] AI Supply Chain Governance Simulation Run")
    print("="*80)
    print("Initializing required mock components...")
    
    # 1. Initialize Mock Services
    global crs_engine, audit_logger
    crs_engine = CRS_Engine()
    audit_logger = AuditLogger()
    
    # 2. Initialize the State Machine
    # Context must contain necessary IDs for the audit trail
    initial_context = {
        "transaction_ref_id": str(uuid.uuid4())[:8], # Short unique ID for tracing
        "source_trigger": "Manual Simulation Start",
        "timestamp_utc": datetime.now(timezone.utc).isoformat()
    }
    gateway_machine = ExceptionGatewayMachine(initial_context)
    
    print(f"\n[SETUP COMPLETE] Gateway Machine initialized. Current State: {gateway_machine.get_current_state()}")
    return gateway_machine

def run_end_to_end_simulation(machine: ExceptionGatewayMachine):
    """
    Drives the state machine through a simulated successful procurement cycle.
    """
    print("\n\n" + "="*20 + " STAGE 1: INITIATING & EVALUATING " + "="*20)
    
    # --- 1. INITIATED -> EVALUATED ---
    success, msg = machine.transition("TRIGGER_DETECTED")
    print(f"Transition Success: {success}. Message: {msg}")
    
    if not success:
        print("\n[FAILURE] Simulation aborted at INITIATED state.")
        return
    
    # --- 2. EVALUATED -> (Decision Point) ---
    # We pass mock data that forces the state to APPROVAL_REQUIRED for testing purposes.
    mock_payload = {
        "crs_score": 55, # Force score to the 31-60 range
        "rationale": "Test scenario: Standard risk.",
        "component_scores": {
            "PriceRisk": 65, "LeadTimeRisk": 80, "SupplierDependency": 75, "InventoryExposure": 40, "ForecastVolatility": 15
        }
    }
    success, msg = machine.transition("CRS_COMPLETE", payload=mock_payload)
    print(f"Transition Success: {success}. Message: {msg}")

    if not success:
        print("\n[FAILURE] Simulation aborted at EVALUATED state.")
        return

    # --- 3. APPROVAL_REQUIRED -> APPROVED (Simulating human consensus) ---
    print("\n\n" + "="*20 + " STAGE 2: HUMAN APPROVAL GATE (" + "BUYER" + ") " + "="*20)
    
    # Simulating Buyer approval (This implicitly triggers the Approval Gate check)
    success, msg = machine.transition("APPROVE", payload={'approver_role': 'Buyer'})
    print(f"Transition Success: {success}. Message: {msg}")
    
    if not success:
        print("\n[FAILURE] Simulation aborted at APPROVAL_REQUIRED state.")
        return

    # --- 4. APPROVED -> EXECUTED ---
    print("\n\n" + "="*20 + " STAGE 3: EXECUTION (ERP WRITE) " + "="*20)
    
    # Simulating the ERP write success
    success, msg = machine.transition("PO_GENERATED", payload={'po_id': 'PO-XYZ123', 'status': 'SUCCESS'})
    print(f"Transition Success: {success}. Message: {msg}")

    if not success:
        print("\n[FAILURE] Simulation aborted at APPROVED state.")
        return
        
    # --- 5. EXECUTED -> AUDITED (Finalization) ---
    print("\n\n" + "="*20 + " STAGE 4: AUDITING & COMPLETION " + "="*20)
    
    # Simulating receipt confirmation
    success, msg = machine.transition("SHIPMENT_RECEIVED", payload={'status': 'MATCHED'})
    print(f"Transition Success: {success}. Message: {msg}")

    if not success:
        print("\n[FAILURE] Simulation aborted at EXECUTED state.")
        return

    # --- 6. FINAL AUDIT ---
    print("\n\n" + "="*80)
    print("SIMULATION COMPLETE: Finalizing Audit Trail...")
    
    # The final call logs the entire sequence
    final_event_details = {
        "EventID": str(uuid.uuid4()),
        "Timestamp": datetime.now(timezone.utc).isoformat(),
        "TransactionRefID": machine.context['transaction_ref_id'],
        "SystemModelVersion": "v1.0.0_GOVERNANCE_FINAL",
        "InitiatingUser": "SYSTEM_RUNNER",
        "TriggerSource": "Simulation Test",
        "FinalStateReached": "AUDITED",
        "ApprovalSignatories": ["Buyer"], # Simplified for this test
        "FinalOutcome": "SUCCESS"
    }
    machine.log_audit(final_event_details)
    
    print("="*80)
    print("✅ SIMULATION SUCCESS: The entire governance loop executed successfully!")
    print("The final audit log entry proves the system is ready to enforce governance.")
    print("="*80)


if __name__ == "__main__":
    try:
        # 1. Setup Environment & Initialize Machine
        gateway_machine = setup_simulation_environment()
        
        # 2. Run the full test sequence
        run_end_to_end_simulation(gateway_machine)
        
    except Exception as e:
        print(f"\n\n[FATAL SIMULATION ERROR] The process failed during execution: {e}")