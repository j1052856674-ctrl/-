"""
PRD Agent - Claude Code Skill
支持交互式PRD生成的Skill
"""

import json
from typing import Dict, List, Optional, Any
from enum import Enum

from core import ModelSelector, ModelRegistry, ModelType, ModelProvider, ModelConfig
from core.base import Message
from skill import PRDGenerationSkill
from skill.models import ContentBlock, ContentType


class Phase(Enum):
    """交互式工作流阶段"""
    INIT = "init"                      # 初始阶段
    MODE_SELECT = "mode_select"        # 模式选择
    RESEARCH = "research"              # 市场调研
    SCHEMA_SELECT = "schema_select"     # 方案选择
    TEMPLATE_SELECT = "template_select" # 模板选择
    GENERATING = "generating"           # PRD生成中
    DONE = "done"                      # 完成


class Mode(Enum):
    """工作流模式"""
    RESEARCH_FIRST = "research_first"  # 市场调研优先
    DIRECT_GENERATE = "direct_generate" # 直接生成PRD


class PRDSkill:
    """
    PRD Generator Skill - Claude Code Skill

    交互式工作流：
    1. 用户输入产品想法
    2. 询问是否需要市场调研
    3. 根据选择执行（调研模式/直接生成）
    4. 方案确认
    5. 选择PRD模板
    6. 生成PRD
    7. 支持迭代优化
    """

    def __init__(self, model_selector: ModelSelector = None):
        # 初始化模型选择器
        if model_selector is None:
            self.model_selector = self._create_model_selector()
        else:
            self.model_selector = model_selector

        # PRD生成器
        self.prd_skill = PRDGenerationSkill(self.model_selector)

        # 会话状态
        self.session: Optional[Dict] = None

    def _create_model_selector(self) -> ModelSelector:
        """创建模型选择器 - 从配置文件读取"""
        import os

        # 获取脚本所在目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(script_dir, "config.json")

        registry = ModelRegistry()

        # 尝试从配置文件读取
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)

                # 读取模型配置
                models = config.get("models", [])
                default_model = config.get("default_model", "")

                for model_cfg in models:
                    if model_cfg.get("enabled", False):
                        registry.register(ModelConfig(
                            name=model_cfg.get("name", ""),
                            model_type=ModelType(model_cfg.get("model_type", "local")),
                            provider=ModelProvider(model_cfg.get("provider", "ollama")),
                            model_id=model_cfg.get("model_id", ""),
                            api_base=model_cfg.get("api_base"),
                            api_key=model_cfg.get("api_key"),
                            temperature=model_cfg.get("temperature", 0.7),
                            max_tokens=model_cfg.get("max_tokens", 4096),
                            enabled=model_cfg.get("enabled", True)
                        ))

                selector = ModelSelector(registry)

                # 设置默认模型
                if default_model:
                    try:
                        selector.set_default(default_model)
                    except:
                        pass

                print(f"[PRDSkill] 已从配置文件加载模型，默认: {default_model}")
                return selector

            except Exception as e:
                print(f"[PRDSkill] 配置文件读取失败: {e}")

        # 兜盘：使用默认配置（Ollama本地模型）
        print("[PRDSkill] 使用默认模型配置（Ollama）")
        registry.register(ModelConfig(
            name="ollama-llama3",
            model_type=ModelType.LOCAL,
            provider=ModelProvider.OLLAMA,
            model_id="llama3.1:latest",
            api_base="http://localhost:11434",
            temperature=0.7,
            max_tokens=4096,
            enabled=True
        ))

        selector = ModelSelector(registry)
        selector.set_default("ollama-llama3")

        return selector

    def start(self, user_input: str) -> Dict[str, Any]:
        """
        开始新的PRD生成会话

        Args:
            user_input: 用户输入的产品想法或需求描述

        Returns:
            响应字典，包含阶段、消息、选项等
        """
        # 创建新会话
        self.session = {
            "phase": Phase.MODE_SELECT,
            "user_input": user_input,
            "parsed_requirements": self._parse_requirements(user_input),
            "mode": None,
            "research_report": None,
            "selected_schema": None,
            "template": None,
            "result": None
        }

        # 进入模式选择阶段
        return self._handle_mode_select()

    def continue_(self, user_input: str) -> Dict[str, Any]:
        """
        继续当前会话

        Args:
            user_input: 用户的下一步输入

        Returns:
            响应字典
        """
        if not self.session:
            return self.start(user_input)

        phase = self.session["phase"]

        if phase == Phase.MODE_SELECT:
            return self._handle_mode_select_response(user_input)
        elif phase == Phase.SCHEMA_SELECT:
            return self._handle_schema_select_response(user_input)
        elif phase == Phase.TEMPLATE_SELECT:
            return self._handle_template_select_response(user_input)
        elif phase == Phase.DONE:
            return self._handle_iteration(user_input)
        else:
            return {"error": f"未知阶段: {phase}"}

    def _parse_requirements(self, user_input: str) -> Dict[str, Any]:
        """解析用户需求"""
        # 使用AI辅助解析
        client = self.model_selector.select()
        if client:
            prompt = f"""请从以下产品描述中提取关键信息，返回JSON格式：
{{
    "name": "产品名称",
    "brief": "一句话描述",
    "product_type": "产品类型",
    "business_domain": "业务领域",
    "target_users": "目标用户",
    "data_scope": "数据范围",
    "compliance": "合规要求"
}}

产品描述：{user_input}

请只返回JSON，不要其他内容。"""

            try:
                response = client.chat([
                    Message(role="system", content="你是一个JSON解析器，请提取产品需求关键信息。"),
                    Message(role="user", content=prompt)
                ], max_tokens=500)

                # 简单解析JSON
                import re
                json_match = re.search(r'\{[\s\S]*\}', response)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass

        # 兜盘：关键词匹配
        result = {
            "name": user_input[:30] if len(user_input) > 30 else user_input,
            "brief": user_input,
            "product_type": "Data Agent",
            "business_domain": "金融支付",
            "target_users": "业务人员",
            "data_scope": "核心数据",
            "compliance": "权限隔离+审计留痕"
        }

        if "风控" in user_input:
            result["business_domain"] = "支付风控"
            result["target_users"] = "风控专员"
        if "电商" in user_input:
            result["product_type"] = "电商平台"
        if "小程序" in user_input:
            result["product_type"] = "微信小程序"

        return result

    def _handle_mode_select(self) -> Dict[str, Any]:
        """进入模式选择阶段"""
        req = self.session["parsed_requirements"]

        message = f"""我理解您的产品需求是：

**产品名称**: {req.get('name', '未命名')}
**产品类型**: {req.get('product_type', 'Data Agent')}
**业务领域**: {req.get('business_domain', '金融支付')}
**目标用户**: {req.get('target_users', '业务人员')}
**需求描述**: {req.get('brief', '')}

---

请问您需要哪种方式生成PRD？

**A. 市场调研模式**
先进行竞品分析、市场规模估算、用户画像构建，再生成PRD
（适合新产品方向不确定、需要市场验证的场景）

**B. 直接生成模式**
需求已明确，直接生成产品需求文档
（适合需求清晰、需要快速输出PRD的场景）

请回复 A 或 B，或直接输入您的选择。"""

        return {
            "phase": Phase.MODE_SELECT.value,
            "message": message,
            "options": ["A. 市场调研模式", "B. 直接生成模式"]
        }

    def _handle_mode_select_response(self, user_input: str) -> Dict[str, Any]:
        """处理模式选择响应"""
        user_input_lower = user_input.lower().strip()

        if "a" in user_input_lower or "市场调研" in user_input:
            self.session["mode"] = Mode.RESEARCH_FIRST
            return self._do_research()
        else:
            self.session["mode"] = Mode.DIRECT_GENERATE
            return self._handle_schema_select()

    def _do_research(self) -> Dict[str, Any]:
        """执行市场调研"""
        self.session["phase"] = Phase.RESEARCH

        req = self.session["parsed_requirements"]

        # 调用AI进行市场调研
        client = self.model_selector.select()
        if not client:
            return {"error": "没有可用的模型，请检查配置"}

        prompt = f"""请为以下产品进行市场调研分析：

产品名称: {req.get('name', '')}
产品类型: {req.get('product_type', '')}
业务领域: {req.get('business_domain', '')}
目标用户: {req.get('target_users', '')}

请提供：
1. **竞品分析** - 列出3-5个主要竞品及其特点
2. **市场规模** - 估算当前市场容量（可用"较大/中等/较小"描述）
3. **用户画像** - 目标用户的典型特征
4. **市场机会** - 当前市场的机会点

请用结构化方式输出。"""

        try:
            research_report = client.chat([
                Message(role="system", content="你是一位专业的市场分析师。"),
                Message(role="user", content=prompt)
            ], max_tokens=2000)

            self.session["research_report"] = research_report
            self.session["phase"] = Phase.SCHEMA_SELECT

            message = f"""**市场调研完成**\n\n{research_report}\n\n---\n\n**基于以上分析，为您提供以下方案选择：**\n\n"""

            # 生成方案选项
            suggestions = self._generate_suggestions(req, research_report)
            self.session["suggestions"] = suggestions

            for i, s in enumerate(suggestions):
                message += f"**方案{i+1}**: {s['name']}\n{s['desc']}\n\n"

            message += '请选择方案（回复方案编号或"自定义"），或直接描述您的想法。'

            return {
                "phase": Phase.SCHEMA_SELECT.value,
                "message": message,
                "options": [f"方案{i+1}: {s['name']}" for i, s in enumerate(suggestions)] + ["自定义方案"]
            }
        except Exception as e:
            return {"error": f"市场调研失败: {str(e)}"}

    def _generate_suggestions(self, req: Dict, research: str) -> List[Dict]:
        """生成推荐方案"""
        product_type = req.get("product_type", "产品")
        target_users = req.get("target_users", "用户")

        return [
            {
                "name": f"面向{target_users}的{product_type}",
                "desc": f"以用户体验为核心，提供简洁易用的界面和流程"
            },
            {
                "name": f"企业级{product_type}",
                "desc": f"强调数据安全和合规，适合企业部署"
            },
            {
                "name": f"轻量版{product_type}",
                "desc": f"快速上线，核心功能优先，后续迭代"
            }
        ]

    def _handle_schema_select(self) -> Dict[str, Any]:
        """方案确认后进入模板选择"""
        self.session["phase"] = Phase.TEMPLATE_SELECT

        message = """**请选择PRD模板类型：**

1. **完整模板** (11章) - 适合复杂产品，全面详细
   包含：项目信息、版本记录、需求背景、需求目标、需求概述、详细方案、流程图、异常处理、数据埋点、上线计划、附录

2. **简洁模板** (6章) - 适合快速验证，精简核心
   包含：项目信息、需求概述、详细方案、异常处理、上线计划、附录

3. **行业模板** - 根据行业特点定制
   - 金融模板：强调合规、风控、审计
   - 电商模板：强调交易、库存、用户
   - 移动模板：强调交互、体验、性能

请回复 1、2、3 或具体行业（如"金融"）。"""

        return {
            "phase": Phase.TEMPLATE_SELECT.value,
            "message": message,
            "options": ["1. 完整模板", "2. 简洁模板", "3. 金融模板", "4. 电商模板"]
        }

    def _handle_schema_select_response(self, user_input: str) -> Dict[str, Any]:
        """处理方案选择响应"""
        # 记录用户确认的方案
        self.session["selected_schema"] = user_input

        # 进入模板选择
        return self._handle_schema_select()

    def _handle_template_select_response(self, user_input: str) -> Dict[str, Any]:
        """处理模板选择响应"""
        # 解析模板选择
        template_id = "full"
        if "2" in user_input or "简洁" in user_input:
            template_id = "simple"
        elif "3" in user_input or "金融" in user_input:
            template_id = "finance"
        elif "4" in user_input or "电商" in user_input:
            template_id = "ecommerce"

        self.session["template"] = template_id
        self.session["phase"] = Phase.GENERATING

        # 生成PRD
        return self._generate_prd()

    def _generate_prd(self) -> Dict[str, Any]:
        """生成PRD文档"""
        try:
            # 调用PRD生成器
            req = self.session["parsed_requirements"]
            template_id = self.session.get("template", "full")

            # 添加模板信息到参数
            req["template_id"] = template_id

            # 生成
            result = self.prd_skill.generate_from_interaction(
                f"{req.get('brief', '')} (模板:{template_id})"
            )

            if result.get("success"):
                self.session["result"] = result
                self.session["phase"] = Phase.DONE

                prd_content = result.get("prd", {}).get("markdown", "")[:1000]

                return {
                    "phase": Phase.DONE.value,
                    "message": f"""**✓ PRD生成完成！**\n\n---\n\n**{req.get('name', '产品')}** (v{result.get('version', '1')})\n\n**PRD内容预览：**\n\n{prd_content}...\n\n---\n\n**您可以进行以下操作：**

- **修改章节**: 指定要修改的章节和内容
- **添加功能**: 描述需要添加的新功能
- **调整深度**: 要求增加或减少某个章节的详细程度
- **导出文档**: 导出为Markdown/HTML格式
- **重新开始**: 输入新的产品想法开始新的PRD

请告诉我您想做什么？""",
                    "options": ["导出Markdown", "导出HTML", "修改章节", "继续迭代"],
                    "result": result
                }
            else:
                return {"error": "PRD生成失败"}
        except Exception as e:
            return {"error": f"生成失败: {str(e)}"}

    def _handle_iteration(self, user_input: str) -> Dict[str, Any]:
        """处理迭代请求"""
        user_input_lower = user_input.lower()

        if "导出" in user_input or "download" in user_input:
            return self._export_prd(user_input)
        elif "修改" in user_input or "调整" in user_input:
            return self._modify_prd(user_input)
        elif "原型" in user_input or "preview" in user_input_lower:
            return self._show_prototype()
        elif "历史" in user_input or "版本" in user_input_lower:
            return self._show_version_history()
        elif "对比" in user_input or "diff" in user_input_lower:
            return self._compare_versions(user_input)
        elif "重新" in user_input or "新" in user_input:
            return self.start(user_input)
        else:
            return {
                "phase": Phase.DONE.value,
                "message": "请告诉我您想做什么？",
                "options": ["导出Markdown", "导出HTML", "查看原型", "版本历史", "修改章节", "继续迭代", "新建PRD"]
            }

    def _export_prd(self, user_input: str) -> Dict[str, Any]:
        """导出PRD"""
        result = self.session.get("result", {})
        prd_data = result.get("prd", {})
        name = self.session.get("parsed_requirements", {}).get("name", "PRD")

        if "markdown" in user_input.lower() or "md" in user_input.lower():
            # Markdown导出
            markdown_content = prd_data.get("markdown", "")

            # 保存到文件
            filename = f"{name}_PRD.md"
            try:
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(markdown_content)
                return {
                    "phase": Phase.DONE.value,
                    "message": f"**Markdown导出成功！**\n\n文件已保存到：`{filename}`\n\n```markdown\n{markdown_content[:500]}...\n```",
                    "export_format": "markdown",
                    "filename": filename
                }
            except Exception as e:
                return {"error": f"保存失败: {str(e)}"}

        elif "html" in user_input.lower():
            # HTML导出
            html_content = self._generate_html(prd_data.get("blocks", []))

            filename = f"{name}_PRD.html"
            try:
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(html_content)
                return {
                    "phase": Phase.DONE.value,
                    "message": f"**HTML导出成功！**\n\n文件已保存到：`{filename}`\n\n可以浏览器打开查看。",
                    "export_format": "html",
                    "filename": filename
                }
            except Exception as e:
                return {"error": f"保存失败: {str(e)}"}

        else:
            return {
                "phase": Phase.DONE.value,
                "message": "请选择导出格式：\n- 导出Markdown\n- 导出HTML",
                "options": ["导出Markdown", "导出HTML"]
            }

    def _generate_html(self, blocks: List[Dict]) -> str:
        """生成HTML格式的PRD"""
        html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PRD 文档</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
        .prose { max-width: 80ch; margin: 0 auto; }
        .prose h1 { font-size: 2em; font-weight: bold; margin: 1em 0; }
        .prose h2 { font-size: 1.5em; font-weight: bold; margin: 0.8em 0; }
        .prose h3 { font-size: 1.2em; font-weight: bold; margin: 0.5em 0; }
        .prose table { border-collapse: collapse; width: 100%; margin: 1em 0; }
        .prose th, .prose td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        .prose th { background: #f5f5f5; }
        pre { background: #f5f5f5; padding: 1em; overflow-x: auto; }
    </style>
</head>
<body class="bg-gray-50 min-h-screen py-8">
    <div class="container mx-auto px-4">
        <div class="bg-white rounded-lg shadow-lg p-8">
            <div class="prose">
"""

        for block in blocks:
            title = block.get("title", "")
            content = block.get("content", "")
            block_type = block.get("type", "section")

            html += f'                <h2>{title}</h2>\n'

            if block_type == "table":
                # 简单处理：直接输出pre标签
                html += f'                <pre>{content}</pre>\n'
            else:
                # 换行处理
                content_html = content.replace("\n", "<br>")
                html += f'                <p>{content_html}</p>\n'

        html += """            </div>
        </div>
    </div>
</body>
</html>"""

        return html

    def _modify_prd(self, user_input: str) -> Dict[str, Any]:
        """修改PRD"""
        result = self.session.get("result", {})
        blocks = result.get("prd", {}).get("blocks", [])

        # 解析用户想要修改哪个章节
        # 例如："修改详细方案" 或 "添加第6章"
        user_input_lower = user_input.lower()

        # 尝试识别目标章节
        target_chapter = None
        if "项目信息" in user_input or "1" in user_input:
            target_chapter = "section_1"
        elif "版本记录" in user_input or "2" in user_input:
            target_chapter = "section_2"
        elif "需求背景" in user_input or "3" in user_input:
            target_chapter = "section_3"
        elif "需求目标" in user_input or "4" in user_input:
            target_chapter = "section_4"
        elif "需求概述" in user_input or "5" in user_input:
            target_chapter = "section_5"
        elif "详细方案" in user_input or "6" in user_input:
            target_chapter = "section_6"
        elif "流程图" in user_input or "7" in user_input:
            target_chapter = "section_7"
        elif "异常" in user_input or "8" in user_input:
            target_chapter = "section_8"
        elif "数据埋点" in user_input or "9" in user_input:
            target_chapter = "section_9"
        elif "上线" in user_input or "10" in user_input:
            target_chapter = "section_10"
        elif "附录" in user_input or "11" in user_input:
            target_chapter = "section_11"

        # 提取修改内容
        instruction = user_input

        # 调用AI进行修改
        client = self.model_selector.select()
        if not client:
            return {"error": "没有可用的模型"}

        # 找到对应的内容块
        target_block = None
        for block in blocks:
            if block.get("id") == target_chapter:
                target_block = block
                break

        if not target_block:
            # 如果没找到具体章节，让用户选择
            return {
                "phase": Phase.DONE.value,
                "message": "请指定要修改的章节编号：\n\n" + "\n".join([f"{i+1}. {b.get('title', '')}" for i, b in enumerate(blocks)]),
                "options": [f"{i+1}. {b.get('title', '')}" for i, b in enumerate(blocks)]
            }

        try:
            # 调用AI修改
            old_content = target_block.get("content", "")
            prompt = f"""请根据以下指令修改PRD内容：

原始内容：
{old_content}

修改指令：
{instruction}

请直接输出修改后的内容，不要其他解释。"""

            new_content = client.chat([
                Message(role="system", content="你是一位专业的产品经理，擅长修改PRD文档。"),
                Message(role="user", content=prompt)
            ], max_tokens=2000)

            # 更新内容
            target_block["content"] = new_content

            return {
                "phase": Phase.DONE.value,
                "message": f"**✓ {target_block.get('title', '章节')} 已修改**\n\n---\n\n**修改后内容：**\n\n{new_content[:800]}...\n\n---\n\n请问还有其他需要修改的吗？",
                "modified": True,
                "chapter": target_block.get("title", "")
            }
        except Exception as e:
            return {"error": f"修改失败: {str(e)}"}

    def get_status(self) -> Dict[str, Any]:
        """获取当前会话状态"""
        if not self.session:
            return {"status": "no_session"}

        return {
            "phase": self.session.get("phase", "").value if self.session.get("phase") else "",
            "mode": self.session.get("mode", "").value if self.session.get("mode") else "",
            "user_input": self.session.get("user_input", ""),
            "has_result": self.session.get("result") is not None
        }

    def _show_prototype(self) -> Dict[str, Any]:
        """显示交互原型"""
        result = self.session.get("result", {})
        prototype_data = result.get("prototype", {})

        html_content = prototype_data.get("html", "")
        name = self.session.get("parsed_requirements", {}).get("name", "PRD")

        # 保存为HTML文件
        filename = f"{name}_prototype.html"
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(html_content)

            return {
                "phase": Phase.DONE.value,
                "message": f"""**✓ 交互原型已生成！**

文件保存到：`{filename}`

请在浏览器中打开查看交互原型效果。

原型包含：
- 首页/查询页面
- 历史记录
- 底部状态栏

您可以：
- 在浏览器中查看完整交互效果
- 导出为PDF分享
- 继续其他操作""",
                "prototype_file": filename,
                "preview_html": html_content[:500] + "..."
            }
        except Exception as e:
            return {"error": f"生成原型失败: {str(e)}"}

    def _show_version_history(self) -> Dict[str, Any]:
        """显示版本历史"""
        from skill.models import SnapshotStore

        name = self.session.get("parsed_requirements", {}).get("name", "")

        # 创建快照存储器
        store = SnapshotStore("./snapshots")

        # 获取历史
        history = store.get_history(name)

        if not history:
            return {
                "phase": Phase.DONE.value,
                "message": "暂无版本历史记录。这是您第一次生成该产品的PRD。"
            }

        # 格式化历史
        history_text = f"**{name} 版本历史**\n\n"
        history_text += "| 版本 | 创建时间 | 操作 |\n"
        history_text += "|------|----------|------|\n"

        for snapshot in sorted(history, key=lambda s: s.version, reverse=True):
            history_text += f"| v{snapshot.version} | {snapshot.created_at[:19]} | 查看 | \n"

        history_text += "\n---\n\n请输入要查看的版本号（如：v1）或输入对比两个版本（如：对比v1和v2）"

        return {
            "phase": Phase.DONE.value,
            "message": history_text,
            "versions": [{"version": s.version, "created_at": s.created_at} for s in history]
        }

    def _compare_versions(self, user_input: str) -> Dict[str, Any]:
        """对比版本差异"""
        from skill.models import SnapshotStore

        name = self.session.get("parsed_requirements", {}).get("name", "")

        # 解析版本号
        import re
        versions = re.findall(r'v(\d+)', user_input)

        if len(versions) < 2:
            # 需要用户提供两个版本
            return {
                "phase": Phase.DONE.value,
                "message": "请输入要对比的两个版本号，格式如：对比v1和v2"
            }

        v1 = int(versions[0])
        v2 = int(versions[1])

        # 获取快照
        store = SnapshotStore("./snapshots")
        history = store.get_history(name)

        snapshot_v1 = next((s for s in history if s.version == v1), None)
        snapshot_v2 = next((s for s in history if s.version == v2), None)

        if not snapshot_v1 or not snapshot_v2:
            return {"error": "版本不存在"}

        # 对比内容
        diff_text = f"**版本对比: v{v1} vs v{v2}**\n\n"

        # 对比PRD内容
        prd_blocks_v1 = snapshot_v1.get_content_by_type(ContentType.PRD)
        prd_blocks_v2 = snapshot_v2.get_content_by_type(ContentType.PRD)

        # 简单对比：检查哪些章节有变化
        changed_chapters = []
        for block_v1 in prd_blocks_v1:
            block_v2 = next((b for b in prd_blocks_v2 if b.id == block_v1.id), None)
            if block_v2 and block_v1.hash != block_v2.hash:
                changed_chapters.append(block_v1.title)

        if changed_chapters:
            diff_text += "**有变化的章节：**\n"
            for chapter in changed_chapters:
                diff_text += f"- {chapter}\n"
        else:
            diff_text += "两个版本内容相同。\n"

        diff_text += "\n---\n\n您可以：\n- 查看具体版本内容\n- 恢复到某个版本\n- 继续其他操作"

        return {
            "phase": Phase.DONE.value,
            "message": diff_text,
            "changed_chapters": changed_chapters
        }


# 全局实例
_global_skill: Optional[PRDSkill] = None


def get_skill() -> PRDSkill:
    """获取全局Skill实例"""
    global _global_skill
    if _global_skill is None:
        _global_skill = PRDSkill()
    return _global_skill


def start(user_input: str) -> Dict[str, Any]:
    """开始新会话"""
    return get_skill().start(user_input)


def continue_(user_input: str) -> Dict[str, Any]:
    """继续会话"""
    return get_skill().continue_(user_input)


def get_status() -> Dict[str, Any]:
    """获取状态"""
    return get_skill().get_status()