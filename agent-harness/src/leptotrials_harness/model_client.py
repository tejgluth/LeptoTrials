"""Common interface for model providers. The provider is part of every cache key."""

import re
from dataclasses import dataclass
from typing import Any, Protocol

from .config import ModelConfig


class ModelFailure(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        retryable: bool = True,
        retry_after: float | None = None,
        halt_provider: bool | None = None,
    ):
        super().__init__(message)
        self.code = code if code and re.fullmatch(r"[a-z0-9_]{1,80}", code) else None
        self.retryable = retryable
        self.retry_after = retry_after
        self.halt_provider = not retryable if halt_provider is None else halt_provider


@dataclass
class ModelReply:
    text: str
    model_version: str
    usage: dict[str, Any]
    latency_ms: float


class ModelClient(Protocol):
    config: ModelConfig

    def generate(self, system: str, task: str, payload: dict) -> ModelReply: ...

    def close(self) -> None: ...


def create_model_client(config: ModelConfig) -> ModelClient:
    if config.provider == "ollama":
        from .ollama_client import OllamaClient

        return OllamaClient(config)
    if config.provider == "google":
        from .gemini_client import GeminiClient

        return GeminiClient(config)
    if config.provider in ("openai", "openai-compatible"):
        from .openai_client import OpenAIClient

        return OpenAIClient(config)
    if config.provider == "anthropic":
        from .anthropic_client import AnthropicClient

        return AnthropicClient(config)
    raise ValueError("Unsupported provider")
