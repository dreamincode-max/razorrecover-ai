from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_successful_payment_no_case_created():
    payload = {
        "payment_id": str(uuid4()),
        "customer_id": str(uuid4()),
        "amount": 2499.00,
        "currency": "INR",
        "status": "SUCCESS",
        "days_overdue": 0
    }
    res = client.post("/agent/detect", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert float(data["amount_at_risk"]) == 0.0
    assert data["risk_score"] == 0.0
    assert data["priority"] == "low"
    assert data["case_created"] is False
    assert data["case_id"] is None

def test_failed_payment_case_created():
    pid = str(uuid4())
    cid = str(uuid4())
    payload = {
        "payment_id": pid,
        "customer_id": cid,
        "amount": 4999.00,
        "currency": "INR",
        "status": "FAILED",
        "error_code": "network_error",
        "payment_method": "CARD",
        "days_overdue": 0
    }
    res = client.post("/agent/detect", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["payment_id"] == pid
    assert float(data["amount_at_risk"]) == 4999.00
    assert data["risk_type"] == "payment_failure"
    assert data["risk_score"] > 0.0
    assert data["case_created"] is True
    assert data["case_id"] is not None

def test_duplicate_case_detection():
    pid = str(uuid4())
    cid = str(uuid4())
    payload = {
        "payment_id": pid,
        "customer_id": cid,
        "amount": 1999.00,
        "status": "FAILED",
        "error_code": "timeout"
    }

    # 1st call creates case
    res1 = client.post("/agent/detect", json=payload)
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["case_created"] is True
    first_case_id = data1["case_id"]

    # 2nd call with same payment_id returns duplicate detection
    res2 = client.post("/agent/detect", json=payload)
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["case_created"] is False
    assert data2["case_id"] == first_case_id
    assert "Duplicate case" in data2["message"]

def test_invalid_zero_or_negative_amount_validation():
    # Test zero amount -> 422 validation error
    payload_zero = {
        "payment_id": str(uuid4()),
        "customer_id": str(uuid4()),
        "amount": 0.00,
        "status": "FAILED"
    }
    res_zero = client.post("/agent/detect", json=payload_zero)
    assert res_zero.status_code == 422

    # Test negative amount -> 422 validation error
    payload_neg = {
        "payment_id": str(uuid4()),
        "customer_id": str(uuid4()),
        "amount": -500.00,
        "status": "FAILED"
    }
    res_neg = client.post("/agent/detect", json=payload_neg)
    assert res_neg.status_code == 422

def test_high_risk_cases_classification():
    # Test overdue subscription failure with high-risk segment customer
    payload = {
        "payment_id": str(uuid4()),
        "customer_id": str(uuid4()),
        "subscription_id": str(uuid4()),
        "amount": 9999.00,
        "status": "FAILED",
        "error_code": "insufficient_funds",
        "days_overdue": 10,
        "customer_risk_segment": "HIGH"
    }
    res = client.post("/agent/detect", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["risk_type"] in ["subscription_failure", "overdue_receivable"]
    assert data["risk_score"] >= 0.80
    assert data["priority"] in ["high", "critical"]
    assert data["case_created"] is True
