import logging
import httpx
from app.config import settings
from app.ai.base import AIProvider, AICompletionRequest, AICompletionResponse

logger = logging.getLogger("razorrecover.ai.cloudflare")

class CloudflareWorkersAIProvider(AIProvider):
    """
    Cloudflare Workers AI Provider Adapter.
    Uses official Cloudflare Workers AI REST API v4 format:
    POST https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model_name}
    """

    def __init__(self):
        self.account_id = settings.CLOUDFLARE_ACCOUNT_ID
        self.api_token = settings.CLOUDFLARE_API_TOKEN
        self.model_name = settings.CLOUDFLARE_MODEL or "@cf/meta/llama-3.1-8b-instruct"

    def _get_url_and_headers(self):
        if not self.account_id or not self.api_token:
            raise ValueError(
                "Missing Cloudflare Workers AI credentials. "
                "Set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN in environment."
            )
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{self.model_name}"
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        return url, headers

    def _build_messages(self, request: AICompletionRequest):
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})
        return messages

    def generate_completion(self, request: AICompletionRequest) -> AICompletionResponse:
        url, headers = self._get_url_and_headers()
        messages = self._build_messages(request)
        payload = {
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                res = client.post(url, headers=headers, json=payload)
                res.raise_for_status()
                data = res.json()

            result = data.get("result", {})
            response_text = result.get("response", "")

            return AICompletionResponse(
                content=response_text,
                provider_name="cloudflare",
                model_name=self.model_name,
                raw_response=data,
                usage={}
            )
        except Exception as e:
            logger.error(f"Cloudflare Workers AI request failed: {e}")
            raise RuntimeError(f"Cloudflare Workers AI error: {e}")

    async def generate_completion_async(self, request: AICompletionRequest) -> AICompletionResponse:
        url, headers = self._get_url_and_headers()
        messages = self._build_messages(request)
        payload = {
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post(url, headers=headers, json=payload)
                res.raise_for_status()
                data = res.json()

            result = data.get("result", {})
            response_text = result.get("response", "")

            return AICompletionResponse(
                content=response_text,
                provider_name="cloudflare",
                model_name=self.model_name,
                raw_response=data,
                usage={}
            )
        except Exception as e:
            logger.error(f"Cloudflare Workers AI async request failed: {e}")
            raise RuntimeError(f"Cloudflare Workers AI error: {e}")
