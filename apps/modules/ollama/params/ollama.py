from typing import Any

from pydantic import BaseModel

class OllamaForm(BaseModel):
    prompt: str
    model: str = "llama2"  # 默认模型
    stream: bool = False  # 是否流式输出
    temperature: float = 0.7
    max_tokens: int = 500