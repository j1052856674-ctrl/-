# PRD自动生成Agent - 技术方案

**版本**: v1.0  
**日期**: 2026-04-02  
**目标**: 构建自动化生成产品PRD的Web应用及Claude Skill

---

## 一、目标概述

### 1.1 产品愿景

打造一个能够**自动化生成高质量产品需求文档(PRD)**的AI Agent，输出形式包括：
- Web应用（前后端分离，支持浏览器访问）
- Claude Code Skill（可在Claude Code中直接调用）

### 1.2 核心能力

| 能力 | 描述 |
|------|------|
| **需求理解** | 理解用户输入的产品想法、需求描述 |
| **交互式工作流** | 引导式交互，支持模式选择、方案确认、模板选择 |
| **市场调研** | 可选功能，输出竞品分析、市场规模、用户画像、趋势分析 |
| **推荐方案生成** | 基于市场调研生成多个产品方案供用户选择 |
| **结构化输出** | 生成标准化的PRD文档（产品概述、功能规格、非功能需求、UI交互等） |
| **多轮优化** | 支持用户反馈迭代优化PRD内容 |
| **多格式导出** | 支持Markdown、PDF、Confluence格式导出 |
| **模板管理** | 支持PRD模板的创建、编辑、选择 |

---

## 二、现有项目分析

### 2.1 当前状态

```
product_research_agent/
├── core/
│   ├── base.py           # 模型注册、选择器
│   ├── agent.py          # 通用调研Agent
│   ├── local_clients.py  # 本地模型客户端
│   ├── cloud_clients.py  # 云端模型客户端
│   └── config_loader.py  # 配置加载
├── web_ui.py             # Flask单文件Web（内嵌HTML）
├── main.py               # CLI入口
└── config.example.json   # 配置模板
```

### 2.2 核心能力

- 多模型支持（Ollama、OpenAI、Claude、DeepSeek等）
- 通用产品调研（市场分析、竞品调研、用户研究、产品定位）
- 基础对话和任务执行

### 2.3 存在差距

| 维度 | 现状 | 目标 | 差距 |
|------|------|------|------|
| Agent能力 | 通用调研 | PRD自动生成 | 缺少PRD专项处理 |
| 工作流 | 单轮对话 | 多阶段生成 | 缺少流程编排 |
| 输出格式 | 自由文本 | 结构化PRD | 缺少模板系统 |
| Web架构 | Flask单文件 | 前后端分离 | 需重构 |
| Claude Skill | 无 | 可调用 | 需全新开发 |

---

## 三、架构设计

### 3.1 整体架构

```
┌────────────────────────────────────────────────────────────────────┐
│                         客户端层                                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                │
│  │  Web浏览器   │  │Claude Code  │  │  REST API   │                │
│  └─────────────┘  └─────────────┘  └─────────────┘                │
└────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│                         API网关层                                   │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │                    FastAPI 后端服务                          │  │
│  │  - 认证授权    - 请求校验    - 限流控制    - 日志记录        │  │
│  └─────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   用户服务层     │  │   PRD服务层     │  │  公共组件层     │
│  - 用户管理      │  │  - PRD生成      │  │  - 模型管理     │
│  - 项目管理      │  │  - 模板引擎     │  │  - 日志服务     │
│  - 权限控制      │  │  - 导出管理     │  │  - 缓存服务     │
└─────────────────┘  └─────────────────┘  └─────────────────┘
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│                         模型接入层                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │   本地模型    │  │   云端模型    │  │   模型编排    │             │
│  │ Ollama       │  │ OpenAI       │  │ 路由选择      │             │
│  │ LlamaCpp     │  │ Claude       │  │ 质量评估      │             │
│  │              │  │ DeepSeek     │  │              │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
└────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│                         数据持久层                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │ PostgreSQL   │  │   Redis      │  │   MinIO      │             │
│  │ 主数据存储    │  │  会话缓存    │  │ 文件存储     │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
└────────────────────────────────────────────────────────────────────┘
```

### 3.2 技术选型

