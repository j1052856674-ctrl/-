"""
模型注册与选择 - 核心基类
合并自 product_research_agent
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Generator
from dataclasses import dataclass
from enum import Enum


class ModelType(Enum):
    """模型类型枚举"""
    LOCAL = "local"           # 本地部署模型 (Ollama, llama.cpp等)
    CLOUD = "cloud"          # 云端API模型 (OpenAI, Claude, 文心一言等)


class ModelProvider(Enum):
    """模型提供商枚举"""
    # 本地部署
    OLLAMA = "ollama"
    LLAMACPP = "llamacpp"
    CASCADE = "cascade"      # 当前 AI 助手

    # 云端API
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    BAIDU = "baidu"          # 文心一言
    ALIYUN = "aliyun"        # 通义千问
    DEEPSEEK = "deepseek"
    MINIMAX = "minimax"      # MiniMax


@dataclass
class ModelConfig:
    """模型配置数据类"""
    name: str
    model_type: ModelType
    provider: ModelProvider
    model_id: str              # 具体模型ID, 如 "gpt-4", "llama2:13b"
    api_base: Optional[str] = None
    api_key: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2048
    timeout: int = 60
    enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "model_type": self.model_type.value,
            "provider": self.provider.value,
            "model_id": self.model_id,
            "api_base": self.api_base,
            "api_key": self.api_key,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "timeout": self.timeout,
            "enabled": self.enabled
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ModelConfig':
        return cls(
            name=data["name"],
            model_type=ModelType(data["model_type"]),
            provider=ModelProvider(data["provider"]),
            model_id=data["model_id"],
            api_base=data.get("api_base"),
            api_key=data.get("api_key"),
            temperature=data.get("temperature", 0.7),
            max_tokens=data.get("max_tokens", 2048),
            timeout=data.get("timeout", 60),
            enabled=data.get("enabled", True)
        )


@dataclass
class Message:
    """对话消息"""
    role: str  # system, user, assistant
    content: str
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, str]:
        return {
            "role": self.role,
            "content": self.content
        }


class BaseModelClient(ABC):
    """模型客户端抽象基类"""

    def __init__(self, config: ModelConfig):
        self.config = config

    @abstractmethod
    def chat(self, messages: List[Message], **kwargs) -> str:
        """同步对话"""
        pass

    @abstractmethod
    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        """流式对话"""
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """健康检查"""
        pass


class ModelRegistry:
    """模型注册中心 - 统一管理所有可用模型"""

    def __init__(self):
        self._models: Dict[str, ModelConfig] = {}
        self._clients: Dict[str, BaseModelClient] = {}

    def register(self, config: ModelConfig) -> None:
        """注册模型配置"""
        self._models[config.name] = config
        print(f"[ModelRegistry] 已注册模型: {config.name} ({config.provider.value})")

    def get_config(self, name: str) -> Optional[ModelConfig]:
        """获取模型配置"""
        return self._models.get(name)

    def list_models(self, model_type: Optional[ModelType] = None) -> List[ModelConfig]:
        """列出所有模型，可按类型过滤"""
        models = list(self._models.values())
        if model_type:
            models = [m for m in models if m.model_type == model_type]
        return models

    def get_client(self, name: str) -> Optional[BaseModelClient]:
        """获取模型客户端实例（延迟加载）"""
        if name not in self._clients:
            config = self._models.get(name)
            if not config:
                return None

            # 根据提供商创建对应客户端
            client = self._create_client(config)
            if client:
                self._clients[name] = client

        return self._clients.get(name)

    def _create_client(self, config: ModelConfig) -> Optional[BaseModelClient]:
        """根据配置创建对应的客户端"""
        from .clients import (
            OllamaClient, LlamaCppClient,
            OpenAIClient, AnthropicClient,
            BaiduClient, AliyunClient, DeepSeekClient
        )

        if config.model_type == ModelType.LOCAL:
            if config.provider == ModelProvider.OLLAMA:
                return OllamaClient(config)
            elif config.provider == ModelProvider.LLAMACPP:
                return LlamaCppClient(config)

        elif config.model_type == ModelType.CLOUD:
            if config.provider == ModelProvider.OPENAI:
                return OpenAIClient(config)
            elif config.provider == ModelProvider.ANTHROPIC:
                return AnthropicClient(config)
            elif config.provider == ModelProvider.BAIDU:
                return BaiduClient(config)
            elif config.provider == ModelProvider.ALIYUN:
                return AliyunClient(config)
            elif config.provider == ModelProvider.DEEPSEEK:
                return DeepSeekClient(config)

        return None


class ModelSelector:
    """模型选择器 - 支持动态选择模型"""

    def __init__(self, registry: ModelRegistry):
        self.registry = registry
        self._default_model: Optional[str] = None
        self._task_preferences: Dict[str, str] = {}

    def set_default(self, model_name: str) -> None:
        """设置默认模型"""
        if model_name not in self.registry._models:
            raise ValueError(f"模型 {model_name} 未注册")
        self._default_model = model_name
        print(f"[ModelSelector] 默认模型已设置为: {model_name}")

    def set_task_preference(self, task_type: str, model_name: str) -> None:
        """为特定任务类型设置偏好模型"""
        self._task_preferences[task_type] = model_name
        print(f"[ModelSelector] 任务 '{task_type}' 偏好模型: {model_name}")

    def select(self, task_type: Optional[str] = None, preferred_model: Optional[str] = None) -> Optional[BaseModelClient]:
        """选择模型"""
        model_name = None

        if preferred_model:
            model_name = preferred_model
        elif task_type and task_type in self._task_preferences:
            model_name = self._task_preferences[task_type]
        elif self._default_model:
            model_name = self._default_model
        else:
            # 自动选择第一个可用模型
            local_models = self.registry.list_models(ModelType.LOCAL)
            if local_models:
                model_name = local_models[0].name
            else:
                cloud_models = self.registry.list_models(ModelType.CLOUD)
                if cloud_models:
                    model_name = cloud_models[0].name

        if model_name:
            client = self.registry.get_client(model_name)
            if client and client.health_check():
                return client

        return None

    def get_available_models(self) -> Dict[str, Any]:
        """获取所有可用模型状态"""
        result = {
            "local": [],
            "cloud": [],
            "default": self._default_model,
            "task_preferences": self._task_preferences
        }

        for model_type in [ModelType.LOCAL, ModelType.CLOUD]:
            for config in self.registry.list_models(model_type):
                client = self.registry.get_client(config.name)
                status = "available" if client and client.health_check() else "unavailable"
                info = {
                    "name": config.name,
                    "provider": config.provider.value,
                    "model_id": config.model_id,
                    "status": status
                }
                result[model_type.value].append(info)

        return result