"""Enhanced SiliconFlow compatibility fix for Kimi CLI.

This module provides a robust solution to the async coordination issues
that cause hanging when using SiliconFlow models with Kimi CLI tools.
"""

from __future__ import annotations

import asyncio
import functools
import time
from typing import Any

from kosong import StepResult
from kosong.tooling import ToolResult, ToolError
from kimi_cli.utils.logging import logger


class ToolResultFutureError(ToolResult):
    """Special ToolResult indicating a future-related error."""
    
    def __init__(self, tool_call_id: str, error: str):
        # Create a ToolError first
        tool_error = ToolError(
            message=f"[Async Coordination Error] {error}",
            brief="Async error",
            output=f"Error details: {error}"
        )
        
        # Then create ToolResult with the ToolError
        super().__init__(
            tool_call_id=tool_call_id,
            result=tool_error
        )


def patch_step_result_tool_results():
    """Patch StepResult.tool_results() to handle async coordination issues."""
    
    # Store original method
    original_tool_results = StepResult.tool_results
    
    @functools.wraps(original_tool_results)
    async def robust_tool_results(self) -> list[ToolResult]:
        """Robust version of tool_results() that handles race conditions."""
        
        if not self._tool_result_futures:
            return []
        
        results = []
        start_time = time.time()
        timeout = 30.0  # 30 second timeout per future
        
        try:
            # Process each tool call with defensive programming
            for tool_call in self.tool_calls:
                future_id = tool_call.id
                
                # Check if future exists (handles race condition #1)
                if future_id not in self._tool_result_futures:
                    logger.warning(
                        f"[Async Fix] Future missing for tool_call {future_id}. "
                        f"Creating error result."
                    )
                    results.append(ToolResultFutureError(
                        tool_call_id=future_id,
                        error=f"Future not found for tool_call {future_id}"
                    ))
                    continue
                
                # Get future and remove from dict atomically
                future = self._tool_result_futures.pop(future_id)
                
                # Validate future state before awaiting
                if future.cancelled():
                    logger.warning(
                        f"[Async Fix] Future cancelled for tool_call {future_id}"
                    )
                    results.append(ToolResultFutureError(
                        tool_call_id=future_id,
                        error=f"Future was cancelled for tool_call {future_id}"
                    ))
                    continue
                
                # Try to get result with timeout and error handling
                try:
                    elapsed = time.time() - start_time
                    remaining_timeout = max(0.1, timeout - elapsed)
                    
                    if future.done():
                        # Future is already done, get result immediately
                        result = future.result()
                        results.append(result)
                        logger.debug(
                            f"[Async Fix] Got immediate result for {future_id}"
                        )
                    else:
                        # Future is pending, wait with timeout
                        logger.debug(
                            f"[Async Fix] Waiting for future {future_id} "
                            f"(timeout: {remaining_timeout:.1f}s)"
                        )
                        result = await asyncio.wait_for(future, timeout=remaining_timeout)
                        results.append(result)
                        logger.debug(
                            f"[Async Fix] Got async result for {future_id}"
                        )
                
                except asyncio.TimeoutError:
                    logger.error(
                        f"[Async Fix] Timeout waiting for future {future_id}"
                    )
                    results.append(ToolResultFutureError(
                        tool_call_id=future_id,
                        error=f"Timeout waiting for tool_call {future_id}"
                    ))
                    # Cancel the timed-out future
                    future.cancel()
                
                except Exception as e:
                    logger.error(
                        f"[Async Fix] Error awaiting future {future_id}: {e}"
                    )
                    results.append(ToolResultFutureError(
                        tool_call_id=future_id,
                        error=f"Error awaiting future: {str(e)}"
                    ))
        
        finally:
            # Clean up any remaining futures to avoid resource leaks
            remaining_futures = list(self._tool_result_futures.values())
            if remaining_futures:
                logger.warning(
                    f"[Async Fix] Cleaning up {len(remaining_futures)} "
                    f"orphaned futures"
                )
                for future in remaining_futures:
                    if not future.done() and not future.cancelled():
                        future.cancel()
                
                # Wait for cancellations to complete (with timeout)
                try:
                    await asyncio.wait_for(
                        asyncio.gather(*remaining_futures, return_exceptions=True),
                        timeout=5.0
                    )
                except asyncio.TimeoutError:
                    logger.error("[Async Fix] Timeout during cleanup")
                
                # Clear the dictionary
                self._tool_result_futures.clear()
        
        logger.info(f"[Async Fix] Processed {len(results)} tool results")
        return results
    
    # Apply the patch
    StepResult.tool_results = robust_tool_results
    logger.info("[Async Fix] Applied robust tool_results patch")


def patch_kimisoul_step():
    """Patch KimiSoul._step to add additional protection."""
    
    from kimi_cli.soul import kimisoul
    
    original_step = kimisoul.KimiSoul._step
    
    @functools.wraps(original_step)
    async def enhanced_step(self) -> bool:
        """Enhanced _step with better error handling and logging."""
        
        # Detect provider type
        is_siliconflow = False
        provider_name = "unknown"
        
        if hasattr(self, "_runtime") and self._runtime.llm:
            base_url = getattr(self._runtime.llm.chat_provider, "base_url", "")
            model_name = getattr(self._runtime.llm.chat_provider, "model_name", "")
            
            is_siliconflow = "siliconflow" in base_url.lower()
            provider_name = "SiliconFlow" if is_siliconflow else "Kimi API"
        
        logger.info(f"[Enhanced Step] Running step with {provider_name}")
        
        try:
            # Add extra logging for SiliconFlow
            if is_siliconflow:
                logger.info("[Enhanced Step] Using SiliconFlow optimizations")
            
            # Call original step with error handling
            result = await original_step(self)
            
            logger.info(f"[Enhanced Step] Step completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"[Enhanced Step] Step failed: {e}")
            
            # For SiliconFlow, be more resilient to errors
            if is_siliconflow:
                logger.info("[Enhanced Step] SiliconFlow error recovery")
                # Return True to break the loop gracefully
                return True
            
            # Re-raise for other providers to maintain existing behavior
            raise
    
    kimisoul.KimiSoul._step = enhanced_step
    logger.info("[Async Fix] Applied enhanced KimiSoul._step patch")


def apply_enhanced_siliconflow_fix():
    """Apply the complete enhanced fix for SiliconFlow compatibility."""
    
    logger.info("[Async Fix] Applying enhanced SiliconFlow compatibility fix...")
    
    try:
        # Apply the main fix: robust tool_results
        patch_step_result_tool_results()
        
        # Apply additional protection: enhanced step
        patch_kimisoul_step()
        
        logger.info("[Async Fix] Enhanced SiliconFlow fix applied successfully!")
        
    except Exception as e:
        logger.error(f"[Async Fix] Failed to apply enhanced fix: {e}")
        raise


# Auto-apply fix when module is imported
if __name__ != "__main__":
    try:
        apply_enhanced_siliconflow_fix()
    except Exception:
        # Don't crash if fix fails - log and continue
        import logging
        logging.exception("[Async Fix] Failed to auto-apply enhanced fix")