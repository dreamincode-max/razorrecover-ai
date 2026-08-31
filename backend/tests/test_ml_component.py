import os
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.ml.features import prepare_feature_dict, create_feature_pipeline
from app.ml.train import train_recovery_model, MODEL_FILEPATH
from app.ml.predictor import predictor_service

client = TestClient(app)

def test_feature_pipeline_preparation():
    payload = {
        "amount": 4999.00,
        "historical_success_rate": 0.90,
        "error_code": "network_error"
    }
    feat_dict = prepare_feature_dict(payload, intervention_type="retry")
    assert feat_dict["payment_amount"] == 4999.00
    assert feat_dict["customer_success_rate"] == 0.90
    assert feat_dict["failure_reason"] == "network_error"
    assert feat_dict["intervention_type"] == "retry"

def test_model_training_and_empirical_metrics():
    metrics = train_recovery_model()
    assert os.path.exists(MODEL_FILEPATH)
    assert "accuracy" in metrics
    assert "precision" in metrics
    assert "recall" in metrics
    assert "roc_auc" in metrics
    assert "confusion_matrix" in metrics
    assert metrics["accuracy"] >= 0.55
    assert metrics["roc_auc"] >= 0.55
    assert len(metrics["confusion_matrix"]) == 2

def test_predictor_service_predictions():
    payload = {
        "payment_amount": 2999.00,
        "customer_success_rate": 0.85,
        "failure_reason": "network_error"
    }
    interventions = ["retry", "payment_link", "reminder", "wait"]
    res = predictor_service.predict_intervention_probabilities(payload, interventions)

    assert "probabilities" in res
    assert "recommended_intervention" in res
    assert res["recommended_intervention"] in interventions

    # Check probabilities exist for all 4 interventions
    for interv in interventions:
        assert interv in res["probabilities"]
        assert 0.0 <= res["probabilities"][interv] <= 1.0

def test_missing_value_handling():
    # Empty payload to verify robust default imputation
    empty_payload = {}
    res = predictor_service.predict_intervention_probabilities(empty_payload)
    assert res["recommended_intervention"] in ["retry", "payment_link", "reminder", "wait"]
    assert len(res["probabilities"]) == 4

def test_post_ml_predict_api_endpoint():
    payload = {
        "payment_amount": 9999.00,
        "customer_success_rate": 0.92,
        "previous_failures": 0,
        "failure_reason": "timeout",
        "candidate_interventions": ["retry", "payment_link", "reminder", "wait"]
    }
    res = client.post("/ml/predict", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "probabilities" in data
    assert "recommended_intervention" in data
    assert "highest_probability" in data
    assert data["recommended_intervention"] in ["retry", "payment_link", "reminder", "wait"]
