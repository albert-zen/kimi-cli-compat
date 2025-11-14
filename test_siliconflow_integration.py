#!/usr/bin/env python3
"""Integration test for SiliconFlow thinking mode."""

import asyncio
import json
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.llm import create_llm, ProviderType
from kimi_cli.config import LLMProvider, LLMModel
from kosong.message import Message, ThinkPart, TextPart


async def test_siliconflow_integration():
    """Test complete SiliconFlow integration with thinking content."""
    print("=" * 70)
    print("Testing SiliconFlow Integration with Thinking Content")
    print("=" * 70)
    
    # Create a provider for SiliconFlow
    provider = LLMProvider(
        type="openai_legacy",
        base_url="https://api.siliconflow.cn/v1",
        api_key="test_key"  # This would be a real key in production
    )
    
    model = LLMModel(
        provider="test",
        model="deepseek-ai/DeepSeek-R1",
        max_context_size=128000
    )
    
    print("1. Creating LLM with OpenAILegacyFixed...")
    llm = create_llm(provider, model)
    
    print(f"Model name: {llm.model_name}")
    print(f"Capabilities: {llm.capabilities}")
    print(f"Has thinking capability: {'thinking' in llm.capabilities}")
    
    print("\n2. Checking chat provider configuration...")
    chat_provider = llm.chat_provider
    print(f"Chat provider type: {type(chat_provider).__name__}")
    
    # Check if reasoning_key is set
    if hasattr(chat_provider, '_reasoning_key'):
        print(f"Reasoning key: {chat_provider._reasoning_key}")
    else:
        print("No reasoning_key found")
    
    # Check if it's our fixed version
    from kimi_cli.openai_fixed import OpenAILegacyFixed
    if isinstance(chat_provider, OpenAILegacyFixed):
        print("Using OpenAILegacyFixed - our custom implementation")
    else:
        print("Using standard OpenAILegacy")
    
    print("\n3. Testing message conversion...")
    
    # Create a simple test message
    test_message = Message(
        role="user",
        content="Test message"
    )
    
    # Test the conversion
    from kimi_cli.openai_fixed import fixed_message_to_openai
    
    # Test with thinking content
    thinking_message = Message(
        role="assistant", 
        content=[
            ThinkPart(think="Let me think about this..."),
            TextPart(text="Here's my response")
        ]
    )
    
    converted = fixed_message_to_openai(thinking_message, reasoning_key="reasoning_content")
    print(f"Converted message keys: {list(converted.keys())}")
    
    if 'reasoning_content' in converted:
        print(f"Thinking content preserved: {converted['reasoning_content']}")
    else:
        print("No reasoning_content in converted message")
    
    print("\n4. Testing response parsing...")
    
    # Simulate what would happen with a SiliconFlow response
    mock_response_data = {
        "id": "test-response",
        "choices": [{
            "message": {
                "role": "assistant",
                "content": "Final answer",
                "reasoning_content": "Let me think step by step..."
            }
        }],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 5
        }
    }
    
    # Create a mock response object
    from openai.types.chat import ChatCompletion
    from openai.types import CompletionUsage
    
    mock_usage = CompletionUsage(
        prompt_tokens=10,
        completion_tokens=5,
        total_tokens=15
    )
    
    # This would be the actual response structure
    print("Mock response structure prepared")
    print(f"Has reasoning_content in response: {'reasoning_content' in mock_response_data['choices'][0]['message']}")
    
    print("\n" + "=" * 70)
    print("Integration test completed!")
    print("Key findings:")
    print(f"- Model has thinking capability: {'thinking' in llm.capabilities}")
    print(f"- Using fixed OpenAI provider: {isinstance(chat_provider, OpenAILegacyFixed)}")
    print(f"- Reasoning key configured: {getattr(chat_provider, '_reasoning_key', 'None')}")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_siliconflow_integration())