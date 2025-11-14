"""Kimi CLI - AI Coding Agent

Main package initialization with enhanced SiliconFlow compatibility.
"""

from __future__ import annotations

# Version info (from pyproject.toml)
__version__ = "0.54"
__author__ = "Kimi CLI Team"
__email__ = "support@kimi-cli.com"

# Apply enhanced SiliconFlow compatibility fix on import
try:
    from kimi_cli.siliconflow_fix import apply_enhanced_siliconflow_fix
    apply_enhanced_siliconflow_fix()
except Exception:
    # Fallback to basic patch if enhanced fix fails
    try:
        # Original basic patch as fallback
        import functools
        import asyncio
        from kimi_cli.soul import kimisoul
        from kimi_cli.utils.logging import logger
        
        original_step = kimisoul.KimiSoul._step
        
        @functools.wraps(original_step)
        async def step_with_timeout(self):
            """Basic timeout patch for SiliconFlow."""
            is_siliconflow = False
            if hasattr(self, "_runtime") and self._runtime.llm:
                base_url = getattr(self._runtime.llm.chat_provider, "base_url", "")
                is_siliconflow = "siliconflow" in base_url.lower()
            
            if is_siliconflow:
                try:
                    return await asyncio.wait_for(original_step(self), timeout=10.0)
                except asyncio.TimeoutError:
                    logger.error("[SiliconFlow] Step timed out!")
                    return True
            else:
                return await original_step(self)
        
        kimisoul.KimiSoul._step = step_with_timeout
    except:
        pass  # Silent fallback

__all__ = ["__version__", "__author__", "__email__"]