| 层级 | 技术选型 | 理由 |
|------|----------|------|
| **后端框架** | FastAPI | 高性能、自动API文档、异步支持 |
| **ORM** | SQLAlchemy 2.0 | 类型安全、异步支持 |
| **数据库** | PostgreSQL | 成熟稳定、JSON支持 |
| **缓存** | Redis | 会话存储、限流 |
| **前端框架** | Vue3 + Element Plus | 组件丰富、易上手 |
| **状态管理** | Pinia | Vue3官方推荐 |
| **HTTP客户端** | Axios | 广泛使用、拦截器支持 |
| **部署** | Docker + Nginx | 容器化、自动部署 |

---

## 四、模块详细设计

### 4.1 PRD生成引擎

#### 4.1.1 交互式工作流设计

根据用户需求，将整体流程拆分为两个阶段，支持用户灵活选择：

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           交互式工作流                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │                         阶段一：需求理解                             │    │
│  │  ┌────────────────────────────────────────────────────────────┐   │    │
│  │  │  用户输入产品想法/需求描述                                   │   │    │
│  │  │         ↓                                                   │   │    │
│  │  │  ┌─────────────────┐   ┌─────────────────┐                 │   │    │
│  │  │  │ 选项A: 市场调研  │   │ 选项B: 直接生成  │                 │   │    │
│  │  │  └────────┬────────┘   └────────┬────────┘                 │   │    │
│  │  │           │                     │                           │   │    │
│  │  │           ↓                     ↓                           │   │    │
│  │  │  ┌─────────────────────┐  ┌─────────────────────┐          │   │    │
│  │  │  │  竞品分析报告        │  │  解析需求意图      │          │   │    │
│  │  │  │  市场规模估算        │  │  提取核心功能      │          │   │    │
│  │  │  │  用户画像构建        │  │  确定产品定位      │          │   │    │
│  │  │  │  市场趋势分析        │  │                    │          │   │    │
│  │  │  └────────┬────────────┘  └────────┬────────────┘          │   │    │
│  │  │           │                         │                      │   │    │
│  │  │           ↓                         │                      │   │    │
│  │  │  ┌─────────────────────────────┐    │                      │   │    │
│  │  │  │  推荐方案（多个选项）        │    │                      │   │    │
│  │  │  └────────┬────────────────────┘    │                      │   │    │
│  │  │           │                          │                      │   │    │
│  │  └───────────┼──────────────────────────┘                      │   │    │
│  │              ↓                                                  │   │    │
│  │     ┌─────────────────┐                                        │   │    │
│  │     │ 用户选择方案/   │                                        │   │    │
│  │     │ 确认需求方向   │                                        │   │    │
│  │     └────────┬────────┘                                        │   │    │
│  │              ↓                                                  │   │    │
│  └──────────────┼──────────────────────────────────────────────────┘    │
│                 ↓                                                           │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │                         阶段二：PRD生成                              │    │
│  │  ┌────────────────────────────────────────────────────────────┐   │    │
│  │  │  用户选择PRD模板                                             │   │    │
│  │  │         ↓                                                   │   │    │
│  │  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────┐  │   │    │
│  │  │  │ 完整模板(12章) │  │ 简洁模板(6章)   │  │ 行业模板   │  │   │    │
│  │  │  └────────┬────────┘  └────────┬────────┘  └──────┬──────┘  │   │    │
│  │  │           ↓                     ↓                 ↓        │   │    │
│  │  │           └─────────────────────┴─────────────────┘        │   │    │
│  │  │                              ↓                               │   │    │
│  │  │                    生成PRD各章节内容                         │   │    │
│  │  │                              ↓                               │   │    │
│  │  │           ┌─────────────────────────────────────────┐       │   │    │
│  │  │           │  持续迭代优化(可选)   │                          │   │    │
│  │  │           │  - 修改特定章节       │                          │   │    │
│  │  │           │  - 添加新功能        │                          │   │    │
│  │  │           │  - 调整内容深度      │                          │   │    │
│  │  │           └─────────────────────────────────────────┘       │   │    │
│  │  └────────────────────────────────────────────────────────────┘   │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

##### 用户交互流程

