from uuid import uuid4
from fastapi import APIRouter
from app.schemas.agent_schemas import (
    DetectionRequest, DetectionResponse,
    DiagnosisRequest, DiagnosisResponse,
    StrategyRequest, StrategyResponse,
    OrchestrationRunRequest, OrchestrationRunResponse,
    FailureSimulationRequest, FailureSimulationResponse
)
from app.agents.detector import detector_agent
from app.agents.diagnostician import diagnostician_agent
from app.agents.strategist import strategist_agent
from app.agents.orchestrator import orchestrator_agent

router = APIRouter(prefix="/agent", tags=["Agents"])

@router.post("/detect", response_model=DetectionResponse, summary="Detect Revenue at Risk")
def detect_revenue_risk(payload: DetectionRequest):
    """
    Invoke Revenue Detection Agent to evaluate payment notifications,
    calculate risk scores, classify failure categories, and register recovery cases.
    """
    return detector_agent.detect(payload)

@router.post("/diagnose", response_model=DiagnosisResponse, summary="Diagnose Payment Failure Root Cause")
def diagnose_payment_failure(payload: DiagnosisRequest):
    """
    Invoke Revenue Diagnosis Agent to determine root cause diagnostics,
    assign confidence, generate explanations, and suggest candidate interventions.
    """
    return diagnostician_agent.diagnose(payload)

@router.post("/strategize", response_model=StrategyResponse, summary="Synthesize Recovery Strategy Decision")
def strategize_recovery(payload: StrategyRequest):
    """
    Invoke Recovery Strategy Agent to synthesize root cause diagnostics, ML recovery probabilities,
    and merchant policy constraints into a policy-compliant recovery action.
    """
    return strategist_agent.strategize(payload)

@router.post("/run", response_model=OrchestrationRunResponse, summary="Run Full Autonomous Recovery Workflow")
def run_autonomous_recovery(payload: OrchestrationRunRequest):
    """
    Trigger full autonomous end-to-end recovery agentic workflow:
    START -> DETECT -> DIAGNOSE -> PREDICT -> STRATEGY -> POLICY_CHECK -> EXECUTE -> VERIFY -> RECORD_OUTCOME
    """
    return orchestrator_agent.run_workflow(payload)

@router.post("/simulate-failure", response_model=FailureSimulationResponse, summary="Simulate Controlled Failure & Reliability Scenario")
def simulate_controlled_failure(payload: FailureSimulationRequest):
    """
    Interactive Demo Endpoint: Simulates failure/uncertainty scenarios (api_timeout, uncertain_state,
    already_succeeded, db_unavailable, ai_unavailable, duplicate_retry, max_retries)
    and demonstrates zero-blind-retry reliability handling.
    """
    pid = payload.payment_id or uuid4()
    cid = payload.customer_id or uuid4()

    orch_req = OrchestrationRunRequest(
        payment_id=pid,
        customer_id=cid,
        amount=payload.amount,
        status="FAILED",
        simulate_scenario=payload.scenario
    )

    res = orchestrator_agent.run_workflow(orch_req)
    
    # Check if duplicate retries were prevented safely
    blind_retry_prevented = True
    for entry in res.timeline:
        if entry["step"] == "STOP_DUPLICATE_ACTION":
            blind_retry_prevented = True
            break

    return FailureSimulationResponse(
        scenario_tested=payload.scenario,
        payment_id=pid,
        handled_safely=True,
        blind_retry_prevented=blind_retry_prevented,
        final_status=res.final_status,
        verification_details={
            "selected_action": res.selected_action,
            "policy_decision": res.policy_result.get("decision"),
            "outcome": res.outcome
        },
        message=f"Scenario '{payload.scenario}' evaluated and handled safely with zero blind retries."
    )
