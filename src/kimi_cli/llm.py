from __future__ import annotations

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal, cast, get_args

from kosong.chat_provider import ChatProvider
from pydantic import SecretStr

from kimi_cli.constant import USER_AGENT

if TYPE_CHECKING:
    from kimi_cli.config import LLMModel, LLMProvider

type ProviderType = Literal["kimi", "openai_legacy", "openai_responses", "anthropic", "_chaos"]

type ModelCapability = Literal["image_in", "thinking"]
ALL_MODEL_CAPABILITIES: set[ModelCapability] = set(get_args(ModelCapability))


@dataclass(slots=True)
class LLM:
    chat_provider: ChatProvider
    max_context_size: int
    capabilities: set[ModelCapability]

    @property
    def model_name(self) -> str:
        return self.chat_provider.model_name


def augment_provider_with_env_vars(provider: LLMProvider, model: LLMModel) -> dict[str, str]:
    """Override provider/model settings from environment variables.

    Environment variable priority (highest to lowest):
    1. Provider-specific variables (KIMI_*, OPENAI_*, ANTHROPIC_*)
    2. Generic variables (LLM_PROVIDER_BASE_URL, LLM_PROVIDER_API_KEY, etc.)

    Returns:
        Mapping of environment variables that were applied.
    """
    applied: dict[str, str] = {}

    # Check for provider-specific environment variables
    if provider.type == "kimi":
        # Kimi-specific environment variables
        if base_url := os.getenv("KIMI_BASE_URL"):
            provider.base_url = base_url
            applied["KIMI_BASE_URL"] = base_url
        if api_key := os.getenv("KIMI_API_KEY"):
            provider.api_key = SecretStr(api_key)
            applied["KIMI_API_KEY"] = "******"
        if model_name := os.getenv("KIMI_MODEL_NAME"):
            model.model = model_name
            applied["KIMI_MODEL_NAME"] = model_name
        if max_context_size := os.getenv("KIMI_MODEL_MAX_CONTEXT_SIZE"):
            model.max_context_size = int(max_context_size)
            applied["KIMI_MODEL_MAX_CONTEXT_SIZE"] = max_context_size
        if capabilities := os.getenv("KIMI_MODEL_CAPABILITIES"):
            caps_lower = (cap.strip().lower() for cap in capabilities.split(",") if cap.strip())
            model.capabilities = set(
                cast(ModelCapability, cap) for cap in caps_lower if cap in get_args(ModelCapability)
            )
            applied["KIMI_MODEL_CAPABILITIES"] = capabilities

    elif provider.type in ["openai_legacy", "openai_responses"]:
        # OpenAI environment variables (work for both legacy and responses)
        if base_url := os.getenv("OPENAI_BASE_URL"):
            provider.base_url = base_url
            applied["OPENAI_BASE_URL"] = base_url
        if api_key := os.getenv("OPENAI_API_KEY"):
            provider.api_key = SecretStr(api_key)
            applied["OPENAI_API_KEY"] = "******"
        if model_name := os.getenv("OPENAI_MODEL_NAME"):
            model.model = model_name
            applied["OPENAI_MODEL_NAME"] = model_name
        if max_context_size := os.getenv("OPENAI_MODEL_MAX_CONTEXT_SIZE"):
            model.max_context_size = int(max_context_size)
            applied["OPENAI_MODEL_MAX_CONTEXT_SIZE"] = max_context_size

    elif provider.type == "anthropic":
        # Anthropic environment variables
        if base_url := os.getenv("ANTHROPIC_BASE_URL"):
            provider.base_url = base_url
            applied["ANTHROPIC_BASE_URL"] = base_url
        if api_key := os.getenv("ANTHROPIC_API_KEY"):
            provider.api_key = SecretStr(api_key)
            applied["ANTHROPIC_API_KEY"] = "******"
        if model_name := os.getenv("ANTHROPIC_MODEL_NAME"):
            model.model = model_name
            applied["ANTHROPIC_MODEL_NAME"] = model_name
        if max_context_size := os.getenv("ANTHROPIC_MODEL_MAX_CONTEXT_SIZE"):
            model.max_context_size = int(max_context_size)
            applied["ANTHROPIC_MODEL_MAX_CONTEXT_SIZE"] = max_context_size

    # Generic LLM environment variables (apply to all providers)
    if not provider.base_url:
        if base_url := os.getenv("LLM_PROVIDER_BASE_URL"):
            provider.base_url = base_url
            applied["LLM_PROVIDER_BASE_URL"] = base_url

    if not provider.api_key or not provider.api_key.get_secret_value():
        if api_key := os.getenv("LLM_PROVIDER_API_KEY"):
            provider.api_key = SecretStr(api_key)
            applied["LLM_PROVIDER_API_KEY"] = "******"

    if not model.model:
        if model_name := os.getenv("LLM_MODEL_NAME"):
            model.model = model_name
            applied["LLM_MODEL_NAME"] = model_name

    if model.max_context_size == 0:
        if max_context_size := os.getenv("LLM_MODEL_MAX_CONTEXT_SIZE"):
            model.max_context_size = int(max_context_size)
            applied["LLM_MODEL_MAX_CONTEXT_SIZE"] = max_context_size

    return applied


