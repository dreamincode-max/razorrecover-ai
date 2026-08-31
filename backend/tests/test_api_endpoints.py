import pytest
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_get_health():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["service"] == "razorrecover-backend"

def test_get_dashboard_summary():
    res = client.get("/dashboard/summary")
    assert res.status_code == 200
    data = res.json()
    assert "total_amount_at_risk" in data or "total_revenue_at_risk" in data
    assert "total_cases" in data

def test_get_cases_list():
    res = client.get("/cases")
    assert res.status_code == 200
    data = res.json()
    assert "items" in data
    assert "total_count" in data or "total" in data

def test_get_cases_list_with_status_filter():
    res = client.get("/cases?status=OPEN&risk_type=payment_failure")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data["items"], list)

def test_get_case_by_id_success_and_not_found():
    # Get cases to fetch a valid ID
    cases_res = client.get("/cases")
    items = cases_res.json()["items"]
    if items:
        valid_id = items[0].get("id") or items[0].get("case_id") or items[0].get("payment_id")
        if valid_id:
            res = client.get(f"/cases/{valid_id}")
            assert res.status_code in [200, 404]

    # Random non-existent UUID -> 404
    fake_id = str(uuid4())
    res_404 = client.get(f"/cases/{fake_id}")
    assert res_404.status_code == 404

def test_get_audit_logs_for_case_success_and_not_found():
    cases_res = client.get("/cases")
    items = cases_res.json()["items"]
    if items:
        valid_id = items[0].get("id") or items[0].get("case_id") or items[0].get("payment_id")
        if valid_id:
            res = client.get(f"/audit/{valid_id}")
            assert res.status_code in [200, 404]
            if res.status_code == 200:
                data = res.json()
                assert isinstance(data, (list, dict))

    fake_id = str(uuid4())
    res_404 = client.get(f"/audit/{fake_id}")
    assert res_404.status_code == 404

def test_get_analytics():
    res = client.get("/analytics")
    assert res.status_code == 200
    data = res.json()
    assert "total_cases" in data
    assert "recovered_cases" in data or "recovery_by_intervention" in data

def test_post_simulation_run_and_validation():
    # Test valid run
    payload = {"case_count": 150, "random_seed": 42}
    res = client.post("/simulation/run", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["is_simulation"] is True
    assert data["simulation_tag"] == "SIMULATION"
    assert data["cases_detected"] == 150

    # Test validation error (case_count out of range < 1)
    invalid_payload = {"case_count": 0}
    res_422 = client.post("/simulation/run", json=invalid_payload)
    assert res_422.status_code == 422

def test_post_simulation_reset():
    res = client.post("/simulation/reset")
    assert res.status_code == 200
    data = res.json()
    assert data["is_simulation"] is True
    assert data["status"] == "RESET_SUCCESS"
