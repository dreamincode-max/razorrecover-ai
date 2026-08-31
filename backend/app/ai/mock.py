import json
import logging
from app.ai.base import AIProvider, AICompletionRequest, AICompletionResponse

logger = logging.getLogger("razorrecover.ai.mock")

class MockAIProvider(AIProvider):
    """
    Mock AI Provider.
    Provides deterministic, synthetic LLM completions for local development & testing
    without requiring external API credentials.
    """

    def generate_completion(self, request: AICompletionRequest) -> AICompletionResponse:
        content = self._produce_mock_content(request)
        return AICompletionResponse(
            content=content,
            provider_name="mock",
            model_name="mock-llama-3-8b",
            raw_response={"mock": True, "status": "success"},
            usage={"prompt_tokens": 50, "completion_tokens": 120, "total_tokens": 170}
        )

    async def generate_completion_async(self, request: AICompletionRequest) -> AICompletionResponse:
        return self.generate_completion(request)

    def _produce_mock_content(self, request: AICompletionRequest) -> str:
        prompt_lower = request.prompt.lower()
        system_lower = (request.system_prompt or "").lower()
        combined_text = f"{system_lower} {prompt_lower}"

        if request.response_format_json or "json" in combined_text:
            if "strategic dunning ai" in system_lower or "strategy" in combined_text or "strategize" in combined_text:
                return json.dumps({
                    "action": "retry",
                    "confidence": 0.88,
                    "reasoning_summary": "Selected retry strategy based on high ML recovery probability and transient diagnostic."
                })
            elif "diagnostic ai" in system_lower or "diagnos" in combined_text:
                return json.dumps({
                    "root_cause": "network_issue",
                    "confidence": 0.88,
                    "explanation": "Transient card network timeout occurred during bank authorization step.",
                    "candidate_interventions": ["SCHEDULE_SMART_RETRY", "VERIFY_PAYMENT_GATEWAY_HEALTH"]
                })
            elif "communication" in combined_text or "template" in combined_text:
                return json.dumps({
                    "channel": "WHATSAPP",
                    "message_body": "Hi Rohan, your payment for Pro Plan experienced a temporary bank timeout. Click here to re-attempt securely: https://rzp.io/i/test",
                    "discount_applied": False,
                    "urgency": "NORMAL"
                })
            else:
                return json.dumps({
                    "root_cause": "temporary_bank_issue",
                    "action": "retry",
                    "confidence": 0.90,
                    "reasoning_summary": "Mock LLM analysis completed successfully."
                })
        
        return "Mock LLM Response: Analyzed risk factors and recommended proceeding with standard automated retry strategy."