| 步骤 | 用户操作 | 系统响应 |
|------|----------|----------|
| **Step 1** | 输入产品想法/需求 | 理解需求，询问是否需要市场调研 |
| **Step 2** | 选择：A.市场调研 / B.直接生成 | 根据选择执行对应流程 |
| **Step 2A** | (选择调研) 输出竞品分析、市场规模等 | 展示推荐方案选项 |
| **Step 3** | 选择/确认方案 | 记录确认的需求方向 |
| **Step 4** | 选择PRD模板 | 展示模板选项 |
| **Step 5** | 生成PRD | 输出PRD文档 |
| **Step 6** | 持续迭代优化 | 根据反馈修改内容 |

##### 两种模式对比

| 模式 | 适用场景 | 输出 |
|------|----------|------|
| **市场调研模式** | 新产品方向不确定、需要市场验证 | 市场调研报告 + 推荐方案 + PRD |
| **直接生成模式** | 需求明确、需要快速输出PRD | 解析后的需求 + PRD |

#### 4.1.2 核心类设计

```python
# 交互式流程控制器
class WorkflowController:
    """交互式工作流控制器"""

    def __init__(self, model_client: BaseModelClient, prd_generator: PRDGenerator):
        self.model_client = model_client
        self.prd_generator = prd_generator
        self.market_research = MarketResearchModule(model_client)
        self.session_manager = SessionManager()

    async def handle_user_input(self, session_id: str, user_input: str) -> FlowResponse:
        """处理用户输入，返回下一步响应"""
        session = self.session_manager.get_session(session_id)

        # 根据当前阶段处理
        if session.phase == Phase.INIT:
            return await self._handle_init_phase(session, user_input)
        elif session.phase == Phase.MODE_SELECT:
            return await self._handle_mode_select(session, user_input)
        elif session.phase == Phase.RESEARCH:
            return await self._handle_research_phase(session, user_input)
        elif session.phase == Phase.SCHEMA_SELECT:
            return await self._handle_schema_select(session, user_input)
        elif session.phase == Phase.PRD_GENERATE:
            return await self._handle_prd_generate(session, user_input)
        elif session.phase == Phase.ITERATION:
            return await self._handle_iteration_phase(session, user_input)

    async def _handle_init_phase(self, session: Session, user_input: str) -> FlowResponse:
        """阶段1：理解需求，询问是否需要市场调研"""
        # 解析用户需求
        parsed = self._parse_requirements(user_input)
        session.parsed_requirements = parsed

        # 询问用户选择
        return FlowResponse(
            phase=Phase.MODE_SELECT,
            message=f"我理解您的产品需求是：{parsed.summary}。请问您需要：\n\n"
                    f"**A. 先进行市场调研** - 分析竞品、市场规模、用户画像，再生成PRD\n"
                    f"**B. 直接生成PRD** - 需求已明确，快速生成产品需求文档\n\n"
                    f"请回复 A 或 B，或直接描述您的选择。",
            options=["A. 先进行市场调研", "B. 直接生成PRD"]
        )

    async def _handle_mode_select(self, session: Session, user_input: str) -> FlowResponse:
        """阶段2：处理模式选择"""
        if "A" in user_input.upper() or "市场调研" in user_input:
            session.mode = Mode.RESEARCH_FIRST
            session.phase = Phase.RESEARCH
            return await self._start_research(session)
        else:
            session.mode = Mode.DIRECT_GENERATE
            session.phase = Phase.SCHEMA_SELECT
            return self._ask_for_template(session)

    async def _start_research(self, session: Session) -> FlowResponse:
        """开始市场调研"""
        # 调用市场调研模块
        report = await self.market_research.research(session.parsed_requirements)

        # 生成推荐方案
        suggestions = self._generate_suggestions(report)

        session.research_report = report
        session.phase = Phase.SCHEMA_SELECT

        return FlowResponse(
            phase=Phase.SCHEMA_SELECT,
            message=self._format_research_report(report) + "\n\n" +
                    "基于以上分析，为您提供以下方案选择：\n\n" +
                    self._format_suggestions(suggestions),
            options=[f"方案{i+1}: {s.name}" for i, s in enumerate(suggestions)] + ["自定义方案"]
        )

    def _ask_for_template(self, session: Session) -> FlowResponse:
        """询问PRD模板选择"""
        return FlowResponse(
            phase=Phase.PRD_TEMPLATE_SELECT,
            message="请选择PRD模板类型：\n\n"
                    "1. **完整模板** (12章) - 适合复杂产品，全面详细\n"
                    "2. **简洁模板** (6章) - 适合快速验证，精简核心\n"
                    "3. **SaaS模板** (10章) - 适合B端产品\n"
                    "4. **移动App模板** (8章) - 适合移动应用",
            options=["完整模板", "简洁模板", "SaaS模板", "移动App模板"]
        )

    async def _handle_prd_generate(self, session: Session, user_input: str) -> FlowResponse:
        """阶段5：生成PRD"""
        template_id = self._parse_template_choice(user_input)

        # 生成PRD
        prd = await self.prd_generator.generate(
            requirements=session.parsed_requirements,
            template_id=template_id,
            context=session.research_report if session.mode == Mode.RESEARCH_FIRST else None
        )

        session.generated_prd = prd
        session.phase = Phase.ITERATION

        return FlowResponse(
            phase=Phase.ITERATION,
            message=self._format_prd_preview(prd) + "\n\n"
                    "PRD已生成完成，您可以进行以下操作：\n"
                    "- 修改特定章节\n"
                    "- 添加新功能\n"
                    "- 调整内容深度\n"
                    "- 导出为Markdown/PDF/Confluence",
            options=["修改章节", "添加功能", "导出文档", "完成"]
        )


class SessionManager:
    """会话管理器"""

    def __init__(self):
        self.sessions: Dict[str, Session] = {}

    def create_session(self, user_id: str) -> str:
        """创建新会话"""
        session_id = str(uuid.uuid4())[:8]
        self.sessions[session_id] = Session(
            id=session_id,
            user_id=user_id,
            phase=Phase.INIT,
            mode=None,
            created_at=datetime.now()
        )
        return session_id

    def get_session(self, session_id: str) -> Session:
        """获取会话"""
        return self.sessions.get(session_id)


class Session:
    """用户会话状态"""

    def __init__(self, id: str, user_id: str, phase: Phase, mode: Mode):
        self.id = id
        self.user_id = user_id
        self.phase = phase              # 当前阶段
        self.mode = mode                # 选择的工作流模式
        self.parsed_requirements = None # 解析后的需求
        self.research_report = None    # 市场调研报告
        self.selected_schema = None    # 选择的方案
        self.generated_prd = None       # 生成的PRD
        self.history = []               # 对话历史


class Phase(Enum):
    """工作流阶段"""
    INIT = "init"                    # 初始阶段
    MODE_SELECT = "mode_select"      # 模式选择
    RESEARCH = "research"            # 市场调研
    SCHEMA_SELECT = "schema_select"  # 方案选择
    PRD_TEMPLATE_SELECT = "template_select"  # 模板选择
    PRD_GENERATE = "prd_generate"    # PRD生成
    ITERATION = "iteration"          # 迭代优化


class Mode(Enum):
    """工作流模式"""
    RESEARCH_FIRST = "research_first"  # 市场调研优先
    DIRECT_GENERATE = "direct_generate"  # 直接生成


class FlowResponse:
    """流程响应"""

    def __init__(self, phase: Phase, message: str, options: List[str] = None):
        self.phase = phase
        self.message = message
        self.options = options or []
```

