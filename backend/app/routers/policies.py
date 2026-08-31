from fastapi import APIRouter
from app.schemas.policy_schemas import PolicyEvaluationRequest, PolicyEvaluationResponse
from app.policies.recovery_policy import policy_engine

router = APIRouter(prefix="/policy", tags=["Policies"])

@router.post("/evaluate", response_model=PolicyEvaluationResponse, summary="Evaluate Action Against Financial Policies")
def evaluate_policy(request: PolicyEvaluationRequest):
    """
    Evaluates proposed recovery agent actions against 10 deterministic financial policy rules.
    Outputs decision: ALLOW, BLOCK, APPROVAL_REQUIRED, VERIFY, or ESCALATE.
    """
    return policy_engine.evaluate(request)
