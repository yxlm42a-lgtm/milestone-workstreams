# 填写示例

## 示例 A｜通用软件工程：订单系统 `milestones/002-checkout/`

### PLAN.md

```markdown
# PLAN — 002-checkout

## 目标
让已登录用户能完成一次下单，含库存校验与支付回调。

## 范围
- 做：购物车快照、库存预占、支付回调幂等
- 不做：优惠券、拆单、跨境税费

## 步骤
- [ ] 1. 定义 `Order`/`OrderItem` 表结构
- [ ] 2. 实现 `POST /orders`（含库存预占）
- [ ] 3. 接支付回调，做幂等键
- [ ] 4. 超时释放库存定时任务
- [ ] 5. 端到端用例

## 验收标准
- 下单返回 201 且库存 -1
- 同一回调重复 3 次只落一笔
- 30 分钟未支付，库存自动归还
```

### HANDOVER.md

```markdown
# HANDOVER — 002-checkout

## Current Phase
实现中（步骤 3/5）

## Done
- 表结构已建：`migrations/0007_orders.sql`
- `POST /orders` 已通过单测 6/6：`tests/test_orders.py`

## Next
- [ ] 3. 支付回调幂等（`src/pay/callback.ts`，用 `event_id` 做唯一键）
- [ ] 4. 超时释放库存（`src/jobs/release.ts`，每 5 分钟）
- [ ] 5. 端到端：下单→回调→查单

## Blockers
支付沙箱账号未开通，需运营提供（负责人：待定）

## Verified
- 下单接口 201：`logs/order-201.log`
- 库存预占成功：`SELECT stock FROM items WHERE id=42;` → 9

## Test Status
- 构建：`npm run build` exit 0
- 测试：pytest 12 passed / 0 failed
- 截图：无（后端）

## Key Files
- `src/order/create.ts`
- `src/pay/callback.ts`（待写）
- `src/jobs/release.ts`（待写）

## Decisions
- 库存用「预占+超时释放」，不用「下单即扣减」——避免支付失败回滚复杂

## Notes
- 回调必须验签，沙箱密钥在 `.env.local`，不要提交

## Next Session Prompt
> 你在 002-checkout 工作。先读 PLAN.md 与 HANDOVER.md，从 Next 第 3 项（支付回调幂等）开始，完成后更新 TEST-REPORT 与本文档。
```

### TEST-REPORT.md

```markdown
# TEST-REPORT — 002-checkout

## 环境
- macOS 15 / Node 20.11 / Postgres 16

## 用例
| 用例 | 命令 | 预期 | 实际 | 结果 |
|---|---|---|---|---|
| 下单扣库存 | `pytest tests/test_orders.py::test_create` | 201，库存 -1 | 201，库存 -1 | PASS |
| 回调幂等 | `pytest tests/test_pay.py::test_idem` | 只落一笔 | 落一笔 | PASS |
| 超时释放 | `pytest tests/test_jobs.py` | 30min 后归还 | 未实现 | NOT RUN |

## 结论
部分通过：步骤 4、5 未实现
```

## 示例 B｜游戏私服：`mods/M2-titles/M2-HANDOVER.md`

```markdown
# M2 HANDOVER — 转生与洗点

状态：TODO

## 下一步（执行清单）
- [ ] 1. 审计：找出现有转生配置与命令入口（`server/GameServer/Config/Reset.xml`）
- [ ] 2. 实现：转生上限/转后等级/每转点数
- [ ] 3. 实现：`/resetstats` 洗点（`server/GameServer/Commands/ResetStats.cs`）
- [ ] 4. 构建：`dotnet build src/Startup -c Release`，记录 exit code
- [ ] 5. 真机：转生一次并截图角色面板前后对比
- [ ] 6. 更新 TEST-REPORT 与本文档

## 审查记录
| 项 | 状态 | Lead 意见 |
|---|---|---|
| 转生逻辑 | 待审 | — |

## 已知问题
- 大师等级是否保留未确认，需查 `Player.MasterLevel` 读写点

## 给新会话的提示词
> 你在 M2 转生与洗点模块工作。先读本目录 AGENTS.md，按 HANDOVER 的「下一步（执行清单）」逐项执行，完成后更新 TEST-REPORT 与 HANDOVER。
```

## 对照要点

| 要点 | 通用示例 | 私服示例 |
|---|---|---|
| 任务可执行 | 「用 `event_id` 做唯一键」 | 「改 `ResetStats.cs`」 |
| 证据可点开 | 日志/查询语句 | exit code + 截图路径 |
| 阻塞写明 | 沙箱账号未开通 | 大师等级未确认 |
| 提示词即用 | 有 | 有 |
