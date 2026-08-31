from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
from app.agents.diagnostician import RevenueDiagnosticianAgent, diagnostician_agent
from app.ai.base import AIProvider, AICompletionRequest, AICompletionResponse
from app.schemas.agent_schemas import DiagnosisRequest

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


def test_diagnose_valid_ai_output_via_api():
    pid = str(uuid4())
    cid = str(uuid4())
    payload = {
        "payment_id": pid,
        "customer_id": cid,
        "amount": 2999.00,
        "error_code": "network_error",
        "error_description": "Bank network connection dropped during authorization",
        "payment_method": "CARD",
        "attempt_count": 1
    }
    res = client.post("/agent/diagnose", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["payment_id"] == pid
    assert data["customer_id"] == cid
    assert "root_cause" in data
    assert data["confidence"] > 0.0
    assert len(data["candidate_interventions"]) > 0
    assert data["is_fallback"] is False


def test_diagnose_malformed_ai_output_triggers_fallback():
    agent = RevenueDiagnosticianAgent(ai_provider=MalformedAIProvider())
    req = DiagnosisRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("4999.00"),
        error_code="insufficient_funds",
        attempt_count=1
    )
    res = agent.diagnose(req)
    assert res.is_fallback is True
    assert res.provider_used == "rule_based_fallback"
    assert res.root_cause == "insufficient_funds"
    assert res.confidence == 0.85
    assert len(res.candidate_interventions) > 0


def test_diagnose_ai_unavailable_triggers_fallback():
    agent = RevenueDiagnosticianAgent(ai_provider=FailingAIProvider())
    req = DiagnosisRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("9999.00"),
        error_code="temporary_bank_issue",
        attempt_count=1
    )
    res = agent.diagnose(req)
    assert res.is_fallback is True
    assert res.provider_used == "rule_based_fallback"
    assert res.root_cause == "temporary_bank_issue"
    assert res.confidence == 0.85


def test_diagnose_low_confidence_and_unknown_cause_handling():
    agent = RevenueDiagnosticianAgent(ai_provider=FailingAIProvider())
    req = DiagnosisRequest(
        payment_id=uuid4(),
        customer_id=uuid4(),
        amount=Decimal("1500.00"),
        error_code="unclassified_custom_err_code",
        attempt_count=1
    )
    res = agent.diagnose(req)
    assert res.is_fallback is True
    assert res.root_cause == "unknown"
    assert res.confidence == 0.50
    assert "LOG_FOR_MANUAL_REVIEW" in res.candidate_interventions