#### 4.1.3 市场调研模块

为了生成更完整、更专业的PRD文档，在生成PRD之前加入市场调研阶段，收集竞品分析和市场数据。

```python
class MarketResearchModule:
    """市场调研模块"""

    def __init__(self, model_client: BaseModelClient):
        self.model_client = model_client

    def research(self, product_info: ProductInfo) -> MarketResearchReport:
        """执行市场调研"""
        # 1. 竞品分析
        competitor_analysis = self._analyze_competitors(product_info)

        # 2. 市场规模估算
        market_size = self._estimate_market_size(product_info)

        # 3. 用户画像构建
        user_persona = self._build_user_persona(product_info)

        # 4. 市场趋势分析
        trend_analysis = self._analyze_trends(product_info)

        return MarketResearchReport(
            competitor_analysis=competitor_analysis,
            market_size=market_size,
            user_persona=user_persona,
            trend_analysis=trend_analysis
        )

    def _analyze_competitors(self, product_info: ProductInfo) -> CompetitorAnalysis:
        """竞品分析"""
        prompt = f"""请分析以下产品的潜在竞品：
        产品名称：{product_info.name}
        产品描述：{product_info.description}
        目标用户：{product_info.target_users}

        请提供：
        1. 直接竞品列表（3-5个）
        2. 间接竞品列表（3-5个）
        3. 每个竞品的主要功能特点
        4. 竞品的优势与劣势
        5. 市场定位分析"""

        response = self.model_client.chat([
            Message(role="system", content="你是一位专业的竞品分析师"),
            Message(role="user", content=prompt)
        ])

        return CompetitorAnalysis(raw_report=response)

    def _estimate_market_size(self, product_info: ProductInfo) -> MarketSize:
        """市场规模估算"""
        prompt = f"""请估算以下产品的市场规模：
        产品类型：{product_info.product_type}
        目标行业：{product_info.industry}"""

        response = self.model_client.chat([
            Message(role="system", content="你是一位市场分析师"),
            Message(role="user", content=prompt)
        ])

        return MarketSize(estimate=response)

    def _build_user_persona(self, product_info: ProductInfo) -> UserPersona:
        """构建用户画像"""
        prompt = f"""请为目标用户构建典型画像：
        产品：{product_info.name}
        目标用户：{product_info.target_users}"""

        response = self.model_client.chat([
            Message(role="system", content="你是一位用户研究员"),
            Message(role="user", content=prompt)
        ])

        return UserPersona(raw_data=response)

    def _analyze_trends(self, product_info: ProductInfo) -> TrendAnalysis:
        """市场趋势分析"""
        prompt = f"""请分析以下产品的市场趋势：
        产品类型：{product_info.product_type}
        行业：{product_info.industry}"""

        response = self.model_client.chat([
            Message(role="system", content="你是一位行业趋势分析师"),
            Message(role="user", content=prompt)
        ])

        return TrendAnalysis(raw_data=response)
```

