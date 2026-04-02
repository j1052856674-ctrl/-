"""
PRD Agent - PRD生成Skill
整合自 prd_generation
"""

import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime

from core import ModelSelector, Message
from .models import ContentType, ContentBlock, Snapshot, SnapshotStore
from .generators import (
    PRDGenerator,
    PrototypeGenerator,
    FlowGenerator
)


class PRDGenerationSkill:
    """
    PRD 生成 Skill - 交互式PRD生成Agent

    使用方式:
        skill = PRDGenerationSkill(model_selector)
        result = skill.generate_from_interaction(user_input)
    """

    def __init__(self, model_selector: ModelSelector):
        self.model_selector = model_selector
        self.prd_gen = PRDGenerator()
        self.prototype_gen = PrototypeGenerator()
        self.flow_gen = FlowGenerator()
        self.snapshot_store = SnapshotStore("./snapshots")

        # 会话状态
        self.session = None

    def generate_from_interaction(self, user_input: str) -> Dict[str, Any]:
        """
        交互式生成 - 根据用户输入自动判断流程

        流程:
        1. 解析用户需求
        2. 询问是否需要市场调研（可选）
        3. 生成推荐方案（可选）
        4. 选择PRD模板
        5. 生成PRD
        6. 支持迭代优化
        """
        # 简化版：直接解析生成
        parsed = self._parse_user_input(user_input)

        # 生成PRD
        return self._generate_prd(parsed)

    def _parse_user_input(self, user_input: str) -> Dict[str, Any]:
        """解析用户输入"""
        # 检测关键信息
        result = {
            "name": user_input[:30] if len(user_input) > 30 else user_input,
            "brief": user_input,
            "product_type": "Data Agent",
            "business_domain": "金融支付",
            "target_users": "业务人员",
            "data_scope": "核心数据",
            "compliance": "权限隔离+审计留痕"
        }

        # 关键词检测
        if "风控" in user_input:
            result["business_domain"] = "支付风控"
            result["target_users"] = "风控专员"
        if "运营" in user_input:
            result["business_domain"] = "运营管理"
            result["target_users"] = "运营人员"
        if "小程序" in user_input or "app" in user_input.lower():
            result["product_type"] = "移动应用"

        return result

    def _generate_prd(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """生成PRD"""
        # 生成内容块
        blocks = self.prd_gen.generate(**params)

        # 尝试使用AI增强（如果有可用模型）
        client = self.model_selector.select()
        if client:
            try:
                enhanced = self._enhance_with_ai(client, params, blocks)
                if enhanced:
                    blocks = enhanced
            except Exception as e:
                print(f"[PRDGenerationSkill] AI增强失败: {e}")

        # 生成原型（模板）
        prototype_block = self.prototype_gen.generate(params.get("product_type", "Data Agent"))

        # 生成流程图（模板）
        flow_blocks = self.flow_gen.generate_all()

        # 创建快照
        version = self.snapshot_store.get_next_version(params["name"])
        snapshot = Snapshot(
            id=str(uuid.uuid4()),
            version=version,
            name=params["name"],
            created_at=datetime.now().isoformat(),
            created_by="skill",
            input_params=params,
            contents={
                ContentType.PRD: blocks,
                ContentType.PROTOTYPE: [prototype_block],
                ContentType.FLOW: flow_blocks
            },
            tags=[]
        )
        self.snapshot_store.save(snapshot)

        # 返回结果
        return {
            "success": True,
            "snapshot_id": snapshot.id,
            "version": version,
            "name": params["name"],
            "prd": {
                "blocks": [b.to_dict() for b in blocks],
                "markdown": self._blocks_to_markdown(blocks)
            },
            "prototype": {
                "html": prototype_block.content
            },
            "flow": {
                "mermaid": [b.content for b in flow_blocks]
            }
        }

    def _enhance_with_ai(self, client, params: Dict, blocks: List[ContentBlock]) -> Optional[List[ContentBlock]]:
        """使用AI增强PRD内容"""
        prompt = f"""请根据以下需求生成完整的产品需求文档（PRD）：

需求名称: {params['name']}
产品类型: {params.get('product_type', 'Data Agent')}
业务领域: {params.get('business_domain', '金融支付')}
目标用户: {params.get('target_users', '业务人员')}
需求描述: {params['brief']}

请按照以下结构输出PRD（Markdown格式）：
1. 项目信息
2. 需求背景
3. 需求目标
4. 需求概述
5. 详细方案
6. 异常处理
7. 上线计划"""

        messages = [
            Message(role="system", content="你是一个专业的产品经理，擅长撰写PRD文档。"),
            Message(role="user", content=prompt)
        ]

        try:
            response = client.chat(messages, max_tokens=4096)
            # 简单处理：将AI生成的内容追加到需求概述
            for block in blocks:
                if block.id == "section_5":
                    block.content += f"\n\n---\n**AI增强内容**:\n{response[:1000]}"
            return blocks
        except Exception as e:
            print(f"[PRDGenerationSkill] AI调用失败: {e}")
            return None

    def _blocks_to_markdown(self, blocks: List[ContentBlock]) -> str:
        """将内容块转换为Markdown"""
        md_lines = [f"# {blocks[0].content.split('**')[1] if '**' in blocks[0].content else 'PRD文档'}\n"]
        for block in blocks[1:]:
            md_lines.append(f"\n## {block.title}\n")
            md_lines.append(block.content)
        return "\n".join(md_lines)

    def generate_from_one_sentence(self, sentence: str) -> Dict[str, Any]:
        """一句话生成PRD"""
        return self.generate_from_interaction(sentence)