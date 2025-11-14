#!/usr/bin/env python3
"""Test script for SiliconFlow thinking mode compatibility."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.llm import create_llm, ProviderType
from kimi_cli.config import LLMProvider, LLMModel


async def test_siliconflow_thinking():
    """Test if SiliconFlow thinking mode works correctly."""
    print("=" * 70)
    print("Testing SiliconFlow Thinking Mode Compatibility")
    print("=" * 70)
    
    # Test 1: Check if deepseek-r1 model is detected as thinking-capable
    print("\n1. Testing thinking capability detection...")
    
    # Mock provider and model
    provider = LLMProvider(
        type="openai_legacy",  # SiliconFlow uses OpenAI-compatible API
        base_url="https://api.siliconflow.cn/v1",
        api_key="test_key"
    )
    
    test_models = [
        "deepseek-ai/DeepSeek-R1",
        "deepseek-r1",
        "deepseek-reasoner",
        "Qwen/QwQ-32B-Preview",
        "Pro/deepseek-ai/DeepSeek-R1",
    ]
    
    from kimi_cli.llm import _derive_capabilities
    
    for model_id in test_models:
        model = LLMModel(
            provider="test",
            model=model_id,
            max_context_size=128000
        )
        capabilities = _derive_capabilities(provider, model)
        has_thinking = "thinking" in capabilities
        print(f"  Model: {model_id}")
        status = "YES" if has_thinking else "NO"
        print(f"    thinking capability: {status}")
    
    # Test 2: Check OpenAILegacyFixed handles thinking content
    print("\n2. Testing OpenAILegacyFixed with thinking content...")
    try:
        from kosong.message import Message, ThinkPart, TextPart
        from kimi_cli.openai_fixed import fixed_message_to_openai
        
        # Create a message with thinking content
        msg = Message(
            role="assistant",
            content=[
                ThinkPart(think="Let me think about this problem step by step..."),
                TextPart(text="Based on my analysis, the answer is 42.")
            ]
        )
        
        # Convert to OpenAI format
        openai_msg = fixed_message_to_openai(msg, reasoning_key="reasoning_content")
        
        print(f"  Message converted successfully")
        print(f"  Has reasoning_content: {'reasoning_content' in openai_msg}")
        if 'reasoning_content' in openai_msg:
            print(f"  Reasoning content length: {len(openai_msg['reasoning_content'])}")
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 3: Check configuration validation
    print("\n3. Testing model configuration...")
    from kimi_cli.config import get_default_config
    
    config = get_default_config()
    
    # Try adding a SiliconFlow model with thinking capability
    try:
        from kimi_cli.cli_config import _validate_provider_type
        
        provider_type = _validate_provider_type("openai_legacy")
        print(f"  Provider type validation: OK {provider_type}")
        
        # Test capabilities
        valid_caps = ["image_in", "thinking"]
        print(f"  Valid capabilities: {valid_caps}")
        
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n" + "=" * 70)
    print("Test completed!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_siliconflow_thinking())
