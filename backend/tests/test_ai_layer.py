import pytest
from app.ai.base import AICompletionRequest, AICompletionResponse
from app.ai.mock import MockAIProvider
from app.ai.cloudflare import CloudflareWorkersAIProvider
from app.ai.openai import OpenAIProvider
from app.ai.xai import XAIProvider
from app.ai.factory import get_ai_provider

def test_mock_ai_provider_sync_completion():
    provider = MockAIProvider()
    req = AICompletionRequest(
        prompt="Analyze failure diagnostic root_cause",
        response_format_json=True
    )
    res = provider.generate_completion(req)
    assert res.provider_name == "mock"
    assert res.content is not None
    data = res.parse_json()
    assert "root_cause" in data
    assert "confidence" in data

@pytest.mark.anyio
async def test_mock_ai_provider_async_completion():
    provider = MockAIProvider()
    req = AICompletionRequest(
        prompt="Generate WHATSAPP communication template",
        response_format_json=True
    )
    res = await provider.generate_completion_async(req)
    assert res.provider_name == "mock"
    data = res.parse_json()
    assert "channel" in data
    assert data["channel"] == "WHATSAPP"

def test_parse_json_markdown_fences_and_malformed_text():
    # Valid markdown code block
    fenced_response = AICompletionResponse(
        content="```json\n{\"status\": \"ok\", \"score\": 0.95}\n```",
        provider_name="mock",
        model_name="mock"
    )
    parsed = fenced_response.parse_json()
    assert parsed["status"] == "ok"
    assert parsed["score"] == 0.95

    # Malformed non-JSON text -> raises ValueError safely
    malformed_response = AICompletionResponse(
        content="Sorry, I cannot produce JSON right now due to internal system overload.",
        provider_name="mock",
        model_name="mock"
    )
    with pytest.raises(ValueError, match="Malformed AI JSON response"):
        malformed_response.parse_json()

def test_ai_provider_factory_instantiation():
    # Mock
    p_mock = get_ai_provider("mock")
    assert isinstance(p_mock, MockAIProvider)

    # Cloudflare
    p_cf = get_ai_provider("cloudflare")
    assert isinstance(p_cf, CloudflareWorkersAIProvider)

    # OpenAI
    p_oai = get_ai_provider("openai")
    assert isinstance(p_oai, OpenAIProvider)

    # xAI
    p_xai = get_ai_provider("xai")
    assert isinstance(p_xai, XAIProvider)

    # Unknown -> fallback to Mock
    p_unknown = get_ai_provider("unknown_vendor")
    assert isinstance(p_unknown, MockAIProvider)
