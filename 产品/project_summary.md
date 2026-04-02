# 项目全景导航中心 (Project Summary Hub)

> **全局协作底座**：[AI 协作准则](./CLAUDE.md) | **架构**：主聚合 + 分支文件两层结构  
> **更新日期**：2026-04-02 | **联系方式**：见各分支文件

---

## 📋 活跃项目导航

### 🔧 Groovy 自动化协作工具
- **详情**：[projects/groovy_auto.md](./projects/groovy_auto.md)
- **状态**：执行中
- **最新进展**：首个示例脚本 + 核心规范（2026-03-26）
- **工作目录**：`./groovy-auto/`
- **下一步**：结构化输入格式 | Mock 数据模版

### 📊 金融 DataAgent 智能问数平台
- **详情**：[projects/data_agent.md](./projects/data_agent.md)
- **状态**：方案设计完成 (v3.1 Final)
- **最新进展**：五阶段分层架构 v7.0 + 六大Agent架构 v6.1（2026-04-01）
- **工作目录**：`./data_agent/`
- **下一步**：SemanticAgent 接口规范 | Chat-as-Dashboard MVP

### 🏗️ AI 协作体系（基础设施）
- **详情**：[projects/ai_collaboration.md](./projects/ai_collaboration.md)
- **状态**：常态化运行
- **最新进展**：准则升级至 v2.3 + 项目拆分架构（2026-04-01）
- **工作目录**：`./`（全局）
- **下一步**：Agent 响应质量评估日志 | 月度规则回顾

### 📝 PRD Generator Skill - Claude Code技能
- **详情**：[prd_agent_skills/prd_generator](./prd_agent_skills/prd_generator)
- **状态**：已完成 (v5.0)
- **最新进展**：PRD生成Skill + 完整架构图(泳道图/流程图/序列图) + 执行反馈 + 安全拦截 + 模板库 + 自愈库（2026-04-02）
- **工作目录**：`./prd_agent_skills/prd_generator/`
- **下一步**：上传Git分享 | 用户测试

---

## 🎯 全局指标概览

| 指标 | 值 |
|------|-----|
| **活跃项目数** | 4 |
| **项目状态分布** | 已完成 1 / 执行中 1 / 设计完成 1 / 基础设施 1 |
| **准则版本** | v2.3（优化 Rule 12/21） |
| **文档架构** | 主聚合（导航）+ 分支文件（详情） |
| **备份机制** | ✅ 启用（`.backups/` 每日一备） |
| **最后更新** | 2026-04-02 |

---

## 🚀 快速导航

### 📚 文档
- [AI 协作准则](./CLAUDE.md) - 最高优先级协作协议
- [PRD Generator Skill](./prd_agent_skills/prd_generator) - Claude Code PRD生成技能
- [Groovy 项目详情](./projects/groovy_auto.md)
- [DataAgent 项目详情](./projects/data_agent.md)
- [AI 协作基础设施详情](./projects/ai_collaboration.md)

### 💾 备份与工作目录
- [备份文件目录](./.backups/)
- [Groovy 生成文件](./groovy-auto/generated/)
- [DataAgent 设计文档](./data_agent/)
- [PRD Generator Skill](./prd_agent_skills/prd_generator/)

---

## 🔄 维护规范

**文档结构**（规则 Rule 21）：
- **主聚合文件** (`project_summary.md`): <100 行，纯导航与全局指标
- **分支项目文件** (`projects/{name}.md`): 各 500-1000 字，包含核心架构/决策/进展/计划

**更新策略**：
- **频率**：阶段性进展后同步（关键决策、重大架构变更）
- **内容**：仅保留核心目标、技术决策与业务进展
- **格式**：备份命名 `文件名_bak_YYYYMMDD`，每日一份

**Token 加载优化**：
- AI 仅加载相关项目文件，避免跨项目信息污染
- 单个项目修改时，加载体积 ↓ 80%

---

## 📈 后续计划（按优先级）

**近期**（2周内）：
1. Groovy: 定义结构化输入格式规范
2. DataAgent: 开发 Chat-as-a-Dashboard MVP 原型
3. PRD Generator: Git上传分享

**中期**（1月内）：
1. DataAgent: SemanticAgent 指标字典接口规范
2. 基础设施: Agent 响应质量自动化评估日志

**长期**（持续）：
1. 准则的月度回顾与迭代
2. 多协作场景的准则补充（团队协作、第三方集成等）
3. 新项目入库模板标准化

---

## 📝 变更记录

| 日期 | 版本 | 关键变更 |
|------|------|--------|
| 2026-04-02 | v1.2 | ➕ 新增 PRD Generator Skill：PRD生成Skill + 完整架构图 + 执行反馈+安全拦截+模板库+自愈库；移除旧PRD Generation Agent项目；更新AI协作准则链接 |
| 2026-04-02 | v1.1 | ➕ 新增 PRD Generation Agent 项目：Web 应用 + Skill 核心 + 消金贷规则引擎 + 版本快照差异比对；活跃项目数 4 |
| 2026-04-01 | - | ✅ AI 协作准则升级至 v2.3（新增 Rule 18-23：决策矩阵、拆分触发、备份恢复、文档规范、反馈机制） |

**维护者**：AI Assistant | **详细变更**：见 [CLAUDE.md](./CLAUDE.md) & 各分支文件的变更记录
