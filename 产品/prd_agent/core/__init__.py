"""
PRD Agent - 核心模块
合并自 product_research_agent 和 prd_generation
"""

from .base import (
    ModelType,
    ModelProvider,
    ModelConfig,
    Message,
    BaseModelClient,
    ModelRegistry,
    ModelSelector
)

from .clients import (
    OpenAIClient,
    AnthropicClient,
    DeepSeekClient,
    AliyunClient,
    OllamaClient,
    ModelClientFactory
)

__all__ = [
    "ModelType",
    "ModelProvider",
    "ModelConfig",
    "Message",
    "BaseModelClient",
    "ModelRegistry",
    "ModelSelector",
    "OpenAIClient",
    "AnthropicClient",
    "DeepSeekClient",
    "AliyunClient",
    "OllamaClient",
    "ModelClientFactory"
]