##### 4.1.3.1 竞品分析能力

| 能力 | 描述 | 输出 |
|------|------|------|
| 竞品识别 | 根据产品描述识别直接竞品和间接竞品 | 竞品列表 |
| 功能对比 | 对比竞品核心功能和特性 | 功能矩阵表 |
| 定价分析 | 分析竞品的商业模式和定价策略 | 定价报告 |
| 优劣势分析 | 分析竞品的SWOT | SWOT分析 |
| 用户评价 | 汇总竞品用户反馈 | 评价摘要 |

##### 4.1.3.2 市场规模估算

| 维度 | 描述 | 数据来源 |
|------|------|----------|
| TAM | 总体市场容量 | 行业报告估算 |
| SAM | 可服务市场 | 区域/行业过滤 |
| SOM | 可获得市场 | 竞争分析 |

##### 4.1.3.3 用户画像

```python
@dataclass
class UserPersona:
    """用户画像"""
    name: str
    demographics: Demographics
    behaviors: List[str]
    pain_points: List[str]
    needs: List[str]
    scenarios: List[str]
    decision_factors: List[str]

@dataclass
class Demographics:
    """人口统计数据"""
    age_range: str
    occupation: str
    income_level: str
    education: str
    location: str
```

#### 4.1.4 PRD数据结构

```python
@dataclass
class PRDDocument:
    """PRD文档"""
    id: str
    title: str
    version: str
    chapters: List[Chapter]
    metadata: PRDMetadata
    created_at: datetime
    updated_at: datetime
    status: DocumentStatus

@dataclass
class Chapter:
    """PRD章节"""
    id: str
    title: str
    content: str
    order: int
    required: bool = True

@dataclass
class PRDMetadata:
    """PRD元数据"""
    product_name: str
    target_users: str
    industry: str
    template_id: str
    generation_options: dict
```

### 4.2 模板引擎

#### 4.2.1 模板结构

```python
@dataclass
class PRDTemplate:
    """PRD模板"""
    id: str
    name: str
    description: str
    chapters: List[ChapterTemplate]
    is_default: bool = False
    created_by: str = "system"

@dataclass
class ChapterTemplate:
    """章节模板"""
    id: str
    title: str
    order: int
    required: bool = True
    system_prompt: str              # 系统提示词
    user_prompt_template: str       # 用户提示模板
    keywords: List[str]             # 提取的关键词
    min_length: int = 500           # 最小长度
    max_length: int = 5000         # 最大长度
```

