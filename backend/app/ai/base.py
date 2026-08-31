import json
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("razorrecover.ai.base")

class AICompletionRequest(BaseModel):
    prompt: str = Field(description="User prompt text")
    system_prompt: Optional[str] = Field(default=None, description="System instructions / persona")
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1000, ge=1, le=8000)
    response_format_json: bool = Field(default=False, description="Request JSON structured output")

class AICompletionResponse(BaseModel):
    content: str
    provider_name: str
    model_name: str
    raw_response: Dict[str, Any] = Field(default_factory=dict)
    usage: Dict[str, int] = Field(default_factory=dict)

    def parse_json(self) -> Dict[str, Any]:
        """
        Safely parse completion text content as JSON.
        Raises ValueError if content is malformed or invalid JSON.
        """
        text = self.content.strip()
        # Handle markdown codeblock fences ```json ... ```
        if text.startswith("```"):
            lines = text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            text = "\n".join(lines).strip()

        try:
            return json.loads(text)
        except Exception as e:
            logger.error(f"Failed to parse AI response as JSON: {e}. Content: {self.content}")
            raise ValueError(f"Malformed AI JSON response: {e}")

class AIProvider(ABC):
    """
    Abstract AI Provider Interface.
    Decouples agent business logic from specific vendor LLM SDKs.
    """
    @abstractmethod
    def generate_completion(self, request: AICompletionRequest) -> AICompletionResponse:
        """Synchronously generate a completion from the configured LLM provider."""
        pass

    @abstractmethod
    async def generate_completion_async(self, request: AICompletionRequest) -> AICompletionResponse:
        """Asynchronously generate a completion from the configured LLM provider."""
        pass
