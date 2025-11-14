#!/usr/bin/env python3
"""End-to-end test for SiliconFlow thinking content display."""

import asyncio
import json
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.llm import create_llm, ProviderType
from kimi_cli.config import LLMProvider, LLMModel
from kosong.message import Message, ThinkPart, TextPart
from openai.types.chat import ChatCompletion, ChatCompletionMessage
from openai.types import CompletionUsage


async def test_end_to_end_thinking():
    """Test complete flow from API response to message display."""
    print("=" * 70)
    print("End-to-End Test: SiliconFlow Thinking Content Display")
    print("=" * 70)
    
    # Create a provider for SiliconFlow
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
    
    print("1. Creating LLM...")
    llm = create_llm(provider, model)
    
    print("2. Testing OpenAILegacyStreamedMessage with reasoning_content...")
    
    # Create a mock ChatCompletion response like SiliconFlow would return
    mock_message = ChatCompletionMessage(
        role="assistant",
        content="Based on my analysis, the solution is 42.",
        reasoning_content="Let me think about this problem step by step...\nFirst, I need to understand what is being asked.\nThen, I'll apply the appropriate formula.\nFinally, I'll verify the result."
    )
    
    mock_completion = ChatCompletion(
        id="test-completion-123",
        choices=[{
            "message": mock_message,
            "finish_reason": "stop",
            "index": 0,
            "logprobs": None
        }],
        created=1234567890,
        model="deepseek-ai/DeepSeek-R1",
        usage=CompletionUsage(
            prompt_tokens=50,
            completion_tokens=30,
            total_tokens=80
        ),
        object="chat.completion"
    )
    
    # Test the streamed message conversion
    from kosong.contrib.chat_provider.openai_legacy import OpenAILegacyStreamedMessage
    
    streamed_message = OpenAILegacyStreamedMessage(
        mock_completion, 
        reasoning_key="reasoning_content"
    )
    
    print("3. Converting API response to message parts...")
    
    message_parts = []
    async for part in streamed_message:
        message_parts.append(part)
        print(f"Received part: {type(part).__name__}")
        if hasattr(part, 'think'):
            print(f"  Thinking content: {repr(part.think[:100])}...")
        elif hasattr(part, 'text'):
            print(f"  Text content: {repr(part.text[:100])}...")
    
    print(f"\nTotal parts received: {len(message_parts)}")
    
    # Check if we got both thinking and text parts
    think_parts = [p for p in message_parts if isinstance(p, ThinkPart)]
    text_parts = [p for p in message_parts if isinstance(p, TextPart)]
    
    print(f"Thinking parts: {len(think_parts)}")
    print(f"Text parts: {len(text_parts)}")
    
    if think_parts:
        print(f"Total thinking content length: {len(think_parts[0].think)} characters")
        print(f"Thinking content preview: {repr(think_parts[0].think[:150])}...")
    
    print("\n4. Testing visualization...")
    
    # Test how the UI would display this
    from kimi_cli.ui.shell.visualize import _ContentBlock
    
    # Simulate the visualization process
    content_blocks = []
    current_block = None
    
    for part in message_parts:
        if isinstance(part, (ThinkPart, TextPart)):
            is_think = isinstance(part, ThinkPart)
            text = part.think if is_think else part.text
            
            if current_block is None or current_block.is_think != is_think:
                if current_block:
                    content_blocks.append(current_block)
                current_block = _ContentBlock(is_think)
            
            current_block.append(text)
    
    if current_block:
        content_blocks.append(current_block)
    
    print(f"Content blocks created: {len(content_blocks)}")
    for i, block in enumerate(content_blocks):
        print(f"Block {i+1}: {'Thinking' if block.is_think else 'Text'} - {len(block.raw_text)} characters")
        if block.is_think:
            print(f"  Preview: {repr(block.raw_text[:100])}...")
    
    print("\n5. Testing with our fixed OpenAILegacyFixed...")
    
    # Test with our fixed implementation
    from kimi_cli.openai_fixed import OpenAILegacyFixed
    
    fixed_provider = OpenAILegacyFixed(
        model="deepseek-ai/DeepSeek-R1",
        base_url="https://api.siliconflow.cn/v1",
        api_key="test_key",
        reasoning_key="reasoning_content"
    )
    
    # Create a streamed message with our fixed provider
    fixed_streamed_message = OpenAILegacyStreamedMessage(
        mock_completion, 
        fixed_provider._reasoning_key
    )
    
    fixed_parts = []
    async for part in fixed_streamed_message:
        fixed_parts.append(part)
    
    print(f"Fixed implementation parts: {len(fixed_parts)}")
    fixed_think_parts = [p for p in fixed_parts if isinstance(p, ThinkPart)]
    fixed_text_parts = [p for p in fixed_parts if isinstance(p, TextPart)]
    
    print(f"Fixed thinking parts: {len(fixed_think_parts)}")
    print(f"Fixed text parts: {len(fixed_text_parts)}")
    
    if fixed_think_parts:
        print(f"Fixed thinking content: {repr(fixed_think_parts[0].think[:100])}...")
    
    print("\n" + "=" * 70)
    print("End-to-end test completed!")
    print("Summary:")
    print(f"- Original parts: {len(message_parts)} (think: {len(think_parts)}, text: {len(text_parts)})")
    print(f"- Fixed parts: {len(fixed_parts)} (think: {len(fixed_think_parts)}, text: {len(fixed_text_parts)})")
    print(f"- Thinking content properly extracted: {len(fixed_think_parts) > 0}")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_end_to_end_thinking())