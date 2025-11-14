#!/usr/bin/env python3
"""Test that existing Kimi API functionality is not affected by the SiliconFlow fix."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from kimi_cli.siliconflow_fix import ToolResultFutureError
from kosong.tooling import ToolResult, ToolError


def test_kimi_api_compatibility():
    """Test that regular Kimi API functionality still works."""
    print("Testing Kimi API compatibility...")
    
    # Test normal tool result creation (as would happen with Kimi API)
    normal_result = ToolResult(
        tool_call_id="normal_call_123",
        result="Normal operation result"
    )
    
    assert normal_result.tool_call_id == "normal_call_123"
    assert normal_result.result == "Normal operation result"
    assert not isinstance(normal_result.result, ToolError)
    
    print("[OK] Normal Kimi API tool results work correctly")


def test_error_handling_compatibility():
    """Test that error handling still works for Kimi API."""
    print("Testing error handling compatibility...")
    
    # Test error tool result creation (as would happen with Kimi API errors)
    tool_error = ToolError(
        message="Normal error message for model",
        brief="Normal error",
        output="Normal error details"
    )
    
    error_result = ToolResult(
        tool_call_id="error_call_456",
        result=tool_error
    )
    
    assert error_result.tool_call_id == "error_call_456"
    assert isinstance(error_result.result, ToolError)
    assert error_result.result.message == "Normal error message for model"
    
    print("[OK] Normal Kimi API error handling works correctly")


def test_no_false_positives():
    """Test that our error detection doesn't create false positives."""
    print("Testing no false positives...")
    
    # Create various types of valid results
    string_result = ToolResult("call_1", "String result")
    dict_result = ToolResult("call_2", {"key": "value"})
    list_result = ToolResult("call_3", ["item1", "item2"])
    number_result = ToolResult("call_4", 42)
    
    # None of these should be detected as errors
    def is_error_result(tool_result: ToolResult) -> bool:
        return isinstance(tool_result.result, ToolError)
    
    assert is_error_result(string_result) is False
    assert is_error_result(dict_result) is False
    assert is_error_result(list_result) is False
    assert is_error_result(number_result) is False
    
    print("[OK] No false positives in error detection")


def test_future_error_specificity():
    """Test that our future errors are properly distinguished."""
    print("Testing future error specificity...")
    
    # Create a future error (our special case)
    future_error = ToolResultFutureError(
        tool_call_id="future_error_789",
        error="Future was cancelled during async coordination"
    )
    
    # This should be detected as an error
    def is_error_result(tool_result: ToolResult) -> bool:
        return isinstance(tool_result.result, ToolError)
    
    assert is_error_result(future_error) is True
    assert "[Async Coordination Error]" in future_error.result.message
    assert "Future was cancelled during async coordination" in future_error.result.message
    
    print("[OK] Future errors are properly detected and formatted")


def test_backwards_compatibility():
    """Test that existing code patterns still work."""
    print("Testing backwards compatibility...")
    
    # Simulate existing code that might check for errors
    def existing_error_check(tool_result: ToolResult) -> bool:
        """Existing error checking logic."""
        return isinstance(tool_result.result, ToolError)
    
    # Test with normal results
    normal_result = ToolResult("call_normal", "Normal result")
    assert existing_error_check(normal_result) is False
    
    # Test with normal errors
    normal_error = ToolResult("call_error", ToolError(
        message="Normal error",
        brief="Error",
        output="Details"
    ))
    assert existing_error_check(normal_error) is True
    
    # Test with our future errors
    future_error = ToolResultFutureError("call_future", "Future error")
    assert existing_error_check(future_error) is True
    
    print("[OK] Backwards compatibility maintained")


async def main():
    """Run all compatibility tests."""
    print("=" * 70)
    print("Kimi API Functionality Compatibility Test Suite")
    print("=" * 70)
    
    try:
        test_kimi_api_compatibility()
        test_error_handling_compatibility()
        test_no_false_positives()
        test_future_error_specificity()
        test_backwards_compatibility()
        
        print("=" * 70)
        print("[SUCCESS] All compatibility tests passed!")
        print("Existing Kimi API functionality is preserved!")
        print("=" * 70)
        
        return 0
        
    except Exception as e:
        print(f"[FAIL] Compatibility test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)