#### 4.2.2 内置模板

| 模板名称 | 适用场景 | 章节数量 |
|----------|----------|----------|
| 完整模板 | 复杂产品 | 12章 |
| 简洁模板 | 快速验证 | 6章 |
| SaaS模板 | B端产品 | 10章 |
| 移动App模板 | 移动应用 | 8章 |

### 4.3 上下文管理器

#### 4.3.1 设计目标

- 支持长对话记忆（PRD生成需要多轮交互）
- 分章节记忆（每个章节独立存储）
- 语义检索（基于向量相似度检索历史内容）

```python
class ResearchContextManager:
    """上下文管理器"""
    
    def __init__(self):
        self.short_term_memory: List[Message] = []    # 短期记忆（最近10轮）
        self.long_term_memory: Dict[str, str] = {}     # 长期记忆（章节内容）
        self.vector_store: VectorStore = None          # 向量存储（语义检索）
    
    def add(self, role: str, content: str, chapter_id: str = None):
        """添加记忆"""
        # 短期记忆
        self.short_term_memory.append(Message(role=role, content=content))
        if len(self.short_term_memory) > 10:
            self.short_term_memory.pop(0)
        
        # 长期记忆（按章节）
        if chapter_id:
            self.long_term_memory[chapter_id] = content
    
    def get_context(self, current_chapter: str = None, max_tokens: int = 8000) -> List[Message]:
        """获取上下文"""
        context = []
        
        # 添加短期记忆
        context.extend(self.short_term_memory[-5:])
        
        # 添加相关章节记忆
        if current_chapter:
            for ch_id, content in self.long_term_memory.items():
                if ch_id != current_chapter:
                    context.append(Message(role="system", content=f"[相关章节 {ch_id}]: {content}"))
        
        return context
```

### 4.4 导出管理器

```python
class ExportManager:
    """导出管理器"""
    
    def __init__(self):
        self.exporters: Dict[str, Exporter] = {
            "markdown": MarkdownExporter(),
            "pdf": PDFExporter(),
            "confluence": ConfluenceExporter(),
            "html": HTMLExporter()
        }
    
    def export(self, document: PRDDocument, format: str, **options) -> ExportResult:
        """导出文档"""
        exporter = self.exporters.get(format)
        if not exporter:
            raise ValueError(f"不支持的导出格式: {format}")
        
        return exporter.export(document, **options)
```

---

## 五、前端设计

### 5.1 页面结构

```
src/
├── views/
│   ├── Home.vue              # 首页（产品列表、创建PRD）
│   ├── PRDCreate.vue         # PRD创建向导
│   ├── PRDEdit.vue           # PRD编辑/预览
│   ├── PRDHistory.vue       # 历史版本
│   ├── Settings.vue         # 设置页
│   └── TemplateManage.vue   # 模板管理
├── components/
│   ├── Editor/               # 富文本编辑器组件
│   ├── Preview/             # 预览组件
│   ├── Export/              # 导出组件
│   └── Common/              # 通用组件
├── store/
│   ├── prd.ts               # PRD状态管理
│   ├── user.ts              # 用户状态
│   └── app.ts               # 应用状态
└── api/
    ├── prd.ts               # PRD相关API
    ├── template.ts          # 模板API
    └── user.ts              # 用户API
```

### 5.2 PRD创建流程