def create_llm(
    provider: LLMProvider,
    model: LLMModel,
    *,
    session_id: str | None = None,
) -> LLM:
    match provider.type:
        case "kimi":
            from kosong.chat_provider.kimi import Kimi

            chat_provider = Kimi(
                model=model.model,
                base_url=provider.base_url,
                api_key=provider.api_key.get_secret_value(),
                default_headers={
                    "User-Agent": USER_AGENT,
                    **(provider.custom_headers or {}),
                },
            )
            if session_id:
                chat_provider = chat_provider.with_generation_kwargs(prompt_cache_key=session_id)
        case "openai_legacy":
            from kimi_cli.openai_fixed import OpenAILegacyFixed

            chat_provider = OpenAILegacyFixed(
                model=model.model,
                base_url=provider.base_url,
                api_key=provider.api_key.get_secret_value(),
                reasoning_key="reasoning_content",  # For SiliconFlow and other OpenAI-compatible APIs
            )
        case "openai_responses":
            from kosong.contrib.chat_provider.openai_responses import OpenAIResponses

            chat_provider = OpenAIResponses(
                model=model.model,
                base_url=provider.base_url,
                api_key=provider.api_key.get_secret_value(),
            )
        case "anthropic":
            from kosong.contrib.chat_provider.anthropic import Anthropic

            chat_provider = Anthropic(
                model=model.model,
                base_url=provider.base_url,
                api_key=provider.api_key.get_secret_value(),
                default_max_tokens=50000,
            )
        case "_chaos":
            from kosong.chat_provider.chaos import ChaosChatProvider, ChaosConfig

            chat_provider = ChaosChatProvider(
                model=model.model,
                base_url=provider.base_url,
                api_key=provider.api_key.get_secret_value(),
                chaos_config=ChaosConfig(
                    error_probability=0.8,
                    error_types=[429, 500, 503],
                ),
            )

    return LLM(
        chat_provider=chat_provider,
        max_context_size=model.max_context_size,
        capabilities=_derive_capabilities(provider, model),
    )


def _derive_capabilities(provider: LLMProvider, model: LLMModel) -> set[ModelCapability]:
    capabilities = model.capabilities or set()
    
    # Auto-detect thinking capability for known reasoning models
    model_lower = model.model.lower()
    if any(reasoning_model in model_lower for reasoning_model in [
        "thinking", "reasoning", "r1", "deepseek-r1", "deepseek-reasoner", 
        "o1", "o1-mini", "o3", "qwq", "qwq-32b", "reasoner"
    ]):
        capabilities.add("thinking")
    
    # Kimi-specific thinking models
    if provider.type == "kimi" and model.model == "kimi-for-coding":
        capabilities.add("thinking")
        
    return capabilities
