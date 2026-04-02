# PRD Generator - Claude Code Skill

智能产品需求文档生成器 - 交互式工作流

## 功能

- **交互式生成**: 引导式交互，逐步确认需求
- **模式选择**: 支持市场调研模式 / 直接生成模式
- **多模板**: 完整模板、简洁模板、行业模板
- **版本管理**: 自动保存历史版本

## 使用方式

### 1. Claude Code 中使用

在 Claude Code 对话中直接调用：

```
你需要生成一个电商小程序的PRD
```

系统会自动引导你完成：
1. 需求确认
2. 模式选择（市场调研/直接生成）
3. 方案确认（如果选择市场调研）
4. 模板选择
5. PRD生成

### 2. Python 代码调用

```python
from skill_code import start, continue_, get_status

# 开始新会话
result = start('帮我做一个电商小程序的PRD')
print(result['message'])

# 继续交互（选择模式）
result = continue_('A')
print(result['message'])

# 继续选择模板
result = continue_('1')
print(result['message'])

# 获取状态
status = get_status()
print(status)
```

### 3. 命令行使用

```bash
python cli.py "帮我做一个电商小程序的PRD"
```

## 工作流

```
用户输入产品想法
       ↓
   需求解析 → 显示摘要
       ↓
   模式选择 (A:市场调研 / B:直接生成)
       ↓
   ┌────────────────────────────────┐
   │  A: 市场调研                    │
   │  - 竞品分析                     │
   │  - 市场规模估算                  │
   │  - 用户画像构建                  │
   │  - 推荐方案选择                  │
   └────────────────────────────────┘
       ↓
   模板选择 (1:完整/2:简洁/3:金融/4:电商)
       ↓
   PRD生成 → 结果展示
       ↓
   迭代优化 (修改/导出/新建)
```

## 配置

编辑 `config.json` 配置模型：

```json
{
  "default_model": "ollama-llama3",
  "models": [
    {
      "name": "ollama-llama3",
      "provider": "ollama",
      "model_id": "llama3.1:latest",
      "enabled": true
    }
  ]
}
```

## 输出格式

生成的PRD包含：
- 项目信息
- 需求背景
- 需求目标
- 需求概述
- 详细方案
- 异常处理
- 上线计划

可选输出：
- 交互原型 (HTML)
- 流程图 (Mermaid)
- 版本快照