```
┌────────────────────────────────────────────────────────────────┐
│                      PRD创建向导                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Step 1: 产品信息    Step 2: 需求输入    Step 3: 模板选择     │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐       │
│  │ 产品名称    │    │             │    │ ○ 完整模板  │       │
│  │ 产品类型    │    │ 请描述您的  │    │ ○ 简洁模板  │       │
│  │ 目标用户    │    │ 产品需求... │    │ ○ SaaS模板  │       │
│  │ 行业领域    │    │             │    │ ○ 移动App   │       │
│  └─────────────┘    └─────────────┘    └─────────────┘       │
│        │                  │                  │                 │
│        └──────────────────┴──────────────────┘                 │
│                           ▼                                    │
│                    Step 4: 生成PRD                              │
│                    ┌─────────────────┐                         │
│                    │  AI 正在生成中   │                         │
│                    │ ████████░░░░░░░ │ 80%                     │
│                    │ 正在生成: 功能需求 │                        │
│                    └─────────────────┘                         │
│                           │                                    │
│                           ▼                                    │
│                    Step 5: 预览与编辑                          │
│                    ┌─────────────────┐                         │
│                    │  PRD 文档预览    │                         │
│                    │ [编辑] [导出]   │                         │
│                    └─────────────────┘                         │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### 5.3 组件设计

| 组件 | 功能 | 技术 |
|------|------|------|
| PRDViewer | 文档预览、目录导航 | Vue3 + Markdown |
| PRDEditor | 在线编辑 | Tiptap / Monaco |
| ExportDialog | 导出选项 | Element Plus Dialog |
| TemplateCard | 模板卡片 | Vue3 + CSS |
| ModelSelector | 模型选择 | Vue3 + Element Plus |

---

## 六、Claude Skill设计

### 6.1 Skill结构

```
skills/
└── prd_generator/
    ├── skill.yaml                 # Skill元信息
    ├── README.md                  # 使用说明
    └── prompts/
        ├── system.md             # 系统提示词
        ├── user_guide.md         # 用户引导
        └── examples.md          # 使用示例
```

### 6.2 skill.yaml

```yaml
name: prd_generator
version: 1.0.0
description: 自动生成产品需求文档(PRD)的AI助手
author: product-team
capabilities:
  - 生成完整的PRD文档
  - 支持多轮优化
  - 导出多种格式
  - 提供PRD模板建议
usage:
  triggers:
    - "生成PRD"
    - "写产品需求文档"
    - "帮我写PRD"
  examples:
    - "帮我生成一个电商平台的产品需求文档"
    - "创建一个短视频App的PRD"
parameters:
  - name: product_description
    type: string
    required: true
    description: 产品描述或需求
  - name: template
    type: string
    required: false
    description: 使用的模板类型
  - name: output_format
    type: string
    required: false
    description: 输出格式
```

### 6.3 系统提示词

```markdown
你是一位专业的产品需求文档(PRD)分析师和撰写专家。

## 你的能力
1. 理解用户的产品想法和需求描述
2. 生成结构化、专业的PRD文档
3. 根据用户反馈优化PRD内容
4. 提供PRD模板选择建议

## PRD标准结构
1. 产品概述 - 产品定位、目标市场、核心价值
2. 功能需求 - 功能清单、功能详情
3. 非功能需求 - 性能、安全、兼容性
4. UI/UX设计 - 交互流程、界面要求
5. 验收标准 - 功能验收、业务验收

## 工作流程
1. 理解用户需求
2. 选择合适的PRD模板
3. 生成各章节内容
4. 用户反馈后迭代优化
5. 导出最终文档
```

---

## 七、API设计

### 7.1 核心接口

| 方法 | 路径 | 描述 | 认证 |
|------|------|------|------|
| POST | /api/v1/prd/generate | 生成PRD | JWT |
| GET | /api/v1/prd/{id} | 获取PRD详情 | JWT |
| PUT | /api/v1/prd/{id} | 更新PRD | JWT |
| DELETE | /api/v1/prd/{id} | 删除PRD | JWT |
| GET | /api/v1/prd/{id}/export | 导出PRD | JWT |
| POST | /api/v1/prd/{id}/iterate | 迭代优化 | JWT |
| GET | /api/v1/templates | 获取模板列表 | 公开 |
| POST | /api/v1/templates | 创建模板 | JWT |

### 7.2 生成PRD接口

```python
@router.post("/prd/generate", response_model=GenerateResponse)
async def generate_prd(
    request: GenerateRequest,
    current_user: User = Depends(get_current_user)
):
    """
    生成PRD文档
    
    Request:
    {
        "product_description": "产品描述",
        "template_id": "template_001",
        "options": {
            "language": "zh-CN",
            "detail_level": "full",
            "include_chapters": ["overview", "features", "ux"]
        }
    }
    
    Response:
    {
        "prd_id": "prd_xxx",
        "status": "completed",
        "document": {
            "title": "产品名称",
            "chapters": [...]
        },
        "quality_score": 85
    }
    """
