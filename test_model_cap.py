#!/usr/bin/env python3
"""Quick test for model capability detection."""

from kimi_cli.llm import _derive_capabilities, ProviderType
from kimi_cli.config import LLMProvider, LLMModel

# Test various reasoning models
test_models = [
    ("deepseek-ai/DeepSeek-R1", "openai_legacy"),
    ("deepseek-r1", "openai_legacy"),
    ("deepseek-reasoner", "openai_legacy"),
    ("Qwen/QwQ-32B-Preview", "openai_legacy"),
    ("Pro/deepseek-ai/DeepSeek-R1", "openai_legacy"),
    ("kimi-for-coding", "kimi"),
]

print("Model Capability Detection Test")
print("=" * 60)

for model_id, provider_type in test_models:
    provider = LLMProvider(
        type=provider_type,  # type: ignore
        base_url="https://api.siliconflow.cn/v1",
        api_key="test"
    )
    model = LLMModel(
        provider="test",
        model=model_id,
        max_context_size=128000
    )
    
    capabilities = _derive_capabilities(provider, model)
    has_thinking = "thinking" in capabilities
    
    print(f"\nModel: {model_id}")
    print(f"  Provider: {provider_type}")
    print(f"  Has 'thinking': {'YES' if has_thinking else 'NO'}")
    print(f"  All capabilities: {capabilities}")