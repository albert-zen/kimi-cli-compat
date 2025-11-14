#!/usr/bin/env python3
"""
Test script to demonstrate and verify the race condition in kosong's StepResult.tool_results().
This script simulates the conditions that lead to hanging with slower LLM providers like SiliconFlow.
"""

import asyncio
import time
import random
from typing import Any

from kosong import step, StepResult
from kosong.chat_provider.mock import MockChatProvider
from kosong.message import Message, ToolCall
from kosong.tooling import ToolOk, ToolResult, ToolResultFuture
from kosong.tooling.simple import SimpleToolset
from kosong.tooling.callable import CallableTool2
from pydantic import BaseModel


class TestParams(BaseModel):
    delay: float
    fail: bool = False


class SlowTool(CallableTool2[TestParams]):
    """A tool that simulates slow execution like SiliconFlow's response times."""
    
    name: str = "slow_tool"
    description: str = "A tool that simulates slow execution"
    params: type[TestParams] = TestParams
    
    async def __call__(self, params: TestParams) -> Any:
        # Simulate slow processing
        await asyncio.sleep(params.delay)
        
        if params.fail:
            from kosong.tooling import ToolError
            return ToolError(message="Simulated failure", brief="Failed")
        
        return ToolOk(output=f"Completed after {params.delay}s", brief="Success")


class UnreliableMockChatProvider(MockChatProvider):
    """Mock provider that simulates SiliconFlow-like timing issues."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.call_count = 0
        
    async def generate(self, system_prompt, tools, history):
        """Override to inject timing variability."""
        self.call_count += 1
        
        # Simulate slower response time like SiliconFlow
        await asyncio.sleep(random.uniform(1.5, 3.0))
        
        # Create response with tool calls
        from kosong.chat_provider import StreamedMessagePart
        from kosong.message import ToolCall
        
        class MockStream:
            def __init__(self, parts):
                self.parts = parts
                self._id = f"mock_{int(time.time())}"
                self._usage = None
                
            def __aiter__(self):
                return self
                
            async def __anext__(self):
                if not self.parts:
                    raise StopAsyncIteration
                return self.parts.pop(0)
                
            @property
            def id(self):
                return self._id
                
            @property
            def usage(self):
                return self._usage
        
        # Create tool calls with varying delays
        parts = []
        for i in range(3):
            delay = random.uniform(0.5, 2.5)  # Varying execution times
            parts.append(ToolCall(
                id=f"call_{i}_{self.call_count}",
                function=ToolCall.FunctionBody(
                    name="slow_tool",
                    arguments=f'{{"delay": {delay}}}'
                )
            ))
        
        return MockStream(parts)


async def test_race_condition():
    """Test that demonstrates the race condition."""
    print("Testing kosong race condition with slow provider...")
    
    # Create unreliable provider that simulates SiliconFlow
    provider = UnreliableMockChatProvider()
    
    # Create toolset with slow tool
    toolset = SimpleToolset()
    toolset += SlowTool()
    
    # Test history
    history = [
        Message(role="user", content="Please execute some slow tools")
    ]
    
    try:
        print("Step 1: Calling kosong.step()...")
        start_time = time.time()
        
        result = await step(
            chat_provider=provider,
            system_prompt="You are a test assistant",
            toolset=toolset,
            history=history
        )
        
        step_time = time.time() - start_time
        print(f"Step 2: kosong.step() completed in {step_time:.2f}s")
        print(f"Step 3: Got {len(result.tool_calls)} tool calls")
        
        # This is where the race condition occurs
        print("Step 4: Calling result.tool_results()...")
        results_start = time.time()
        
        tool_results = await result.tool_results()
        
        results_time = time.time() - results_start
        print(f"Step 5: result.tool_results() completed in {results_time:.2f}s")
        print(f"Step 6: Got {len(tool_results)} tool results")
        
        for i, result in enumerate(tool_results):
            print(f"  Result {i}: {result.result.brief}")
            
        total_time = time.time() - start_time
        print(f"Total test time: {total_time:.2f}s")
        
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def test_multiple_concurrent():
    """Test multiple concurrent executions to increase race condition probability."""
    print("\nTesting multiple concurrent executions...")
    
    async def single_test(test_num):
        try:
            success = await test_race_condition()
            return f"Test {test_num}: {'PASS' if success else 'FAIL'}"
        except Exception as e:
            return f"Test {test_num}: ERROR - {e}"
    
    # Run multiple tests concurrently
    tasks = [single_test(i) for i in range(5)]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    for result in results:
        print(result)


def analyze_step_result_code():
    """Analyze the problematic code in StepResult.tool_results()."""
    print("\nAnalyzing StepResult.tool_results() race condition:")
    print("=" * 60)
    
    print("\nPROBLEMATIC CODE (current implementation):")
    print("```python")
    print("for tool_call in self.tool_calls:")
    print("    future = self._tool_result_futures.pop(tool_call.id)  # RACE CONDITION")
    print("    result = await future  # HANGS HERE")
    print("```")
    
    print("\nISSUES IDENTIFIED:")
    print("1. Assumes perfect 1:1 mapping between tool_calls and _tool_result_futures")
    print("2. Uses pop() which can cause KeyError if future is missing")
    print("3. No handling of cancelled or completed futures")
    print("4. Dictionary mutation during iteration")
    
    print("\nRACE CONDITION SCENARIO:")
    print("1. Tool calls are created during streaming")
    print("2. Background tasks execute tools at different speeds")
    print("3. Some tools complete before others")
    print("4. User calls tool_results() while some futures are in inconsistent state")
    print("5. Code tries to await a missing or invalid future")
    print("6. Result: Hang or KeyError")


async def main():
    """Main test function."""
    print("Kosong Race Condition Analysis")
    print("=" * 60)
    
    # Analyze the code
    analyze_step_result_code()
    
    # Test the race condition
    print("\n" + "=" * 60)
    success = await test_race_condition()
    
    if success:
        print("\nTest completed successfully - race condition may not have occurred")
    else:
        print("\nTest failed - race condition detected!")
    
    # Test multiple concurrent executions
    await test_multiple_concurrent()
    
    print("\n" + "=" * 60)
    print("Analysis complete. Check the code for race condition details.")


if __name__ == "__main__":
    asyncio.run(main())