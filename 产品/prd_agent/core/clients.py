"""
模型客户端实现
合并自 product_research_agent 和 prd_generation
"""

import json
import urllib.request
import urllib.error
import ssl
from typing import Dict, List, Optional, Generator

from .base import BaseModelClient, ModelConfig, Message


class OpenAIClient(BaseModelClient):
    """OpenAI 客户端"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        base_url = self.config.api_base or "https://api.openai.com/v1"

        data = {
            "model": self.config.model_id,
            "messages": [m.to_dict() for m in messages],
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens)
        }

        req = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=json.dumps(data).encode(),
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json"
            },
            method='POST'
        )

        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        with urllib.request.urlopen(req, context=context, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            return result["choices"][0]["message"]["content"]

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        yield self.chat(messages, **kwargs)

    def health_check(self) -> bool:
        try:
            result = self.chat([Message(role="user", content="Hi")], max_tokens=5)
            return len(result) > 0
        except:
            return False


class AnthropicClient(BaseModelClient):
    """Anthropic Claude 客户端"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        system_msg = ""
        chat_messages = []

        for msg in messages:
            if msg.role == "system":
                system_msg = msg.content
            else:
                chat_messages.append({"role": msg.role, "content": msg.content})

        data = {
            "model": self.config.model_id,
            "messages": chat_messages,
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens),
            "temperature": kwargs.get("temperature", self.config.temperature)
        }

        if system_msg:
            data["system"] = system_msg

        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(data).encode(),
            headers={
                "x-api-key": self.config.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json"
            },
            method='POST'
        )

        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        with urllib.request.urlopen(req, context=context, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            return result["content"][0]["text"]

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        yield self.chat(messages, **kwargs)

    def health_check(self) -> bool:
        try:
            result = self.chat([Message(role="user", content="Hi")], max_tokens=5)
            return len(result) > 0
        except:
            return False


class DeepSeekClient(BaseModelClient):
    """DeepSeek 客户端"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        base_url = self.config.api_base or "https://api.deepseek.com/v1"

        data = {
            "model": self.config.model_id,
            "messages": [m.to_dict() for m in messages],
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens)
        }

        req = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=json.dumps(data).encode(),
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json"
            },
            method='POST'
        )

        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        with urllib.request.urlopen(req, context=context, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            return result["choices"][0]["message"]["content"]

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        yield self.chat(messages, **kwargs)

    def health_check(self) -> bool:
        try:
            result = self.chat([Message(role="user", content="Hi")], max_tokens=5)
            return len(result) > 0
        except:
            return False


class AliyunClient(BaseModelClient):
    """阿里云通义千问客户端"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        data = {
            "model": self.config.model_id,
            "input": {
                "messages": [m.to_dict() for m in messages]
            },
            "parameters": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "max_tokens": kwargs.get("max_tokens", self.config.max_tokens)
            }
        }

        req = urllib.request.Request(
            "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
            data=json.dumps(data).encode(),
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json"
            },
            method='POST'
        )

        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        with urllib.request.urlopen(req, context=context, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            return result["output"]["text"]

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        yield self.chat(messages, **kwargs)

    def health_check(self) -> bool:
        try:
            result = self.chat([Message(role="user", content="Hi")], max_tokens=5)
            return len(result) > 0
        except:
            return False


class MiniMaxClient(BaseModelClient):
    """MiniMax 客户端"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        base_url = self.config.api_base or "https://api.minimax.chat/v1"

        # 转换消息格式
        chat_messages = []
        for msg in messages:
            if msg.role == "system":
                # MiniMax使用role=assistant来处理system
                chat_messages.append({"role": "assistant", "content": msg.content})
            else:
                chat_messages.append({"role": msg.role, "content": msg.content})

        data = {
            "model": self.config.model_id,
            "messages": chat_messages,
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens)
        }

        req = urllib.request.Request(
            f"{base_url}/text/chatcompletion_v2",
            data=json.dumps(data).encode(),
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json"
            },
            method='POST'
        )

        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        with urllib.request.urlopen(req, context=context, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"]
            return ""

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        yield self.chat(messages, **kwargs)

    def health_check(self) -> bool:
        try:
            result = self.chat([Message(role="user", content="Hi")], max_tokens=5)
            return len(result) > 0
        except:
            return False


class OllamaClient(BaseModelClient):
    """Ollama 本地模型客户端"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        base_url = self.config.api_base or "http://localhost:11434"

        data = {
            "model": self.config.model_id,
            "messages": [m.to_dict() for m in messages],
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens)
            }
        }

        req = urllib.request.Request(
            f"{base_url}/api/chat",
            data=json.dumps(data).encode(),
            headers={"Content-Type": "application/json"},
            method='POST'
        )

        with urllib.request.urlopen(req, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            return result["message"]["content"]

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        base_url = self.config.api_base or "http://localhost:11434"

        data = {
            "model": self.config.model_id,
            "messages": [m.to_dict() for m in messages],
            "stream": True,
            "options": {
                "temperature": kwargs.get("temperature", self.config.temperature),
                "num_predict": kwargs.get("max_tokens", self.config.max_tokens)
            }
        }

        req = urllib.request.Request(
            f"{base_url}/api/chat",
            data=json.dumps(data).encode(),
            headers={"Content-Type": "application/json"},
            method='POST'
        )

        with urllib.request.urlopen(req, timeout=self.config.timeout) as response:
            for line in response:
                if line:
                    try:
                        chunk = json.loads(line.decode())
                        if "message" in chunk and "content" in chunk["message"]:
                            yield chunk["message"]["content"]
                    except:
                        pass

    def health_check(self) -> bool:
        try:
            base_url = self.config.api_base or "http://localhost:11434"
            req = urllib.request.Request(f"{base_url}/api/tags", method='GET')
            with urllib.request.urlopen(req, timeout=5) as response:
                return response.status == 200
        except:
            return False


class LlamaCppClient(BaseModelClient):
    """Llama.cpp 服务器客户端"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        base_url = self.config.api_base or "http://localhost:8080"

        data = {
            "prompt": self._messages_to_prompt(messages),
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens)
        }

        req = urllib.request.Request(
            f"{base_url}/completion",
            data=json.dumps(data).encode(),
            headers={"Content-Type": "application/json"},
            method='POST'
        )

        with urllib.request.urlopen(req, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            return result.get("content", "")

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        yield self.chat(messages, **kwargs)

    def health_check(self) -> bool:
        try:
            base_url = self.config.api_base or "http://localhost:8080"
            req = urllib.request.Request(f"{base_url}/health", method='GET')
            with urllib.request.urlopen(req, timeout=5) as response:
                return response.status == 200
        except:
            return False

    def _messages_to_prompt(self, messages: List[Message]) -> str:
        """将消息转换为llama.cpp格式的prompt"""
        prompt = ""
        for msg in messages:
            if msg.role == "system":
                prompt += f"System: {msg.content}\n"
            elif msg.role == "user":
                prompt += f"User: {msg.content}\n"
            elif msg.role == "assistant":
                prompt += f"Assistant: {msg.content}\n"
        return prompt


class BaiduClient(BaseModelClient):
    """百度文心一言客户端"""

    def __init__(self, config: ModelConfig):
        super().__init__(config)
        self._access_token = None

    def chat(self, messages: List[Message], **kwargs) -> str:
        # 简化实现，需要OAuth流程获取access_token
        # 实际使用需要先获取access_token
        raise NotImplementedError("百度API需要OAuth流程，请使用其他模型")

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        raise NotImplementedError("百度API需要OAuth流程，请使用其他模型")

    def health_check(self) -> bool:
        return False


class CascadeClient(BaseModelClient):
    """Cascade AI 助手客户端 - 调用本地桥接服务"""

    def chat(self, messages: List[Message], **kwargs) -> str:
        """调用本地 Cascade 桥接服务"""
        base_url = self.config.api_base or "http://127.0.0.1:11435"

        data = {
            "model": self.config.model_id,
            "messages": [m.to_dict() for m in messages],
            "temperature": kwargs.get("temperature", self.config.temperature),
            "max_tokens": kwargs.get("max_tokens", self.config.max_tokens)
        }

        req = urllib.request.Request(
            f"{base_url}/v1/chat/completions",
            data=json.dumps(data).encode(),
            headers={"Content-Type": "application/json"},
            method='POST'
        )

        with urllib.request.urlopen(req, timeout=self.config.timeout) as response:
            result = json.loads(response.read().decode())
            return result["choices"][0]["message"]["content"]

    def chat_stream(self, messages: List[Message], **kwargs) -> Generator[str, None, None]:
        yield self.chat(messages, **kwargs)

    def health_check(self) -> bool:
        """检查桥接服务是否运行"""
        try:
            base_url = self.config.api_base or "http://127.0.0.1:11435"
            req = urllib.request.Request(f"{base_url}/v1/chat/completions", method='OPTIONS')
            with urllib.request.urlopen(req, timeout=2) as response:
                return response.status == 200
        except:
            return False


class ModelClientFactory:
    """模型客户端工厂"""

    @staticmethod
    def create(config: ModelConfig) -> BaseModelClient:
        """根据配置创建对应客户端"""
        if config.provider.value == "openai":
            return OpenAIClient(config)
        elif config.provider.value == "anthropic":
            return AnthropicClient(config)
        elif config.provider.value == "deepseek":
            return DeepSeekClient(config)
        elif config.provider.value == "aliyun":
            return AliyunClient(config)
        elif config.provider.value == "ollama":
            return OllamaClient(config)
        elif config.provider.value == "llamacpp":
            return LlamaCppClient(config)
        elif config.provider.value == "minimax":
            return MiniMaxClient(config)
        elif config.provider.value == "cascade":
            return CascadeClient(config)
        else:
            raise ValueError(f"不支持的提供商: {config.provider}")