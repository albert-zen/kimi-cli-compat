#!/usr/bin/env python3
"""Test script for SiliconFlow compatibility fix."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.siliconflow_fix import ToolResultFutureError
from kosong import ToolResult


def test_tool_result_future_error():
    """Test the ToolResultFutureError class."""
    print("Testing ToolResultFutureError...")
    
    error_result = ToolResultFutureError(
        tool_call_id="test_id",
        error="Test error message"
    )
    
    assert error_result.tool_call_id == "test_id"
    assert error_result.result is not None
    assert hasattr(error_result.result, 'message')
    assert "[Async Coordination Error]" in error_result.result.message
    assert "Test error message" in error_result.result.message
    
    print("[OK] ToolResultFutureError works correctly")


def test_regular_tool_result():
    """Test regular ToolResult for comparison."""
    print("Testing regular ToolResult...")
    
    regular_result = ToolResult(
        tool_call_id="regular_id",
        result="Regular result"
    )
    
    assert regular_result.tool_call_id == "regular_id"
    assert regular_result.result == "Regular result"
    
    print("[OK] Regular ToolResult works correctly")


async def test_async_coordination():
    """Test async coordination scenarios."""
    print("Testing async coordination scenarios...")
    
    # This would normally test the patched StepResult.tool_results()
    # but requires complex setup. For now, just verify imports work.
    
    print("[OK] Async coordination imports successful")


async def main():
    """Run all tests."""
    print("=" * 60)
    print("SiliconFlow Compatibility Fix Test Suite")
    print("=" * 60)
    
    try:
        test_tool_result_future_error()
        test_regular_tool_result()
        await test_async_coordination()
        
        print("=" * 60)
        print("[SUCCESS] All tests passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)