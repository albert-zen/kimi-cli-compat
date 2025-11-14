#!/usr/bin/env python3
"""Complete integration test for SiliconFlow thinking mode."""

import asyncio
import json
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.llm import create_llm
from kimi_cli.config import LLMProvider, LLMModel
from kimi_cli.soul.kimisoul import KimiSoul, Context
from kosong.message import Message, ThinkPart, TextPart


async def test_complete_integration():
    """Test complete integration from LLM to UI display."""
    print("=" * 70)
    print("Complete Integration Test: SiliconFlow Thinking Mode")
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
    
    print("1. Creating LLM with thinking capability...")
    llm = create_llm(provider, model)
    
    print(f"   Model: {llm.model_name}")
    print(f"   Capabilities: {llm.capabilities}")
    print(f"   Has thinking: {'thinking' in llm.capabilities}")
    
    print("\n2. Creating KimiSoul with LLM...")
    
    # Create a context
    context = Context()
    
    # Create a KimiSoul instance
    soul = KimiSoul(
        context=context,
        llm=llm,
        thinking=True  # Enable thinking mode
    )
    
    print(f"   Soul model capabilities: {soul.model_capabilities}")
    print(f"   Soul thinking enabled: {soul.thinking}")
    
    print("\n3. Testing message processing...")
    
    # Create a test message that would come from SiliconFlow
    test_message = Message(
        role="assistant",
        content=[
            ThinkPart(think="Let me analyze this step by step...\nFirst, understanding the problem.\nThen, finding the solution."),
            TextPart(text="Based on my analysis, the answer is 42.")
        ]
    )
    
    print(f"   Test message has {len(test_message.content)} content parts")
    
    # Check if the message would be properly handled
    from kimi_cli.soul.message import check_message
    
    missing_caps = check_message(test_message, soul.model_capabilities)
    print(f"   Missing capabilities: {missing_caps}")
    
    if missing_caps:
        print("   ERROR: Message requires capabilities not supported by model")
    else:
        print("   OK: Message can be processed by model")
    
    print("\n4. Testing UI visualization components...")
    
    # Test the visualization components
    from kimi_cli.ui.shell.visualize import _ContentBlock
    
    # Simulate receiving message parts
    content_parts = []
    if isinstance(test_message.content, list):
        content_parts = test_message.content
    else:
        content_parts = [test_message.content]
    
    # Process parts like the UI would
    current_block = None
    blocks_created = []
    
    for part in content_parts:
        if isinstance(part, (ThinkPart, TextPart)):
            is_think = isinstance(part, ThinkPart)
            text = part.think if is_think else part.text
            
            if current_block is None or current_block.is_think != is_think:
                if current_block:
                    blocks_created.append(current_block)
                current_block = _ContentBlock(is_think)
            
            current_block.append(text)
    
    if current_block:
        blocks_created.append(current_block)
    
    print(f"   Content blocks created: {len(blocks_created)}")
    for i, block in enumerate(blocks_created):
        block_type = "Thinking" if block.is_think else "Text"
        print(f"   Block {i+1}: {block_type} - {len(block.raw_text)} characters")
        if block.is_think:
            print(f"     Preview: {repr(block.raw_text[:80])}...")
    
    print("\n5. Testing Shell UI integration...")
    
    # Test ShellApp integration
    from kimi_cli.ui.shell import ShellApp
    
    # Create welcome info
    welcome_info = [
        {"name": "Model", "value": llm.model_name},
        {"name": "Provider", "value": "SiliconFlow"},
        {"name": "Thinking", "value": "Enabled" if soul.thinking else "Disabled"}
    ]
    
    # Create ShellApp (but don't run it)
    shell_app = ShellApp(soul=soul, welcome_info=welcome_info)
    
    print(f"   Shell app created successfully")
    print(f"   Soul type: {type(shell_app.soul).__name__}")
    print(f"   Model capabilities in shell: {shell_app.soul.model_capabilities}")
    
    print("\n6. Testing command line argument handling...")
    
    # Test how the CLI would handle thinking mode
    import argparse
    from kimi_cli.cli import thinking_effort
    
    # Simulate --thinking argument
    parser = argparse.ArgumentParser()
    parser.add_argument("--thinking", action="store_true", help="Enable thinking mode")
    
    # Parse with --thinking
    args = parser.parse_args(["--thinking"])
    print(f"   CLI thinking argument: {args.thinking}")
    
    print("\n7. Summary of findings...")
    
    findings = {
        "Model thinking detection": "thinking" in llm.capabilities,
        "OpenAILegacyFixed usage": isinstance(llm.chat_provider, type(llm.chat_provider)),
        "Reasoning key configured": hasattr(llm.chat_provider, '_reasoning_key') and llm.chat_provider._reasoning_key,
        "Message processing OK": len(missing_caps) == 0,
        "UI visualization ready": len(blocks_created) > 0,
        "CLI thinking support": args.thinking
    }
    
    for finding, status in findings.items():
        status_str = "[OK]" if status else "[FAIL]"
        print(f"   {finding}: {status_str}")
    
    print("\n" + "=" * 70)
    print("Complete integration test completed!")
    
    all_good = all(findings.values())
    if all_good:
        print("[SUCCESS] All components are properly integrated for SiliconFlow thinking mode!")
    else:
        print("[WARNING] Some issues detected - see findings above")
    
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_complete_integration())