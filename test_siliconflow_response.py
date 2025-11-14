#!/usr/bin/env python3
"""Test script to simulate SiliconFlow API response with thinking content."""

import asyncio
import json
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.llm import create_llm, ProviderType
from kimi_cli.config import LLMProvider, LLMModel
from kosong.message import Message, ThinkPart, TextPart


async def test_siliconflow_response():
    """Test if SiliconFlow thinking content is properly handled."""
    print("=" * 70)
    print("Testing SiliconFlow API Response Handling")
    print("=" * 70)
    
    # Create a mock provider for SiliconFlow
    provider = LLMProvider(
        type="openai_legacy",
        base_url="https://api.siliconflow.cn/v1",
        api_key="test_key"
    )
    
    model = LLMModel(
        provider="test",
        model="deepseek-ai/DeepSeek-R1",
        max_context_size=128000
    )
    
    # Test the OpenAI fixed converter
    from kimi_cli.openai_fixed import fixed_message_to_openai
    
    # Create a message with thinking content (simulating what SiliconFlow would return)
    test_message = Message(
        role="assistant",
        content=[
            ThinkPart(think="Let me analyze this problem step by step...\nFirst, I need to understand the requirements.\nThen, I'll provide a solution."),
            TextPart(text="Based on my analysis, here's the solution: 42")
        ]
    )
    
    print("1. Testing message conversion...")
    openai_message = fixed_message_to_openai(test_message, reasoning_key="reasoning_content")
    
    print(f"Converted message: {json.dumps(openai_message, indent=2, ensure_ascii=False)}")
    
    # Check if reasoning_content is present
    if 'reasoning_content' in openai_message:
        print(f"[OK] reasoning_content found: {len(openai_message['reasoning_content'])} characters")
        print(f"Content: {repr(openai_message['reasoning_content'][:100])}...")
    else:
        print("[ERROR] reasoning_content not found in converted message")
    
    print("\n2. Testing reverse conversion...")
    # Test if the response from SiliconFlow would be properly parsed
    # Simulating what OpenAILegacyStreamedMessage would receive
    
    mock_api_response = {
        "choices": [{
            "message": {
                "role": "assistant",
                "content": "Based on my analysis, here's the solution: 42",
                "reasoning_content": "Let me analyze this problem step by step...\nFirst, I need to understand the requirements.\nThen, I'll provide a solution."
            }
        }]
    }
    
    # This simulates what happens in OpenAILegacyStreamedMessage
    response_message = mock_api_response["choices"][0]["message"]
    
    if "reasoning_content" in response_message:
        print(f"[OK] API response contains reasoning_content: {len(response_message['reasoning_content'])} characters")
        
        # Simulate creating a Message with thinking content
        reconstructed_message = Message(
            role=response_message["role"],
            content=[
                ThinkPart(think=response_message["reasoning_content"]),
                TextPart(text=response_message["content"])
            ]
        )
        
        print(f"Reconstructed message content: {reconstructed_message.content}")
        
        # Test if visualization would handle this correctly
        from kimi_cli.ui.shell.visualize import _ContentBlock
        
        think_block = _ContentBlock(is_think=True)
        text_block = _ContentBlock(is_think=False)
        
        # Add thinking content
        for part in reconstructed_message.content:
            if isinstance(part, ThinkPart):
                think_block.append(part.think)
            elif isinstance(part, TextPart):
                text_block.append(part.text)
        
        print(f"Think block content: {repr(think_block.raw_text[:100])}...")
        print(f"Text block content: {repr(text_block.raw_text[:100])}...")
        
    else:
        print("[ERROR] API response does not contain reasoning_content")
    
    print("\n" + "=" * 70)
    print("Test completed!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_siliconflow_response())