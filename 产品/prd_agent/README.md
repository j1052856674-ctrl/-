# PRD Agent

智能产品需求文档生成器 - 整合自 `product_research_agent` 和 `prd_generation`

## 功能特性

- **一句话生成PRD**: 输入产品描述，自动生成完整的PRD文档
- **多模型支持**: 支持Ollama(本地)、OpenAI、Claude、DeepSeek等
- **PRD三件套**: PRD文档 + 交互原型 + 流程图
- **版本管理**: 自动快照与历史版本管理

## 快速开始

### 1. 安装依赖

```bash
cd prd_agent
pip install -r requirements.txt
```

### 2. 配置模型

编辑 `config.json`，配置你的模型API Key：

```json
{
  "models": [
    {
      "name": "ollama-llama3",
      "model_type": "local",
      "provider": "ollama",
      "model_id": "llama3.1:latest",
      "api_base": "http://localhost:11434",
      "enabled": true
    }
  ]
}
```

### 3. 运行

```bash
python main.py "帮我做一个电商小程序的PRD"
```

## 项目结构

```
prd_agent/
├── core/                    # 核心模块
│   ├── base.py              # 模型注册、选择器
│   └── clients.py           # 模型客户端
├── skill/                   # PRD生成Skill
│   ├── prd_agent.py         # 主Agent
│   ├── models/              # 数据模型
│   └── generators/          # 生成器
├── prompts/                 # Prompt配置
├── main.py                  # CLI入口
└── config.json              # 配置文件
```

## 使用方式

### CLI

```bash
python main.py "产品描述"
```

### Python API

```python
from main import create_skill

skill = create_skill()
result = skill.generate_from_one_sentence("帮我做一个风控系统PRD")
print(result['prd']['markdown'])
```

## 模型支持

| 提供商 | 类型 | 说明 |
|--------|------|------|
| Ollama | 本地 | 需要本地部署Ollama |
| OpenAI | 云端 | 需要API Key |
| Anthropic | 云端 | 需要API Key |
| DeepSeek | 云端 | 需要API Key |
| Aliyun | 云端 | 需要API Key |