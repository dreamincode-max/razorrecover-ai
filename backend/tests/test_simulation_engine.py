from decimal import Decimal
from fastapi.testclient import TestClient
from app.main import app
from app.services.simulation_service import simulation_engine
from app.schemas.simulation_schemas import SimulationRunRequest

client = TestClient(app)

def test_simulation_run_api_endpoint():
    payload = {
        "case_count": 1000,
        "random_seed": 42
    }
    res = client.post("/simulation/run", json=payload)
    assert res.status_code == 200
    data = res.json()

    # Mandatory Simulation Labels
    assert data["is_simulation"] is True
    assert data["simulation_tag"] == "SIMULATION"

    # All required metrics present
    assert data["cases_detected"] == 1000
    assert data["total_transactions"] >= 1000
    assert float(data["revenue_at_risk"]) > 0.0
    assert data["actions_planned"] > 0
    assert data["actions_executed"] > 0
    assert float(data["recovered_revenue"]) > 0.0
    assert data["failed_actions"] >= 0
    assert data["escalations"] >= 0
    assert data["policy_blocks"] >= 0
    assert 0.0 <= data["recovery_rate"] <= 1.0
    assert "SIMULATION" in data["summary_message"]


def test_simulation_deterministic_seed_reproducibility():
    req1 = SimulationRunRequest(case_count=500, random_seed=42)
    res1 = simulation_engine.run_simulation(req1)

    req2 = SimulationRunRequest(case_count=500, random_seed=42)
    res2 = simulation_engine.run_simulation(req2)

    # Verify identical reproducibility with seed=42
    assert res1.total_transactions == res2.total_transactions
    assert res1.revenue_at_risk == res2.revenue_at_risk
    assert res1.recovered_revenue == res2.recovered_revenue
    assert res1.actions_executed == res2.actions_executed
    assert res1.policy_blocks == res2.policy_blocks
    assert res1.recovery_rate == res2.recovery_rate


def test_simulation_reset_api_endpoint():
    res = client.post("/simulation/reset")
    assert res.status_code == 200
    data = res.json()
    assert data["is_simulation"] is True
    assert data["status"] == "RESET_SUCCESS"
    assert "reset" in data["message"].lower()
