# gift_card_status 离线模拟测试结果（20260326）

---

## 1. 测试对象
- 脚本：[gift_card_status.groovy](file:///d:/产品/groovy-auto/generated/gift_card_status.groovy)
- 规范：[groovy_script_spec.md](file:///d:/产品/groovy-auto/groovy_script_spec.md)

## 2. 关键约定
- `equityStatus` 非空表示存在有效礼品卡：`sc_if_vaild_gift_card = 1`，否则为 0。
- `sc_gift_card_vaild_time`：若 `equityEndTime` 有值（Date），则格式化输出 `yyyy-MM-dd HH:mm:ss`，否则输出空串。
- `queryRecord`：日志记录载体，按脚本当前实现仅记录 `reponse`（成功路径）；异常路径返回 `errors(...)` 时不附带 `queryRecord`。

## 3. reponse 返回结构（离线模拟口径）
| 字段 | 类型 | 说明 |
|---|---|---|
| equityStatus | String | 非空表示存在有效礼品卡 |
| equityStartTime | Date | 礼品卡生效时间 |
| equityEndTime | Date | 礼品卡失效时间 |

## 4. 场景结果
说明：本文件为离线模拟结果整理，用于核对“逻辑与输出契约”。若实际宿主平台 `@服务` 返回类型与口径不一致，可能导致差异或异常，差异会在“问题与风险”中记录。

### S1 存在有效卡（ACTIVE + endTime 有值）
**Mock reponse**
- equityStatus: "ACTIVE"
- equityStartTime: Date(2026-03-26 00:00:00)
- equityEndTime: Date(2026-04-26 23:59:59)

**期望输出**
- sc_if_vaild_gift_card: 1
- sc_gift_card_vaild_time: "2026-04-26 23:59:59"
- field_status:
  - sc_if_vaild_gift_card: 200
  - sc_gift_card_vaild_time: 200
- queryRecord.reponse: 存在（包含上述 reponse）

### S2 无有效卡（equityStatus 空串）
**Mock reponse**
- equityStatus: ""
- equityStartTime: Date(2026-03-01 00:00:00)
- equityEndTime: Date(2026-03-10 23:59:59)

**期望输出**
- sc_if_vaild_gift_card: 0
- sc_gift_card_vaild_time: "2026-03-10 23:59:59"
- field_status:
  - sc_if_vaild_gift_card: 200
  - sc_gift_card_vaild_time: 200
- queryRecord.reponse: 存在

### S3 状态非空但非 ACTIVE（AVAILABLE）
**Mock reponse**
- equityStatus: "AVAILABLE"
- equityStartTime: Date(2026-03-26 00:00:00)
- equityEndTime: Date(2026-04-26 23:59:59)

**期望输出**
- sc_if_vaild_gift_card: 1
- sc_gift_card_vaild_time: "2026-04-26 23:59:59"
- field_status:
  - sc_if_vaild_gift_card: 200
  - sc_gift_card_vaild_time: 200
- queryRecord.reponse: 存在

### S4 缺失 endTime（endTime 为 null）
**Mock reponse**
- equityStatus: "ACTIVE"
- equityStartTime: Date(2026-03-26 00:00:00)
- equityEndTime: null

**期望输出**
- sc_if_vaild_gift_card: 1
- sc_gift_card_vaild_time: ""
- field_status:
  - sc_if_vaild_gift_card: 200
  - sc_gift_card_vaild_time: 200
- queryRecord.reponse: 存在

### S5 异常（@服务抛异常）
**Mock reponse**
- 抛出异常：message = "mock service exception"

**期望输出**
- sc_if_vaild_gift_card: 0
- sc_gift_card_vaild_time: ""
- field_status:
  - sc_if_vaild_gift_card: 500
  - sc_gift_card_vaild_time: 500
- error_reason:
  - sc_if_vaild_gift_card: "mock service exception"
  - sc_gift_card_vaild_time: "mock service exception"
- queryRecord: 按当前脚本异常分支实现，不返回（未附带到 errors 输出中）

## 5. 问题与风险记录
- 逻辑确认点：S2 “无有效卡”时仍会输出 `sc_gift_card_vaild_time`（因为 endTime 存在就会格式化），如需“无有效卡时强制时间为空”，需要调整脚本逻辑。
- 返回类型风险：脚本要求 `equityEndTime` 为 Date；若宿主平台实际返回为 long/字符串，会在 `sdf.format(equityEndTime)` 处触发异常并走 errors。
- 可观测性：异常分支当前直接 `return errors(...)`，不会在返回体中附带 `queryRecord`；若需要失败也带 queryRecord，需调整 errors 输出或 catch 分支拼装逻辑。

