from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app.agents.orchestrator import orchestrator_agent
from app.schemas.agent_schemas import OrchestrationRunRequest

client = TestClient(app)

def test_scenario1_action_succeeds():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("2999.00"),
        status="FAILED",
        attempt_count=1
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "COMPLETED"
    assert res.outcome["recovery_status"] == "RECOVERED"
    assert float(res.outcome["amount_recovered"]) == 2999.00


def test_scenario2_action_fails():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("2999.00"),
        status="FAILED",
        simulate_scenario="action_failure"
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status in ["ESCALATED", "FAILED", "BLOCKED"]


def test_scenario3_api_timeout_halts_blind_retry():
    # CRITICAL: If a payment action times out: DO NOT blindly retry -> query state -> STOP duplicate action -> ESCALATE
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("4999.00"),
        status="FAILED",
        simulate_scenario="api_timeout"
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "ESCALATED"
    assert res.outcome["blind_retry_prevented"] is True
    assert res.outcome["stop_duplicate_action"] is True

    # Verify timeline logged query & duplicate prevention step
    timeline_steps = [entry["step"] for entry in res.timeline]
    assert "STOP_DUPLICATE_ACTION" in timeline_steps


def test_scenario4_uncertain_payment_state_halts_duplicate():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("3500.00"),
        status="FAILED",
        simulate_scenario="uncertain_state"
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "ESCALATED"
    assert res.outcome["stop_duplicate_action"] is True


def test_scenario5_payment_already_succeeded_stops_immediately():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("1999.00"),
        status="SUCCESS",
        simulate_scenario="already_succeeded"
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "COMPLETED"
    assert res.outcome["recovery_status"] == "RECOVERED"


def test_scenario6_duplicate_retry_requested_blocked_by_policy():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("2999.00"),
        status="FAILED",
        attempt_count=1,
        contact_count=3  # Contact cap forces block on payment_link
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status in ["COMPLETED", "BLOCKED", "ESCALATED"]


def test_scenario7_retry_limit_reached_escalates():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("2999.00"),
        status="FAILED",
        attempt_count=3,  # Max retries = 2
        contact_count=3
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status in ["ESCALATED", "BLOCKED"]


def test_scenario8_db_unavailable_graceful_fallback():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("2999.00"),
        status="FAILED",
        simulate_scenario="db_unavailable"
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "COMPLETED"
    assert res.outcome["recovery_status"] == "RECOVERED"


def test_scenario9_ai_unavailable_graceful_rule_fallback():
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("2999.00"),
        status="FAILED",
        simulate_scenario="ai_unavailable"
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "COMPLETED"
    
    # Check diagnosis step indicates is_fallback = True
    diag_entries = [e for e in res.timeline if e["step"] == "DIAGNOSE"]
    assert len(diag_entries) > 0
    assert diag_entries[0]["details"]["is_fallback"] is True


def test_simulate_failure_demo_api_endpoint():
    scenarios = ["api_timeout", "uncertain_state", "already_succeeded", "db_unavailable", "ai_unavailable"]
    for sc in scenarios:
        payload = {
            "scenario": sc,
            "amount": 2999.00
        }
        res = client.post("/agent/simulate-failure", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["scenario_tested"] == sc
        assert data["handled_safely"] is True
        assert data["blind_retry_prevented"] is True
