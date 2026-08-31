import logging
import httpx
from app.config import settings
from app.ai.base import AIProvider, AICompletionRequest, AICompletionResponse

logger = logging.getLogger("razorrecover.ai.openai")

class OpenAIProvider(AIProvider):
    """
    OpenAI Provider Adapter.
    Uses OpenAI Chat Completions API format:
    POST https://api.openai.com/v1/chat/completions
    """

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.model_name = settings.OPENAI_MODEL or "gpt-4o-mini"

    def _get_headers(self):
        if not self.api_key:
            raise ValueError("Missing OpenAI API Key. Set OPENAI_API_KEY in environment.")
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def _build_messages(self, request: AICompletionRequest):
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})
        return messages

    def generate_completion(self, request: AICompletionRequest) -> AICompletionResponse:
        headers = self._get_headers()
        url = "https://api.openai.com/v1/chat/completions"
        payload = {
            "model": self.model_name,
            "messages": self._build_messages(request),
            "temperature": request.temperature,
            "max_tokens": request.max_tokens
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                res = client.post(url, headers=headers, json=payload)
                res.raise_for_status()
                data = res.json()

            choice = data.get("choices", [{}])[0]
            content = choice.get("message", {}).get("content", "")
            usage = data.get("usage", {})

            return AICompletionResponse(
                content=content,
                provider_name="openai",
                model_name=self.model_name,
                raw_response=data,
                usage=usage
            )
        except Exception as e:
            logger.error(f"OpenAI request failed: {e}")
            raise RuntimeError(f"OpenAI API error: {e}")

    async def generate_completion_async(self, request: AICompletionRequest) -> AICompletionResponse:
        headers = self._get_headers()
        url = "https://api.openai.com/v1/chat/completions"
        payload = {
            "model": self.model_name,
            "messages": self._build_messages(request),
            "temperature": request.temperature,
            "max_tokens": request.max_tokens
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post(url, headers=headers, json=payload)
                res.raise_for_status()
                data = res.json()

            choice = data.get("choices", [{}])[0]
            content = choice.get("message", {}).get("content", "")
            usage = data.get("usage", {})

            return AICompletionResponse(
                content=content,
                provider_name="openai",
                model_name=self.model_name,
                raw_response=data,
                usage=usage
            )
        except Exception as e:
            logger.error(f"OpenAI async request failed: {e}")
            raise RuntimeError(f"OpenAI API error: {e}")
