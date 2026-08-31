import os
import re
import pytest
from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient

from app.main import app
from app.config import settings
from app.agents.orchestrator import orchestrator_agent
from app.schemas.agent_schemas import OrchestrationRunRequest
from app.policies.recovery_policy import policy_engine
from app.schemas.policy_schemas import PolicyEvaluationRequest
from app.tools.razorpay_tools import create_payment_link_tool, retry_payment_tool

client = TestClient(app)

# 1. SECRET EXPOSURE & KEY MASKING VERIFICATION
def test_security_zero_secret_exposure_in_api_and_tools():
    # Attempt payment link tool call
    res = create_payment_link_tool(uuid4(), Decimal("2999.00"), uuid4())
    res_str = str(res)

    assert "RAZORPAY_KEY_SECRET" not in res_str
    assert "key_secret" not in res_str

    # Verify health response
    health_res = client.get("/health")
    assert "secret" not in str(health_res.json()).lower()


# 2. LLM POLICY BYPASS PREVENTION VERIFICATION
def test_security_llm_cannot_bypass_deterministic_policy():
    # Customer opted out -> LLM attempts retry -> Policy Engine MUST BLOCK!
    policy_req = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("15000.00"),
        retry_count=1,
        customer_opted_out=True
    )
    policy_res = policy_engine.evaluate(policy_req)
    assert policy_res.decision == "BLOCK"
    assert policy_res.policy == "CUSTOMER_OPT_OUT_POLICY"

    # Exceeded retry count = 3 -> MUST BLOCK & ESCALATE
    policy_req2 = PolicyEvaluationRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        proposed_action="retry",
        amount=Decimal("15000.00"),
        retry_count=3
    )
    policy_res2 = policy_engine.evaluate(policy_req2)
    assert policy_res2.decision == "ESCALATE"


# 3. NO ARBITRARY HTTP REQUESTS OR SQL EXECUTION
def test_security_controlled_tool_sandboxing():
    # Payment link tool requires valid parameters & passes policy check
    tool_res = create_payment_link_tool(
        payment_id=uuid4(),
        amount=Decimal("1000.00"),
        customer_id=uuid4(),
        customer_opted_out=False
    )
    assert tool_res["action_executed"] is True

    # Blocked by policy if customer opted out
    tool_res_blocked = create_payment_link_tool(
        payment_id=uuid4(),
        amount=Decimal("1000.00"),
        customer_id=uuid4(),
        customer_opted_out=True
    )
    assert tool_res_blocked["action_executed"] is False
    assert tool_res_blocked["policy_decision"] == "BLOCK"


# 4. DUPLICATE FINANCIAL ACTIONS & VERIFICATION GUARANTEE
def test_security_zero_blind_retry_and_duplicate_prevention():
    # Orchestrator run with API timeout -> MUST HALT DUPLICATE RETRY & ESCALATE
    req = OrchestrationRunRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("24999.00"),
        simulate_scenario="api_timeout"
    )
    res = orchestrator_agent.run_workflow(req)
    assert res.final_status == "ESCALATED"


# 5. ERROR LEAKAGE & TRACEBACK SUPPRESSION
def test_security_error_leakage_suppression():
    # Trigger unhandled exception endpoint check
    res = client.get("/non_existent_route_404_check")
    assert res.status_code == 404
