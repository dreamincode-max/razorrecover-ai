from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app.agents.strategist import RecoveryStrategistAgent, strategist_agent
from app.ai.base import AIProvider, AICompletionRequest, AICompletionResponse
from app.schemas.agent_schemas import StrategyRequest

client = TestClient(app)

# Helper Mock Providers for Error Injection Tests
class MalformedAIProvider(AIProvider):
    def generate_completion(self, request: AICompletionRequest) -> AICompletionResponse:
        return AICompletionResponse(
            content="NOT VALID JSON CONTENT AT ALL {{",
            provider_name="malformed_test_provider",
            model_name="test-model"
        )
    async def generate_completion_async(self, request: AICompletionRequest) -> AICompletionResponse:
        return self.generate_completion(request)

class FailingAIProvider(AIProvider):
    def generate_completion(self, request: AICompletionRequest) -> AICompletionResponse:
        raise RuntimeError("Cloudflare / LLM service connection timeout.")
    async def generate_completion_async(self, request: AICompletionRequest) -> AICompletionResponse:
        raise RuntimeError("Cloudflare / LLM service connection timeout.")


def test_strategize_valid_decision_via_api():
    pid = str(uuid4())
    cid = str(uuid4())
    payload = {
        "payment_id": pid,
        "customer_id": cid,
        "amount": 2999.00,
        "currency": "INR",
        "diagnosis_root_cause": "network_issue",
        "diagnosis_confidence": 0.88,
        "ml_probabilities": {"retry": 0.85, "payment_link": 0.65, "reminder": 0.40, "wait": 0.20},
        "attempt_count": 1,
        "merchant_max_retries": 3,
        "policy_is_active": True
    }
    res = client.post("/agent/strategize", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["payment_id"] == pid
    assert data["action"] == "retry"
    # Verify transparent deterministic expected recovery: 2999.00 * 0.85 = 2549.15
    assert float(data["expected_recovery"]) == 2549.15
    assert data["recovery_probability_used"] == 0.85
    assert data["is_fallback"] is False
    assert data["policy_applied"] is True


def test_strategize_transparent_expected_recovery_calculation():
    # Amount = 10000.00, ML prob for payment_link = 0.70 => Expected recovery MUST equal 7000.00
    agent = RecoveryStrategistAgent()
    req = StrategyRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("10000.00"),
        diagnosis_root_cause="insufficient_funds",
        ml_probabilities={"retry": 0.10, "payment_link": 0.70, "reminder": 0.50, "wait": 0.10},
        attempt_count=3,
        merchant_max_retries=3
    )
    res = agent.strategize(req)
    assert res.action in ["payment_link", "reminder"]
    prob_used = res.recovery_probability_used
    expected = round(Decimal("10000.00") * Decimal(str(prob_used)), 2)
    assert res.expected_recovery == expected


def test_strategize_merchant_max_retries_policy_override():
    # attempt_count=3 >= max_retries=3 -> Retry action MUST be overridden/pivoted
    agent = RecoveryStrategistAgent()
    req = StrategyRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("4999.00"),
        diagnosis_root_cause="temporary_bank_issue",
        ml_probabilities={"retry": 0.90, "payment_link": 0.75, "reminder": 0.40, "wait": 0.10},
        attempt_count=3,
        merchant_max_retries=3,
        policy_is_active=True
    )
    res = agent.strategize(req)
    assert res.action != "retry"
    assert res.action == "payment_link"
    assert "retry threshold" in res.reasoning_summary.lower() or "pivoted" in res.reasoning_summary.lower()


def test_strategize_inactive_policy_enforces_stop():
    agent = RecoveryStrategistAgent()
    req = StrategyRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("1500.00"),
        policy_is_active=False
    )
    res = agent.strategize(req)
    assert res.action == "stop"
    assert res.expected_recovery == Decimal("0.00")
    assert "inactive" in res.reasoning_summary.lower()


def test_strategize_malformed_and_failing_ai_triggers_fallback():
    # Test malformed AI provider -> fallback triggers
    agent_malformed = RecoveryStrategistAgent(ai_provider=MalformedAIProvider())
    req1 = StrategyRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("5000.00"),
        ml_probabilities={"retry": 0.80, "payment_link": 0.60, "reminder": 0.30, "wait": 0.10}
    )
    res1 = agent_malformed.strategize(req1)
    assert res1.is_fallback is True
    assert res1.action == "retry"
    assert float(res1.expected_recovery) == 4000.00  # 5000 * 0.80

    # Test failing AI provider -> fallback triggers
    agent_failing = RecoveryStrategistAgent(ai_provider=FailingAIProvider())
    req2 = StrategyRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("2000.00"),
        ml_probabilities={"retry": 0.90, "payment_link": 0.70, "reminder": 0.40, "wait": 0.10}
    )
    res2 = agent_failing.strategize(req2)
    assert res2.is_fallback is True
    assert res2.action == "retry"
    assert float(res2.expected_recovery) == 1800.00  # 2000 * 0.90
