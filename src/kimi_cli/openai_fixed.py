"""Fix for OpenAI-compatible APIs that require string content for tool messages."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, cast

from kosong.contrib.chat_provider.openai_legacy import (
    OpenAILegacy as _OpenAILegacy,
    OpenAILegacyStreamedMessage as _OpenAILegacyStreamedMessage,
    tool_to_openai as _tool_to_openai,
)

from kosong.message import ContentPart, Message, ThinkPart
from openai.types.chat import ChatCompletionMessageParam

if TYPE_CHECKING:
    from kosong.message import Tool


def fixed_message_to_openai(message: Message, reasoning_key: str | None) -> ChatCompletionMessageParam:
    """Fixed version that handles tool message content correctly.

    For OpenAI-compatible APIs, tool messages must have string content, not arrays.
    """
    # Extract reasoning content first
    reasoning_content: str = ""
    if isinstance(message.content, list):
        content: list[ContentPart] = []
        for part in message.content:
            if isinstance(part, ThinkPart):
                reasoning_content += part.think
            else:
                content.append(part)
        message.content = content

    # Serialize the message
    dumped_message = message.model_dump(exclude_none=True)

    # FIX: For role='tool', convert content array to string
    if message.role == "tool" and isinstance(dumped_message.get("content"), list):
        content_list = dumped_message["content"]
        text_parts = []
        for part in content_list:
            if isinstance(part, dict) and part.get("type") == "text":
                text = part.get("text", "")
                if text:
                    text_parts.append(text)
            elif isinstance(part, str):
                text_parts.append(part)
        dumped_message["content"] = "\n".join(text_parts) if text_parts else ""

    if reasoning_content:
        assert reasoning_key, "reasoning_key must not be empty if reasoning_content exists"
        dumped_message[reasoning_key] = reasoning_content

    return cast("ChatCompletionMessageParam", dumped_message)


class OpenAILegacyFixed(_OpenAILegacy):
    """OpenAI-compatible provider with fixed tool message handling."""

    async def generate(
        self,
        system_prompt: str,
        tools: Sequence[Tool],
        history: Sequence[Message],
    ) -> "_OpenAILegacyStreamedMessage":
        """Generate with fixed message conversion."""
        from openai.types.chat import ChatCompletionMessageParam

        messages: list[ChatCompletionMessageParam] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # Use the fixed converter
        messages.extend(fixed_message_to_openai(message, self._reasoning_key) for message in history)

        generation_kwargs: dict[str, Any] = {}
        generation_kwargs.update(self._generation_kwargs)

        from kosong.contrib.chat_provider.openai_legacy import convert_error
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=(_tool_to_openai(tool) for tool in tools),
                stream=self.stream,
                stream_options={"include_usage": True},
                reasoning_effort=self._reasoning_effort,
                **generation_kwargs,
            )
            return _OpenAILegacyStreamedMessage(response, self._reasoning_key)
        except Exception as e:
            raise convert_error(e) from e
