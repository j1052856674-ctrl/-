"""
PRD Agent - PRD生成器
"""

from typing import Dict, List
from ..models import ContentBlock


class PRDGenerator:
    """PRD文档生成器"""

    SECTIONS = [
        ("1", "项目信息", "section"),
        ("2", "版本记录", "table"),
        ("3", "需求背景", "section"),
        ("4", "需求目标", "table"),
        ("5", "需求概述", "section"),
        ("6", "详细方案", "table"),
        ("7", "流程图", "diagram"),
        ("8", "异常处理", "table"),
        ("9", "数据埋点", "table"),
        ("10", "上线计划", "section"),
        ("11", "附录", "section"),
    ]

    def generate(self, **params) -> List[ContentBlock]:
        blocks = []
        blocks.append(self._generate_project_info(params))
        blocks.append(self._generate_version_record())
        blocks.append(self._generate_background(params))
        blocks.append(self._generate_objectives())
        blocks.append(self._generate_overview(params))
        blocks.extend(self._generate_detailed_solution(params))
        blocks.append(self._generate_flow_section())
        blocks.append(self._generate_exception_handling())
        blocks.append(self._generate_tracking())
        blocks.append(self._generate_launch_plan())
        blocks.append(self._generate_appendix())
        return blocks

    def _generate_project_info(self, params: Dict) -> ContentBlock:
        content = f"""**需求名称**: {params.get('name', '未命名')}

**一句话背景**: {params.get('brief', '')}

**产品类型**: {params.get('product_type', 'Data Agent')}

**业务领域**: {params.get('business_domain', '金融支付')}

**目标用户**: {params.get('target_users', '业务人员')}

**数据范围**: {params.get('data_scope', '核心数据')}

**合规要求**: {params.get('compliance', '权限隔离+审计留痕')}"""

        return ContentBlock(
            id="section_1", type="section", title="1. 项目信息",
            content=content, metadata={"editable": True}
        )

    def _generate_version_record(self) -> ContentBlock:
        from datetime import datetime
        content = f"""| 版本 | 日期 | 作者 | 变更说明 |
|------|------|------|----------|
| v0.1 | {datetime.now().strftime('%Y-%m-%d')} | PM | 初稿创建 |"""

        return ContentBlock(
            id="section_2", type="table", title="2. 版本记录",
            content=content, metadata={"editable": True}
        )

    def _generate_background(self, params: Dict) -> ContentBlock:
        target_users = params.get('target_users', '业务人员')
        business_domain = params.get('business_domain', '金融支付')
        brief = params.get('brief', '')

        content = f"""**现状痛点**:
当前 {target_users} 在处理 {business_domain} 业务时，缺乏高效的数据分析工具，主要依赖人工查询和Excel处理。

**业务目标**:
{brief}

**用户价值**:
- 提升 {target_users} 的工作效率
- 降低人为操作失误风险
- 提供统一的数据口径"""

        return ContentBlock(
            id="section_3", type="section", title="3. 需求背景",
            content=content, metadata={"editable": True}
        )

    def _generate_objectives(self) -> ContentBlock:
        content = """| 目标类型 | 目标描述 | 衡量指标 | 目标值 |
|----------|----------|----------|--------|
| 核心目标 | 查询响应效率 | 平均响应时间 | ≤ 5秒 |
| 核心目标 | 需求覆盖率 | 支持查询类型占比 | ≥ 85% |
| 核心目标 | 结果准确率 | 数据准确性 | ≥ 99% |
| 次要目标 | 用户满意度 | NPS评分 | ≥ 4.0 |"""

        return ContentBlock(
            id="section_4", type="table", title="4. 需求目标",
            content=content, metadata={"editable": True}
        )

    def _generate_overview(self, params: Dict) -> ContentBlock:
        product_type = params.get('product_type', 'Data Agent')
        target_users = params.get('target_users', '业务人员')
        data_scope = params.get('data_scope', '核心数据')

        content = f"""**产品定位**:
面向 {target_users} 的智能 {product_type} 平台。

**核心功能**:
1. 自然语言查询 - 用户用日常语言描述需求
2. 智能分析引擎 - 内置 {data_scope} 领域的专业知识
3. 可视化展示 - 自动生成图表和归因分析
4. 权限管控 - 金融级数据安全与合规

**用户场景**:
- 日常业务数据查询
- 异常数据排查分析
- 周期性报表生成

**非目标（本期不做）**:
- 复杂机器学习模型训练
- 跨系统数据集成"""

        return ContentBlock(
            id="section_5", type="section", title="5. 需求概述",
            content=content, metadata={"editable": True}
        )

    def _generate_detailed_solution(self, params: Dict) -> List[ContentBlock]:
        compliance = params.get('compliance', '权限隔离+审计留痕')

        block_1 = ContentBlock(
            id="section_6.1", type="table", title="6.1 智能问数",
            content="""| 一级模块 | 二级功能 | 描述 |
|----------|----------|------|
| 智能问数 | 自然语言输入 | 支持用户用自然语言描述数据需求，智能提示自动补全 |
| 智能问数 | 语义理解引擎 | 将自然语言转换为结构化查询，实体识别+意图识别 |
| 智能问数 | 结果展示 | 以最适合的形式展示查询结果（KPI卡片/图表/表格） |""",
            metadata={"editable": True}
        )

        block_2 = ContentBlock(
            id="section_6.2", type="table", title="6.2 权限管理",
            content=f"""| 一级模块 | 二级功能 | 描述 |
|----------|----------|------|
| 权限管理 | 数据权限控制 | 基于角色的数据访问控制，按部门隔离数据可见范围，{compliance} |
| 权限管理 | 操作审计 | 记录所有数据查询操作，审计日志保留180天 |""",
            metadata={"editable": True}
        )

        return [block_1, block_2]

    def _generate_flow_section(self) -> ContentBlock:
        content = """**业务流程图**:
用户输入 → 语义理解 → 权限校验 → 数据查询 → 结果加工 → 可视化展示

**系统时序图**:
前端 → API Gateway → 权限中心 → 查询引擎 → 数据仓库

详见独立流程图文档（Mermaid格式）。"""

        return ContentBlock(
            id="section_7", type="diagram", title="7. 流程图",
            content=content, metadata={"has_mermaid": True}
        )

    def _generate_exception_handling(self) -> ContentBlock:
        content = """| 异常场景 | 触发条件 | 处理方式 | 用户提示 |
|----------|----------|----------|----------|
| 权限不足 | 用户请求无权限的数据 | 拒绝查询，提示可申请权限 | "您暂无此数据访问权限" |
| 数据超时 | 查询响应超过30秒 | 返回超时提示 | "查询超时，请缩小查询范围" |
| 敏感字段 | 查询包含PII字段 | 自动脱敏展示 | "已自动脱敏敏感信息" |
| 数据不存在 | 查询结果为空 | 提示无数据 | "未找到符合条件的数据" |
| 系统异常 | 服务内部错误 | 记录日志，返回友好提示 | "系统繁忙，请稍后重试" |"""

        return ContentBlock(
            id="section_8", type="table", title="8. 异常处理",
            content=content, metadata={"editable": True}
        )

    def _generate_tracking(self) -> ContentBlock:
        content = """| 埋点事件 | 触发时机 | 属性字段 | 用途 |
|----------|----------|----------|------|
| query_submit | 用户提交查询 | query_text, user_id | 统计查询量 |
| query_success | 查询成功返回 | duration, result_count | 性能监控 |
| query_fail | 查询失败 | error_type, error_msg | 错误分析 |
| page_view | 页面访问 | page_name, referrer | 流量分析 |"""

        return ContentBlock(
            id="section_9", type="table", title="9. 数据埋点",
            content=content, metadata={"editable": True}
        )

    def _generate_launch_plan(self) -> ContentBlock:
        content = """**上线阶段**:

| 阶段 | 时间 | 范围 | 目标 |
|------|------|------|------|
| 内测 | T+2周 | 产品+开发团队 | 功能完整性验证 |
| 灰度 | T+3周 | 5%目标用户 | 稳定性验证 |
| 全量 | T+4周 | 100%用户 | 正式交付 |

**回滚策略**:
- 监控指标：错误率>1% 或 响应时间>10秒 触发自动回滚
- 回滚时间：5分钟内恢复上一版本"""

        return ContentBlock(
            id="section_10", type="section", title="10. 上线计划",
            content=content, metadata={"editable": True}
        )

    def _generate_appendix(self) -> ContentBlock:
        content = """**术语表**:
- Data Agent: 智能数据问答助手
- PII: 个人身份信息
- KPI: 关键绩效指标
- DPD: 逾期天数

**参考资料**:
- 行业竞品分析报告
- 用户调研访谈记录"""

        return ContentBlock(
            id="section_11", type="section", title="11. 附录",
            content=content, metadata={"editable": True}
        )