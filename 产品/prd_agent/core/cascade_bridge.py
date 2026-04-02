"""
Cascade Bridge - 让 PRD Agent 直接调用当前 AI 助手
本地 HTTP 服务，接收 PRD 生成请求
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import threading
import urllib.parse


class CascadeRequestHandler(BaseHTTPRequestHandler):
    """处理 PRD Agent 的请求"""
    
    def log_message(self, format, *args):
        # 静默日志
        pass
    
    def do_POST(self):
        """处理 POST 请求"""
        if self.path == '/v1/chat/completions':
            self._handle_chat_completion()
        else:
            self._send_error(404, "Not found")
    
    def _handle_chat_completion(self):
        """处理聊天完成请求"""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(body)
            messages = data.get('messages', [])
            
            # 提取用户提示词
            user_prompt = ""
            for msg in messages:
                if msg.get('role') == 'user':
                    user_prompt = msg.get('content', '')
                    break
            
            # 将请求转发给 Cascade（通过文件/IPC 方式）
            # 实际实现：等待外部生成
            response_content = self._wait_for_generation(user_prompt)
            
            # 返回 OpenAI 格式响应
            response = {
                "id": "cascade-prd-gen",
                "object": "chat.completion",
                "created": 1234567890,
                "model": data.get('model', 'cascade'),
                "choices": [{
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": response_content
                    },
                    "finish_reason": "stop"
                }]
            }
            
            self._send_json(response)
            
        except Exception as e:
            self._send_error(500, str(e))
    
    def _wait_for_generation(self, prompt: str) -> str:
        """
        等待外部生成 PRD 内容
        实际实现：读取一个请求文件，写入响应文件
        """
        import os
        import time
        
        # 写入请求
        request_file = ".cascade_request.json"
        response_file = ".cascade_response.json"
        
        # 清理旧文件
        if os.path.exists(response_file):
            os.remove(response_file)
        
        # 写入请求
        with open(request_file, 'w', encoding='utf-8') as f:
            json.dump({"prompt": prompt, "timestamp": time.time()}, f)
        
        # 等待响应（最多30秒）
        for _ in range(300):  # 300 * 0.1s = 30s
            if os.path.exists(response_file):
                with open(response_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    os.remove(response_file)
                    return data.get("content", "生成失败")
            time.sleep(0.1)
        
        # 超时，返回默认响应
        return self._generate_fallback(prompt)
    
    def _generate_fallback(self, prompt: str) -> str:
        """默认回退响应（当无法连接到 Cascade 时）"""
        return """# PRD 文档（由模板生成）

## 项目信息
- 需求名称: PRD Agent 自动生成
- 负责人: PM
- 优先级: P0

## 需求背景
本产品旨在解决业务场景中的核心痛点，通过智能化手段提升效率。

## 需求目标
- 核心目标：提升业务效率 30%
- 次要目标：降低人工错误率

## 详细方案
| 模块 | 功能 | 描述 |
|------|------|------|
| 核心模块 | 数据查询 | 支持多维度数据检索 |
| 展示模块 | 可视化 | 图表展示关键指标 |

## 异常处理
- 权限不足：返回统一错误提示
- 数据超时：自动重试机制
- 敏感数据：脱敏处理

## 上线计划
1. 灰度测试（10%用户）
2. 全量发布
3. 监控指标
"""
    
    def _send_json(self, data: dict):
        """发送 JSON 响应"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def _send_error(self, code: int, message: str):
        """发送错误响应"""
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"error": message}).encode())


class CascadeBridge:
    """Cascade 桥接服务"""
    
    def __init__(self, port: int = 11435):
        self.port = port
        self.server = None
        self.thread = None
    
    def start(self):
        """启动服务"""
        self.server = HTTPServer(('127.0.0.1', self.port), CascadeRequestHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        print(f"[CascadeBridge] 服务启动在 http://127.0.0.1:{self.port}")
    
    def stop(self):
        """停止服务"""
        if self.server:
            self.server.shutdown()
            print("[CascadeBridge] 服务已停止")


if __name__ == "__main__":
    bridge = CascadeBridge()
    bridge.start()
    
    # 保持运行
    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        bridge.stop()
