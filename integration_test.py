#!/usr/bin/env python3
"""Integration test for SiliconFlow compatibility fix."""

import asyncio
import sys
import tempfile
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.siliconflow_fix import ToolResultFutureError
from kosong.tooling import ToolResult, ToolError


def test_tool_error_creation():
    """Test creating ToolError and ToolResult properly."""
    print("Testing ToolError creation...")
    
    # Create a ToolError
    tool_error = ToolError(
        message="Test error message for model",
        brief="Test error for user",
        output="Detailed error information"
    )
    
    # Create ToolResult with ToolError
    error_result = ToolResult(
        tool_call_id="test_error_id",
        result=tool_error
    )
    
    assert error_result.tool_call_id == "test_error_id"
    assert error_result.result == tool_error
    assert isinstance(error_result.result, ToolError)
    assert error_result.result.message == "Test error message for model"
    
    print("[OK] ToolError creation works correctly")


def test_tool_ok_creation():
    """Test creating successful ToolResult."""
    print("Testing successful ToolResult creation...")
    
    # Create ToolResult with successful result
    success_result = ToolResult(
        tool_call_id="test_success_id",
        result="Operation completed successfully"
    )
    
    assert success_result.tool_call_id == "test_success_id"
    assert success_result.result == "Operation completed successfully"
    assert not isinstance(success_result.result, ToolError)
    
    print("[OK] Successful ToolResult creation works correctly")


def test_tool_result_future_error():
    """Test the custom ToolResultFutureError class."""
    print("Testing ToolResultFutureError...")
    
    error_result = ToolResultFutureError(
        tool_call_id="future_error_id",
        error="Future was cancelled"
    )
    
    assert error_result.tool_call_id == "future_error_id"
    assert isinstance(error_result.result, ToolError)
    assert "[Async Coordination Error]" in error_result.result.message
    assert "Future was cancelled" in error_result.result.message
    assert error_result.result.brief == "Async error"
    
    print("[OK] ToolResultFutureError works correctly")


def test_error_vs_success_distinction():
    """Test that we can distinguish between error and success results."""
    print("Testing error vs success distinction...")
    
    # Error result
    error_result = ToolResultFutureError(
        tool_call_id="error_id",
        error="Test error"
    )
    
    # Success result  
    success_result = ToolResult(
        tool_call_id="success_id", 
        result="All good"
    )
    
    # Check distinction
    assert isinstance(error_result.result, ToolError)
    assert not isinstance(success_result.result, ToolError)
    
    # Check that we can identify errors
    def is_error_result(tool_result: ToolResult) -> bool:
        return isinstance(tool_result.result, ToolError)
    
    assert is_error_result(error_result) is True
    assert is_error_result(success_result) is False
    
    print("[OK] Error vs success distinction works correctly")


async def main():
    """Run all integration tests."""
    print("=" * 70)
    print("SiliconFlow Compatibility Integration Test Suite")
    print("=" * 70)
    
    try:
        test_tool_error_creation()
        test_tool_ok_creation()
        test_tool_result_future_error()
        test_error_vs_success_distinction()
        
        print("=" * 70)
        print("[SUCCESS] All integration tests passed!")
        print("=" * 70)
        
        return 0
        
    except Exception as e:
        print(f"[FAIL] Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)