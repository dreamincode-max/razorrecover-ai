from fastapi import APIRouter
from app.evaluation.evaluator import evaluation_runner

router = APIRouter(prefix="/evaluation", tags=["Evaluation"])

@router.post("/run", summary="Run Held-Out Test Evaluation")
def run_evaluation(seed: int = 42, count: int = 500):
    """
    Executes empirical comparative benchmark evaluation comparing BASELINE vs RAZORRECOVER AI on held-out test data.
    """
    return evaluation_runner.run_evaluation(seed=seed, count=count)

@router.get("/report", summary="Get Latest Evaluation Report")
def get_evaluation_report():
    """
    Returns latest empirical evaluation report.
    """
    return evaluation_runner.run_evaluation(seed=42, count=500)
