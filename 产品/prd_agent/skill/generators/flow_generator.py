"""
PRD Agent - 流程图生成器
"""

from typing import List
from ..models import ContentBlock


class FlowGenerator:
    """流程图生成器"""

    def generate_all(self) -> List[ContentBlock]:
        """生成所有类型的流程图"""
        return [
            self.generate("business"),
            self.generate("system"),
            self.generate("data")
        ]

    def generate(self, flow_type: str) -> ContentBlock:
        """生成指定类型的流程图"""
        if flow_type == "business":
            return self._generate_business_flow()
        elif flow_type == "system":
            return self._generate_system_flow()
        elif flow_type == "data":
            return self._generate_data_flow()
        else:
            return self._generate_business_flow()

    def _generate_business_flow(self) -> ContentBlock:
        mermaid = """```mermaid
graph LR
    A[用户输入] --> B{语义理解}
    B -->|成功| C[权限校验]
    B -->|失败| D[提示修正]
    C --> E[数据查询]
    E --> F[结果加工]
    F --> G[可视化展示]
    G --> H[用户反馈]
```"""

        return ContentBlock(
            id="flow_business",
            type="flow",
            title="业务流程图",
            content=mermaid,
            metadata={"format": "mermaid", "flow_type": "business"}
        )

    def _generate_system_flow(self) -> ContentBlock:
        mermaid = """```mermaid
sequenceDiagram
    participant U as 前端
    participant A as API网关
    participant P as 权限中心
    participant Q as 查询引擎
    participant D as 数据仓库

    U->>A: 提交查询请求
    A->>P: 校验权限
    P-->>A: 权限校验通过
    A->>Q: 转发查询
    Q->>D: 执行SQL
    D-->>Q: 返回结果
    Q-->>A: 查询结果
    A-->>U: 返回展示数据
```"""

        return ContentBlock(
            id="flow_system",
            type="flow",
            title="系统时序图",
            content=mermaid,
            metadata={"format": "mermaid", "flow_type": "system"}
        )

    def _generate_data_flow(self) -> ContentBlock:
        mermaid = """```mermaid
graph TD
    A[数据源] --> B[ETL处理]
    B --> C{数据质量检查}
    C -->|通过| D[数据仓库]
    C -->|失败| E[异常告警]
    D --> F[指标计算]
    F --> G[指标服务]
    G --> H[应用层]
```"""

        return ContentBlock(
            id="flow_data",
            type="flow",
            title="数据血缘图",
            content=mermaid,
            metadata={"format": "mermaid", "flow_type": "data"}
        )