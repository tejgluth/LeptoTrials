import os
import time

import httpx
from google import genai
from google.genai import errors, types

from .config import ModelConfig
from .logging_utils import canonical
from .model_client import ModelFailure, ModelReply
from .structured_input import wire_output_schema


class GeminiClient:
    def __init__(self, config: ModelConfig, client=None):
        self.config = config
        key_env = config.api_key_env or "GEMINI_API_KEY"
        if client is None and not os.getenv(key_env):
            raise ModelFailure(
                f"{key_env} is not configured; use --dry-run or configure local .env",
                code="missing_api_key",
                retryable=False,
            )
        self.client = client or genai.Client(
            api_key=os.environ[key_env],
            http_options=types.HttpOptions(
                timeout=config.timeout_seconds * 1000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )

    def generate(self, system: str, task: str, payload: dict) -> ModelReply:
        start = time.perf_counter()
        generation = {
            "temperature": self.config.temperature,
            "max_output_tokens": self.config.max_output_tokens,
        }
        if self.config.reasoning_effort:
            generation["thinking_level"] = self.config.reasoning_effort
        try:
            response = self.client.interactions.create(
                model=self.config.model_id,
                system_instruction=system,
                input=task + "\n" + canonical(payload),
                generation_config=generation,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": wire_output_schema(payload),
                },
                store=False,
                timeout=self.config.timeout_seconds,
            )
        except (errors.APIError, httpx.HTTPError, TimeoutError) as exc:
            # don't include the SDK error body, it can contain secrets
            raise ModelFailure(f"Gemini request failed: {type(exc).__name__}") from None
        if getattr(response, "status", None) not in (None, "completed"):
            raise ModelFailure("Gemini returned incomplete/failed interaction")
        text = getattr(response, "output_text", None)
        if not text:
            raise ModelFailure("Gemini returned no structured output")
        usage = getattr(response, "usage", None)
        if hasattr(usage, "model_dump"):
            usage = usage.model_dump(mode="json", exclude_none=True)
        return ModelReply(
            text=text,
            model_version=getattr(response, "model", None) or self.config.model_id,
            usage=usage or {},
            latency_ms=(time.perf_counter() - start) * 1000,
        )

    def close(self):
        self.client.close()