```

---

## 八、数据库设计

### 8.1 核心表结构

```sql
-- 用户表
CREATE TABLE users (
    id UUID PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- PRD文档表
CREATE TABLE prd_documents (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    title VARCHAR(255) NOT NULL,
    product_description TEXT,
    template_id VARCHAR(50),
    status VARCHAR(20) DEFAULT 'draft',
    content JSONB,                    -- 存储PRD内容
    version INTEGER DEFAULT 1,
    quality_score FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- PRD版本历史
CREATE TABLE prd_versions (
    id UUID PRIMARY KEY,
    prd_id UUID REFERENCES prd_documents(id),
    version INTEGER NOT NULL,
    content JSONB NOT NULL,
    changelog TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 模板表
CREATE TABLE templates (
    id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    chapters JSONB NOT NULL,
    is_default BOOLEAN DEFAULT FALSE,
    is_public BOOLEAN DEFAULT TRUE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 用户API密钥
CREATE TABLE api_keys (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    key_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100),
    last_used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 九、部署方案

### 9.1 Docker Compose

```yaml
version: '3.8'

services:
  # PostgreSQL数据库
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: prd_agent
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: prd_agent
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  # Redis缓存
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  # 后端API
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://prd_agent:${DB_PASSWORD}@postgres:5432/prd_agent
      - REDIS_URL=redis://redis:6379
    depends_on:
      - postgres
      - redis

  # 前端
  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  # MinIO文件存储
  minio:
    image: minio/minio
    command: server /data
    environment:
      MINIO_ROOT_USER: ${MINIO_USER}
      MINIO_ROOT_PASSWORD: ${MINIO_PASSWORD}
    ports:
      - "9000:9000"
    volumes:
      - minio_data:/data

volumes:
  postgres_data
  redis_data
  minio_data
```

### 9.2 目录结构

```
product_prd_app/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       └── __init__.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   ├── models/
│   │   │   ├── domain.py
│   │   │   └── schemas.py
│   │   ├── services/
│   │   │   ├── prd_generator.py
│   │   │   ├── template_engine.py
│   │   │   └── export_manager.py
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── package.json
│   └── Dockerfile
├── compose.yaml
├── .env.example
└── README.md
```

---

## 十、开发计划

### 10.1 阶段划分

| 阶段 | 周期 | 主要任务 | 交付物 |
|------|------|----------|--------|
| **Phase 1** | 2周 | 基础架构搭建 | 后端骨架、前端基础框架 |
| **Phase 2** | 3周 | PRD生成核心 | PRD生成引擎、模板引擎 |
| **Phase 3** | 2周 | 前端开发 | PRD创建向导、文档编辑器 |
| **Phase 4** | 2周 | 导出与协作 | 多格式导出、版本管理 |
| **Phase 5** | 1周 | Claude Skill | Skill开发与测试 |
| **Phase 6** | 1周 | 部署与测试 | Docker部署、压力测试 |

### 10.2 关键里程碑

- M1 (第2周): 后端API可用，基本CRUD
- M2 (第5周): PRD生成功能可用
- M3 (第7周): 完整Web应用可用
- M4 (第9周): Claude Skill可用
- M5 (第10周): 生产环境部署

---

## 十一、风险与对策

| 风险 | 影响 | 对策 |
|------|------|------|
| 模型输出质量不稳定 | 高 | 增加质量检验环节、多次生成投票 |
| 长文本生成中断 | 中 | 断点续传、流式输出 |
| 模板适用性不足 | 中 | 提供模板自定义功能 |
| 大规模并发 | 低 | 限流、队列异步处理 |
| 数据安全 | 高 | 传输加密、访问控制 |

---

## 十二、总结

本方案为PRD自动生成Agent提供了完整的技术路线，核心要点：

1. **分层架构**：API网关 → 业务服务 → 模型接入 → 数据持久
2. **工作流**：需求收集 → 结构分析 → 内容生成 → 质量检验
3. **模块化**：PRD生成器、模板引擎、上下文管理器、导出管理器
4. **双输出**：Web应用 + Claude Skill

后续可根据实际开发情况进行迭代优化。