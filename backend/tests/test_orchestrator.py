from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app.agents.orchestrator import orchestrator_agent
from app.schemas.agent_schemas import OrchestrationRunRequest

client = TestClient(app)

def test_full_autonomous_recovery_workflow_via_api():
    pid = str(uuid4())
    cid = str(uuid4())
    payload = {
        "payment_id": pid,
        "customer_id": cid,
        "amount": 2999.00,
        "currency": "INR",
        "status": "FAILED",
        "payment_method": "CARD",
        "error_code": "network_error",
        "error_description": "Bank network timeout during authorization",
        "attempt_count": 1,
        "customer_risk_segment": "MEDIUM"
    }
    res = client.post("/agent/run", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["payment_id"] == pid
    assert data["case_id"] is not None
    assert data["final_status"] in ["COMPLETED", "ESCALATED", "BLOCKED"]
    assert "selected_action" in data
    assert "policy_result" in data
    assert "outcome" in data
    assert "timeline" in data

    # Verify timeline step sequence
    timeline_steps = [entry["step"] for entry in data["timeline"]]
    assert "START" in timeline_steps
    assert "DETECT" in timeline_steps
    assert "DIAGNOSE" in timeline_steps
    assert "PREDICT" in timeline_steps
    assert "STRATEGY" in timeline_steps
    assert "POLICY_CHECK" in timeline_steps
    assert "EXECUTE" in timeline_steps
    assert "VERIFY" in timeline_steps


def test_orchestrator_policy_block_handling():
    # Customer opted out -> Policy Engine returns BLOCK -> Orchestrator status = BLOCKED
    pid = uuid4()
    cid = uuid4()
    req = OrchestrationRunRequest(
        payment_id=pid,
        customer_id=cid,
        amount=Decimal("4999.00"),
        status="FAILED",
        customer_opted_out=True
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "BLOCKED"
    assert res.policy_result["decision"] == "BLOCK"
    assert res.outcome["recovery_status"] == "BLOCKED_BY_POLICY"


def test_orchestrator_max_retries_escalation_handling():
    # attempt_count = 3 >= max retries -> Policy Engine returns ESCALATE -> Orchestrator status = ESCALATED
    pid = uuid4()
    cid = uuid4()
    req = OrchestrationRunRequest(
        payment_id=pid,
        customer_id=cid,
        amount=Decimal("2999.00"),
        status="FAILED",
        attempt_count=3,
        contact_count=3  # Force contact cap so payment_link is also blocked
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status in ["ESCALATED", "BLOCKED"]
    assert res.outcome["amount_recovered"] == 0.00


def test_orchestrator_max_iteration_safeguard():
    # Verify iteration cap prevents infinite loops
    pid = uuid4()
    cid = uuid4()
    req = OrchestrationRunRequest(
        payment_id=pid,
        customer_id=cid,
        amount=Decimal("1500.00"),
        status="FAILED",
        max_iterations=2
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status in ["COMPLETED", "ESCALATED", "BLOCKED"]
    # Ensure iterations did not exceed max_iterations
    strategy_step_count = sum(1 for entry in res.timeline if entry["step"] == "STRATEGY")
    assert strategy_step_count <= 2
