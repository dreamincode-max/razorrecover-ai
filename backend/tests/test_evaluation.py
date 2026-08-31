import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.evaluation.evaluator import evaluation_runner
from app.evaluation.benchmark import NaiveBaselineStrategy, RazorRecoverAISystem

client = TestClient(app)

def test_evaluation_runner_empirical_calculation():
    report = evaluation_runner.run_evaluation(seed=42, count=100)
    assert "baseline_metrics" in report
    assert "razorrecover_ai_metrics" in report

    bm = report["baseline_metrics"]
    am = report["razorrecover_ai_metrics"]

    # Verify RazorRecover AI achieves ZERO policy violations
    assert am["policy_violations"] == 0

    # Verify AI system out-recovers naive baseline
    assert am["recovery_rate"] >= bm["recovery_rate"]
    assert am["recovered_revenue"] >= bm["recovered_revenue"]

    # All 9 metrics present
    for metric in [
        "detection_precision", "detection_recall", "recovery_rate", "recovered_revenue",
        "intervention_count", "false_intervention_rate", "escalation_rate",
        "policy_violations", "average_recovery_time"
    ]:
        assert metric in bm
        assert metric in am

def test_evaluation_api_endpoints():
    res = client.get("/evaluation/report")
    assert res.status_code == 200
    data = res.json()
    assert "baseline_metrics" in data
    assert "razorrecover_ai_metrics" in data
    assert data["razorrecover_ai_metrics"]["policy_violations"] == 0

    run_res = client.post("/evaluation/run?seed=42&count=50")
    assert run_res.status_code == 200
    run_data = run_res.json()
    assert run_data["held_out_case_count"] == 50
