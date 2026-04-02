# 项目详情：Groovy 自动化协作工具

> **项目链接**：[../groovy-auto/](../groovy-auto/)  
> **状态**：执行中 | **更新日期**：2026-04-01

## 核心架构与规范 (Architecture & Specs)

- **技术栈**：Groovy 4.x
- **编码约束**：
  - 禁止使用 `import`；必须使用全限定名（Fully Qualified Name）
  - 离线 Mock 仅关注 `@服务` 返回对象

## 关键决策 (Key Decisions)

| 日期 | 决策 | 说明 |
|------|------|------|
| 2026-03-26 | 全限定名调用规范 | 确保脚本环境无关性 |
| 2026-03-26 | Mock 场景覆盖策略 | 脱离外部服务依赖 |

## 进展记录 (Progress)

### 2026-03-26
- 初始化项目，产出核心规范文档
- 生成首个示例脚本：[gift_card_status.groovy](../groovy-auto/generated/gift_card_status.groovy)
- 已备份规范：[groovy_script_spec_bak_20260326.md](../groovy-auto/groovy_script_spec_bak_20260326.md)

## 未来计划 (Roadmap)

1. 定义从"业务需求"到"生成配置"的标准化结构化输入格式
2. 制定针对异常、边界值的离线 Mock 数据模版
3. 建立自动化测试框架，覆盖常见业务场景

## 快速导航

- 📄 [核心规范](../groovy-auto/groovy_script_spec.md)
- 🔧 [生成脚本目录](../groovy-auto/generated/)
- 📊 [测试报告](../groovy-auto/gift_card_status_test_report_20260326.md)
