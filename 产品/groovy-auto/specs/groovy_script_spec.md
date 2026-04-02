# Groovy 脚本生成规范（协作版）

---

## 1. 目的与范围
- 目的：把“需求描述”转化为可执行、可维护、可离线模拟的 Groovy 脚本，并保证输出字段结构一致。
- 范围：适用于所有采用固定骨架（常量+errors/success+try/catch+result）的 Groovy 脚本生成与优化。

## 2. 硬性约束（必须）
- 禁止使用 `import`（包括静态导入）。
- 允许使用外部类：必须使用全限定名方式（示例：`new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss")`）。
- 数据获取：脚本中只允许通过 `@服务` 调用获取外部数据，形如 `@Service_method(request)`。
- 离线模拟：离线模拟仅关注 `@服务` 调用的返回对象/异常，不强制校验 request 内容。
- 返回对象要求：`@服务` 返回对象必须支持点号取值（如 `reponse.equityStatus`、`reponse.equityEndTime`）。
- 输出结构：成功与失败都必须输出顶层字段与 `field_status`；失败必须输出 `error_reason`。
- queryRecord：`queryRecord` 用于日志记录与排查，建议记录 request/reponse 摘要与关键中间数据；最终会通过 `result.put("queryRecord", queryRecord)` 随结果一起返回。

## 3. 固定骨架（必须保留）
### 3.1 顶层常量与对象
必须包含并保持语义一致：
- `int NO_VALUE_int = 0`
- `String NO_VALUE_string = ""`
- `double NO_VALUE_double = -1.0`
- `String FIELD_STATUS = "field_status"`
- `String ERROR_REASON = "error_reason"`
- `JSONObject result = new JSONObject()`
- `JSONObject queryRecord = new JSONObject()`

### 3.2 errors 闭包（失败输出）
签名固定：
`errors(Map<String, String> fieldReasons, Map<String, Object> fieldValues = [:], Map<String, Object> fieldDefaults = [:])`

规则：
- 遍历 `fieldReasons` 的 key 作为字段名。
- 字段默认值优先级：`fieldDefaults[fieldName]` > `fieldDefaults['*']` > `NO_VALUE_int`。
- 写入：
  - `ret.put(fieldName, fieldValues.getOrDefault(fieldName, defaultValue))`
  - `field_status[fieldName] = 500`
  - `error_reason[fieldName] = reason`
- 最终输出必须包含 `field_status` 与 `error_reason`。

### 3.3 success 闭包（成功输出）
签名固定：
`success(Map<String, Object> fieldValues = [:])`

规则：
- 遍历 `fieldValues` 的 key 作为字段名，字段值写入顶层。
- `field_status[fieldName] = 200`
- 最终输出必须包含 `field_status`。

### 3.4 主流程（try/catch）
必须采用 `try { ... } catch (Exception e) { ... }`。

catch 分支必须：
- 构造 `fieldReasons`（所有目标字段都要出现）。
- 构造 `fieldValues`（为失败时返回当前已计算/默认的字段值）。
- 构造 `fieldDefaults`（为每个字段给出明确默认值）。
- 调用 `return errors(fieldReasons, fieldValues, fieldDefaults)`，参数顺序必须严格一致。

### 3.5 收尾输出（必须）
必须按如下结构输出：
- `result = success(...)`
- `result.put("queryRecord", queryRecord)`
- `return result`

## 4. 输出契约
- 顶层字段：只输出业务字段（如 `sc_*`）与 `field_status`（以及失败时的 `error_reason`）。
- `field_status`：`Map<String, int>`，key 为字段名，值为 200 或 500。
- `error_reason`：仅失败时存在，`Map<String, String>`，key 为字段名。
- 默认值：每个字段必须有确定的默认值来源，禁止隐式 null 传播到输出（除非业务明确允许）。

## 5. 命名与风格
- 业务字段：统一 `sc_` 前缀；拼写与含义以需求描述为准，保持一致。
- 变量命名：`def sc_xxx = NO_VALUE_*` 先声明，再在 try 中赋值。
- 服务命名：`@Service_method`，`Service` 与 `method` 直接来自需求或既有约定。
- queryRecord：建议至少记录 `reponse`；若记录 `request`，仅记录必要字段（避免敏感信息）。

## 6. 时间与类型转换
- 时间格式：默认 `yyyy-MM-dd HH:mm:ss`。
- 时间戳：若返回值为毫秒时间戳（long），按 `new Date(ts as long)` 生成日期，再用 `SimpleDateFormat` 格式化。
- 类型转换必须显式（如 `as long`、`getInteger`），避免隐式类型导致的不可控异常。

## 7. 离线模拟规范（Mock）
### 7.1 场景设计（建议最小集合）
- success：正常返回、字段齐全。
- partial：返回对象存在但部分字段缺失/为空。
- non-active：枚举分支不命中（例如 status != ACTIVE）。
- exception：服务抛异常（触发 errors 输出）。

### 7.2 关注点
- 只关注 `@服务` 的返回对象/异常是否符合脚本读取字段的需要。
- request 只用于记录与排查，不作为离线验证的硬性输入约束。

## 8. 生成前自检清单（AI 必须通过）
- [ ] 脚本内不包含任何 `import`。
- [ ] 存在并仅存在一个 `errors` 与一个 `success` 闭包，且签名符合规范。
- [ ] catch 分支调用 `errors(fieldReasons, fieldValues, fieldDefaults)` 顺序正确。
- [ ] 输出包含 `field_status`；失败输出包含 `error_reason`。
- [ ] `@服务` 调用存在且是唯一外部数据来源。
- [ ] 外部类实例化使用全限定名方式。

## 9. 测试样例（gift_card_status.groovy）
适用脚本：[gift_card_status.groovy](file:///d:/产品/groovy-auto/generated/gift_card_status.groovy)

### 9.1 reponse 返回数据结构（离线模拟口径）
| 字段 | 类型 | 说明 |
|---|---|---|
| equityStatus | String | 非空表示存在有效礼品卡 |
| equityStartTime | Date | 礼品卡生效时间 |
| equityEndTime | Date | 礼品卡失效时间 |

### 9.2 场景与期望输出
约定：`sc_if_vaild_gift_card=1` 当且仅当 `equityStatus` 非空；`sc_gift_card_vaild_time` 输出 `equityEndTime` 格式化结果（`yyyy-MM-dd HH:mm:ss`），缺失则为空串。

| 场景 | reponse.equityStatus | reponse.equityStartTime | reponse.equityEndTime | 期望 sc_if_vaild_gift_card | 期望 sc_gift_card_vaild_time |
|---|---|---|---|---:|---|
| S1 存在有效卡 | "ACTIVE" | Date(2026-03-26 00:00:00) | Date(2026-04-26 23:59:59) | 1 | "2026-04-26 23:59:59" |
| S2 无有效卡 | "" | Date(2026-03-01 00:00:00) | Date(2026-03-10 23:59:59) | 0 | "2026-03-10 23:59:59" |
| S3 状态非空但非 ACTIVE | "AVAILABLE" | Date(2026-03-26 00:00:00) | Date(2026-04-26 23:59:59) | 1 | "2026-04-26 23:59:59" |
| S4 缺失 endTime | "ACTIVE" | Date(2026-03-26 00:00:00) | null | 1 | "" |
| S5 异常 | (抛异常) | - | - | 0 | "" |

## 变更记录
- 2026-03-26：建立第一版规范，明确禁止 import、@服务取数、离线模拟关注点与固定骨架要求。
- 2026-03-26：补充 queryRecord 含义；补充 gift_card_status.groovy 的离线模拟返回结构与测试样例表。
