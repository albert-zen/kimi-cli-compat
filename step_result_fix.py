"""
Fixed implementation of StepResult.tool_results() that handles the race condition.
This implementation addresses the issues identified in the kosong library analysis.
"""

import asyncio
from typing import Dict, List, Optional
from dataclasses import dataclass

from kosong.message import ToolCall
from kosong.tooling import ToolResult, ToolResultFuture
from kosong.tooling.error import ToolError


@dataclass(frozen=True, slots=True)
class FixedStepResult:
    """
    Fixed version of StepResult that handles race conditions in tool_results().
    """
    
    id: Optional[str]
    message: Any  # Message type
    usage: Any  # TokenUsage type
    tool_calls: List[ToolCall]
    _tool_result_futures: Dict[str, ToolResultFuture]
    
    async def tool_results(self) -> List[ToolResult]:
        """
        Fixed implementation that handles race conditions gracefully.
        
        Key improvements:
        1. Defensive programming - handles missing futures
        2. State validation - checks future state before awaiting
        3. Atomic operations - avoids dictionary mutation during iteration
        4. Proper error handling - provides meaningful error results
        """
        if not self._tool_result_futures and not self.tool_calls:
            return []
        
        results: List[ToolResult] = []
        
        # Create a copy to avoid mutation during iteration
        remaining_futures = self._tool_result_futures.copy()
        
        # Process each tool call defensively
        for tool_call in self.tool_calls:
            future = remaining_futures.get(tool_call.id)
            
            if future is None:
                # Handle missing future - create error result
                error_result = ToolResult(
                    tool_call_id=tool_call.id,
                    result=ToolError(
                        message=f"Tool execution future not found for call {tool_call.id}. "
                               f"This may indicate a race condition or premature cleanup.",
                        brief="Tool execution lost"
                    )
                )
                results.append(error_result)
                continue
            
            try:
                # Check future state before awaiting
                if future.cancelled():
                    # Handle cancelled future
                    cancelled_result = ToolResult(
                        tool_call_id=tool_call.id,
                        result=ToolError(
                            message=f"Tool execution was cancelled for call {tool_call.id}",
                            brief="Tool execution cancelled"
                        )
                    )
                    results.append(cancelled_result)
                elif future.done():
                    # Future is already complete, get result immediately
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        # Handle exception from completed future
                        error_result = ToolResult(
                            tool_call_id=tool_call.id,
                            result=ToolError(
                                message=f"Tool execution failed: {str(e)}",
                                brief="Tool execution error"
                            )
                        )
                        results.append(error_result)
                else:
                    # Future is still running, await it with timeout
                    try:
                        # Add timeout to prevent indefinite hanging
                        result = await asyncio.wait_for(future, timeout=30.0)
                        results.append(result)
                    except asyncio.TimeoutError:
                        # Handle timeout
                        timeout_result = ToolResult(
                            tool_call_id=tool_call.id,
                            result=ToolError(
                                message=f"Tool execution timed out for call {tool_call.id}",
                                brief="Tool execution timeout"
                            )
                        )
                        results.append(timeout_result)
                        # Cancel the timed-out future
                        future.cancel()
                    except Exception as e:
                        # Handle other exceptions
                        error_result = ToolResult(
                            tool_call_id=tool_call.id,
                            result=ToolError(
                                message=f"Tool execution failed: {str(e)}",
                                brief="Tool execution error"
                            )
                        )
                        results.append(error_result)
                        
            except Exception as e:
                # Catch any unexpected errors
                unexpected_result = ToolResult(
                    tool_call_id=tool_call.id,
                    result=ToolError(
                        message=f"Unexpected error processing tool call {tool_call.id}: {str(e)}",
                        brief="Unexpected tool error"
                    )
                )
                results.append(unexpected_result)
            finally:
                # Remove processed future from tracking
                remaining_futures.pop(tool_call.id, None)
        
        # Handle any remaining futures that weren't in tool_calls
        # (This shouldn't happen in normal operation, but be defensive)
        if remaining_futures:
            for tool_call_id, future in remaining_futures.items():
                try:
                    if not future.done() and not future.cancelled():
                        future.cancel()
                except Exception:
                    pass  # Best effort cleanup
            
            # Wait for cancellation to complete
            if remaining_futures:
                await asyncio.gather(*remaining_futures.values(), return_exceptions=True)
        
        return results
    
    def get_tool_result_status(self) -> Dict[str, str]:
        """
        Get status information about tool result futures.
        Useful for debugging race conditions.
        """
        status = {}
        for tool_call_id, future in self._tool_result_futures.items():
            if future.cancelled():
                status[tool_call_id] = "cancelled"
            elif future.done():
                try:
                    future.result()  # This will raise if future had exception
                    status[tool_call_id] = "completed_success"
                except Exception:
                    status[tool_call_id] = "completed_error"
            else:
                status[tool_call_id] = "pending"
        return status


def create_fixed_step_result(original_result) -> FixedStepResult:
    """
    Convert an original StepResult to the fixed implementation.
    """
    return FixedStepResult(
        id=original_result.id,
        message=original_result.message,
        usage=original_result.usage,
        tool_calls=original_result.tool_calls,
        _tool_result_futures=original_result._tool_result_futures
    )


# Example usage and testing
if __name__ == "__main__":
    # This would be used in the actual kimi-cli code like:
    # result = await step(...)
    # fixed_result = create_fixed_step_result(result)
    # tool_results = await fixed_result.tool_results()
    pass