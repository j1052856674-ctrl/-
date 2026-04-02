# PRD Generator - 安装与使用指南

## 环境要求

- Python 3.8+
- D:/anaconda/python.exe（或其他Python环境）

## 快速开始

### 1. 目录结构

```
d:/产品/prd_agent/
├── core/                    # 核心模块
│   ├── base.py              # 模型注册、选择器
│   └── clients.py           # 模型客户端
├── skill/                   # PRD生成Skill
│   ├── prd_agent.py         # 主Agent
│   ├── models/              # 快照模型
│   └── generators/          # 生成器
├── prompts/                 # Prompt配置
├── skill_code.py           # Skill主入口
├── cli.py                   # 命令行入口
├── config.json              # 模型配置
└── README.md               # 使用说明
```

### 2. 配置模型

编辑 `config.json`，将你想使用的模型设为 `enabled: true` 并填写 `api_key`：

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
    },
    {
      "name": "gpt-4",
      "model_type": "cloud",
      "provider": "openai",
      "model_id": "gpt-4",
      "api_key": "sk-xxx",    // 填入你的API Key
      "enabled": true
    }
  ],
  "default_model": "gpt-4"    // 设置默认模型
}
```

### 3. 运行

```bash
D:/anaconda/python.exe cli.py "帮我做一个电商小程序的PRD"
```

---

## 使用方式

### 方式一：命令行交互

```bash
D:/anaconda/python.exe cli.py
```

会进入交互模式，逐步引导完成PRD生成。

### 方式二：一句话生成

```bash
D:/anaconda/python.exe cli.py "帮我做一个电商小程序的PRD"
D:/anaconda/python.exe cli.py "做一个风控系统的PRD"
```

### 方式三：Python代码调用

```python
from skill_code import start, continue_

# 开始PRD生成
result = start('帮我做一个电商小程序')

# 打印初始响应（包含选项）
print(result['message'])

# 选择模式（B = 直接生成）
result = continue_('B')

# 选择模板（1 = 完整模板）
result = continue_('1')

# 查看结果
print(result['message'])
```

---

## 交互式工作流

```
输入产品想法
       ↓
   需求解析 + 显示摘要
       ↓
   模式选择
   A. 市场调研模式 → 竞品分析 → 方案选择
   B. 直接生成模式
       ↓
   模板选择 (1-4)
       ↓
   PRD生成
       ↓
   后续操作:
   - 导出Markdown / 导出HTML
   - 查看原型
   - 版本历史 / 版本对比
   - 修改章节
   - 继续迭代 / 新建PRD
```

---

## 可用命令

在PRD生成完成后，可以输入：

| 命令 | 说明 |
|------|------|
| `导出Markdown` | 导出为 .md 文件 |
| `导出HTML` | 导出为 .html 文件 |
| `查看原型` | 查看交互原型 |
| `版本历史` | 查看历史版本 |
| `对比v1和v2` | 对比两个版本差异 |
| `修改第X章` | 修改指定章节 |
| `新建PRD` | 开始新的PRD |

---

## 常见问题

### 1. 模型连接失败

- 检查模型是否启动（如Ollama）
- 检查 api_base 地址是否正确
- 检查 api_key 是否填写正确

### 2. 生成失败

- 确认模型可用：`curl http://localhost:11434/api/tags`
- 查看错误信息，调整超时设置

### 3. 输出中文乱码

- 确保使用 UTF-8 编码
- Windows cmd 可能需要 `chcp 65001`

---

## 文件输出

生成的PRD会保存在当前目录：
- `{产品名}_PRD.md` - Markdown文档
- `{产品名}_PRD.html` - HTML文档
- `{产品名}_prototype.html` - 交互原型
- `snapshots/` - 版本快照目录