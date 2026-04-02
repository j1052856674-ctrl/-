# 项目详情：金融 DataAgent 智能问数平台

> **项目链接**：[../data_agent/](../data_agent/)  
> **状态**：方案设计 (v3.1 Final) | **更新日期**：2026-04-01

## 核心架构与规范 (Architecture & Specs)

### Agent 矩阵
- **六大Agent架构 v6.1**：ContextBuilder Agent | Gateway Agent | SQL Generator Agent | Attribution Agent | Viz Generator Agent | Report Agent

### 闭环逻辑
- **SQL 执行自愈闭环**：执行引擎独立并发容器，支持自动化故障诊断与修复
- **歧义确认环**：Router Agent ↔ Semantic Agent 双向反馈
- **迭代安全阀**：Max Iterations = 5，防止死循环

### 降本设计
- **意图分流**：IntentClassifier 前置分流
- **上下文压缩**：SchemaRetriever 实时注入
- **异步洞察**：Async Feedback 模式，Token 消耗从固定开销转为按需触发

## 关键决策 (Key Decisions)

| 日期 | 版本 | 关键决策 |
|------|------|---------|
| 2026-04-01 | v7.0 | 五阶段分层架构 + 执行引擎下沉 + 归因扇出扇入模式 |
| 2026-04-01 | v6.1 | 六大Agent全景，明确岗位职责与核心能力 |
| 2026-03-31 | v6.0 | 三阶段完整架构（语义/执行/输出），全栈知识库矩阵 |
| 2026-03-27 | v3.1 | 工业级微调：双向反馈环、安全阀、知识库依赖 |

## 进展记录 (Progress)

### 2026-04-01 ⭐ 五阶段分层架构 v7.0
**重大架构重构 - 执行引擎下沉 + 扇出扇入**

核心变更：
1. 执行引擎下沉为独立并发容器（Execution Engine），不隶属任何分支
2. 归因分析扇出/扇入模式（Fan-out/Fan-in）：Attribution_Agent 扇出 SQL_List → 引擎并行调起 → 独立自愈每条失败SQL → 扇入汇聚回传
3. 自愈回环复用：Self-Healing Loop 对接底层执行反馈，支持 SQL Generator 和 Attribution Agent 的所有 SQL 统一自愈
4. 可视化加速：Viz Generator 监听 Execution Sandbox 任一产出即触发渲染，与归因计算并行，压低首屏时间
5. 五阶段分层：
   - 阶段1：语义解析 (Cognitive)
   - 阶段2：执行引擎 (Execution)
   - 阶段3：可视化 (Visualization)
   - 阶段4：归因决策 (Reasoning)
   - 阶段5：报告输出 (Delivery)

文档更新：架构图、端到端流程图、自愈回环机制、核心模块功能详解  
已备份：`DataAgent_Architecture_bak_20260401_10.html`

### 2026-04-01 六大Agent架构 v6.1
**Agent全景更新 - 明确职责与能力**

架构变更：
- ContextBuilder Agent - 语义融合专家
- Gateway Agent - 意图调度网关
- SQL Generator Agent - 自愈型工程师
- Attribution Agent - 归因诊断专家
- Viz Generator Agent - 图表渲染师
- Report Agent - 多模态分流分析师

文档更新：架构图、端到端流程图、核心模块完整Agent清单  
已备份：`DataAgent_Architecture_bak_20260401_9.html`

### 2026-03-31 三阶段完整架构 v6.0
- 阶段1：语义解析（ContextBuilder/Pre-Intent/Gateway/三判定）
- 阶段2：执行归因分流（SQL分支+归因诊断分支）
- 阶段3：输出闭环（Report+Async Feedback）
- 全栈知识库矩阵：Metric/Glossary/CaseBase/Templates/SafetyGuard
- 已备份：`DataAgent_Architecture_bak_20260331_8.html`

### 2026-03-27
完成工业级架构闭环微调，升级至 v3.1 Final

## 未来计划 (Roadmap)

1. 定义 `ContextBuilder Agent`（语义融合专家）的"指标字典"接口规范
2. 开发 Chat-as-a-Dashboard 交互式 MVP 原型
3. 建立 SQL 自愈的失败case库与优化策略

## 快速导航

- 📄 [架构总览](../data_agent/DataAgent_Architecture.html)
- 🎯 [Router Agent Prompt](../data_agent/RouterAgent_Prompt.md)
- 🧠 [SQL Agent Prompt](../data_agent/SQLAgent_Prompt.md)
- 📊 [Report Agent Prompt](../data_agent/ReportAgent_Prompt.md)
- 💡 [Insight Agent Prompt](../data_agent/InsightAgent_Prompt.md)
- 💾 [知识库Demo](../data_agent/知识库demo/)
