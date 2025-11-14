"""
补丁：修复 OpenAI 兼容 API 的 tool 消息格式问题

问题：对于 role='tool' 的消息，OpenAI API 要求 content 必须是字符串，
但当前代码保留了数组格式，导致像硅基流动这样的兼容 API 返回错误：
"messages" in request are illegal.
"""

import copy
from collections.abc import Sequence
from typing import Any, cast

from kosong.message import ContentPart, Message, TextPart, ThinkPart
from openai.types.chat import ChatCompletionMessageParam


def fixed_message_to_openai(message: Message, reasoning_key: str | None) -> ChatCompletionMessageParam:
    """修复后的版本：正确处理 tool 消息的 content 格式"""
    # Note: for openai, `developer` role is more standard, but `system` is still accepted.
    # And many openai-compatible models do not accept `developer` role.
    # So we use `system` role here. OpenAIResponses will use `developer` role.
    # See https://cdn.openai.com/spec/model-spec-2024-05-08.html#definitions
    reasoning_content: str = ""

    # 处理 content
    if isinstance(message.content, list):
        content_parts: list[ContentPart] = []
        for part in message.content:
            if isinstance(part, ThinkPart):
                reasoning_content += part.think
            else:
                content_parts.append(part)
        message.content = content_parts

    # 序列化消息
    dumped_message = message.model_dump(exclude_none=True)

    # FIX: 对于 role='tool' 的消息，将 content 数组转换为字符串
    if message.role == 'tool' and isinstance(dumped_message.get('content'), list):
        content_list = dumped_message['content']
        # 将所有文本部分合并成一个字符串
        text_parts = []
        for part in content_list:
            if isinstance(part, dict) and part.get('type') == 'text':
                text_parts.append(part.get('text', ''))
            elif isinstance(part, str):
                text_parts.append(part)
        dumped_message['content'] = '\n'.join(text_parts) if text_parts else ""

    if reasoning_content:
        assert reasoning_key, "reasoning_key must not be empty if reasoning_content exists"
        dumped_message[reasoning_key] = reasoning_content

    return cast(ChatCompletionMessageParam, dumped_message)


# 测试用例
if __name__ == "__main__":
    from kosong.message import Message, TextPart

    # 测试 tool 消息
    tool_msg = Message(
        role='tool',
        content=[TextPart(text='Result: success'), TextPart(text='Output: test.txt')],
        tool_call_id='call_123'
    )

    print("Original message:")
    print(tool_msg.model_dump(exclude_none=True))
    print()

    print("Fixed converted message:")
    result = fixed_message_to_openai(tool_msg, None)
    print(result)
    print(f"Content type: {type(result['content'])}")
    print(f"Content is string: {isinstance(result['content'], str)}")
