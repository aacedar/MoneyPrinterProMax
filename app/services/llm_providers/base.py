from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List


class LLMProvider(ABC):
    """
    抽象的大模型提供方。所有 Provider 必须实现 chat 接口。

    约定：
    - messages: OpenAI Chat 格式 [{"role": "user"|"system"|"assistant", "content": str}]
    - 返回值：模型生成的文本（去除末尾多余换行）
    """

    def __init__(self, settings: Dict[str, Any]):
        self.settings = settings or {}

    @abstractmethod
    def chat(self, messages: List[Dict[str, str]]) -> str:
        raise NotImplementedError

    def _format_output(self, text: str | None) -> str:
        return (text or "").replace("\n", "")


