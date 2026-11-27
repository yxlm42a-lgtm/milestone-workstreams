---
name: milestone-workstreams
description: "把大型项目拆分为多个里程碑工作区（M0..Mn），每个工作区独立文件夹与独立会话，自动生成 AGENTS.md/REQUIREMENTS/IMPLEMENTATION/TEST-REPORT/HANDOVER 五份文档，配合构建同步脚本、交接流程、Token 纪律与 Lead 审查门。适用于软件系统、游戏私服、插件平台、内容工程、迁移改造等任何需要分阶段推进的大项目；当用户提供项目规格 .md 并要求『拆分模块/里程碑/工作区/按阶段开发/封装成流程』时使用。"
license: MIT
type: workflow
tags: ["milestone", "workstream", "workspace", "scaffold", "handover", "project-management", "dsh"]
---

# Milestone Workstreams

把一个大型项目**切成多个里程碑工作区**，每个工作区是独立文件夹 + 独立 DSH 会话，一次只做一个里程碑，做完写交接文档给下一个会话。
## 何时使用

- 用户给你一份项目规格 `.md`（玩法、插件、系统清单），要求"拆分/分块/按阶段开发"
- 项目功能多、周期长（游戏私服、插件平台、系统迁移、内容工程等），需要避免单会话上下文爆炸
- 用户想把现有开发流程封装成可复用的工作流

## 核心机制

```
<项目根>/
├── AGENTS.md            # 全局规则（构建/所有权/验收/禁改）
├── HANDOVER.md          # 当前状态交接（新会话入口）
├── README.md            # 项目总览 + 模块进度表
├── upstream/            # 上游源码（junction 或 submodule，只读）
├── mods/                # 里程碑工作区，一个模块一个文件夹
│   ├── M0-baseline/
│   ├── M1-xxx/
│   └── ...
├── data/  tools/  docs/  deploy/
```

每个 `mods/M<N>-xxx/` 内含：

| 文件 | 内容 |
|---|---|
| `AGENTS.md` | 模块规则 + 开工流程（读 HANDOVER 的下一步） |
| `M<N>-REQUIREMENTS.md` | 需求 + 验收标准 + 不做什么 |
| `M<N>-IMPLEMENTATION.md` | 实现方案/协议/文件清单 |
| `M<N>-TEST-REPORT.md` | 构建 exit code / 测试 passed / 截图/DB 证据 |
| `M<N>-HANDOVER.md` | **下一步执行清单（勾选框）** + 给新会话的提示词 |
| `server/ client/ sql/ tests/` | 源码目录（镜像上游相对路径） |

## 执行步骤

### 1. 读用户规格，提出里程碑拆分

从规格 `.md` 里按**依赖顺序**切分（通常 6–12 个）。拆分原则：

- 先地基（环境/构建/登录跑通）→ 再核心系统 → 再玩法 → 再外围
- 每个里程碑能在 **1 个会话（~200K tokens）内完成**
- 有明确验收标准（可构建、可测试、可真机截图）
- 不把强耦合功能拆太细，也不把无关功能塞一起

给用户一张表确认：

| 模块 | 名称 | 依赖 | 验收标准 |
|---|---|---|---|
| M0 | 基线审查 | - | 构建通过 + 登录进游戏 |
| M1 | 核心系统A | M0 | ... |

确认后再动手。

### 2. 生成目录骨架

用脚本（改参数即可）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/scaffold-milestones.ps1 `
  -Root "C:\Users\xxx\Desktop\MY-PRIVATE-SERVER" `
  -ProjectName "我的私服" `
  -Upstream "C:\path\to\server-source" `
  -ModuleList "M0|baseline|项目基线审查|DONE;M1|core|核心系统;M2|feature|某某功能"
```

> 模块用 `;` 分隔，每项 `M编号|slug|中文名[|DONE]`。脚本会生成全部目录、5 份文档模板、README 进度表和 tools 占位脚本。

脚本会创建：
- `AGENTS.md`（全局规则，按项目名替换）
- `README.md`（模块进度表）
- `HANDOVER.md`（当前状态）
- `mods/M<N>-<slug>/` + 5 份文档模板
- `tools/apply-mod.ps1`、`build-server.ps1`、`build-client.ps1`、`start-db.ps1`、`start-server.ps1`、`package.ps1`
- `upstream/`（junction 或提示用户放源码）
- `docs/模块索引.md`、`docs/素材参考.md`

### 3. 填充每个模块的 REQUIREMENTS

按用户规格逐模块生成具体要求（功能点、数值、验收方式）。不要留空占位。

### 4. 写 HANDOVER 的「下一步（执行清单）」

每个模块的 HANDOVER 必须有**带勾选框的具体任务**，例如：

```markdown
## 下一步（执行清单）
- [ ] 1. 审计源码/环境，记录版本与路径
- [ ] 2. 实现 X 功能（给出文件位置）
- [ ] 3. 构建：exit code 记录
- [ ] 4. 真机验证：截图路径
- [ ] 5. 更新 TEST-REPORT 与本文档
```

空清单 = 模块已完成，新会话应向 Lead 报告而不是自创任务。

### 5. 告诉用户怎么开新会话

> 在 DSH Web GUI 新建会话，工作目录选 `<项目根>\mods\M<N>-xxx`，
> 首条消息发：「读本目录 AGENTS.md 和 HANDOVER.md，按"下一步（执行清单）"逐项执行。」

## Token 纪律（省 token 的核心）

1. **每个模块会话只读本模块的 3 份文档**：`HANDOVER.md`（下一步）、`REQUIREMENTS.md`（验收）、`IMPLEMENTATION.md`（已有实现与文件位置）
2. **不要通读**其它模块、不要通读上游全部源码；需要改哪里，看 IMPLEMENTATION 的文件清单直接打开对应文件
3. 同一个文件在本会话读过后不要重复读（改动后再读）
4. 上下文烧到约 150K tokens 时：立即写 HANDOVER（已完成/未完成/下一步/证据），结束会话，换新会话继续
5. 每个模块的 IMPLEMENTATION.md 维护「文件清单」，让下一个会话不用探索就能定位代码

## Lead 审查门（强制）

每个模块完成**一项任务**（或一个清单项）后：

1. 模块会话向 Lead 报告：`变更文件清单 / 构建 exit code / 测试 passed-failed / 真机截图路径 / DB 证据`
2. **等待 Lead 审查**（Lead 可以要求补证据、返工或调整范围）
3. Lead 决定下一步：继续本模块 / 开新会话 / 调整优先级 / 合并交付
4. 模块会话**不得自行扩大范围**；Lead 未批准前不开始下一项

> 例外：纯文档/格式修正可以连续做完后一次报告。

## 每个会话的规则（写进 AGENTS.md）

1. 一个会话只做一个模块；上下文过大就开新会话
2. 开工先读本模块 AGENTS.md → HANDOVER → REQUIREMENTS → IMPLEMENTATION
3. 只改本模块目录；需要改上游时源码放 `server/`/`client/`，用 `tools/apply-mod.ps1` 同步
4. 构建必须独占（先停其它构建进程）
5. 交付必须带：变更文件清单、构建 exit code、测试结果、真机截图路径
6. 禁止手改生成文件/迁移、禁止删其他模块文件
7. **编译通过 ≠ 验证通过**：必须截图/DB 证据才算完成

## 参考

- `references/templates.md` — 所有文档模板（复制修改）
- `scripts/scaffold-milestones.ps1` — 通用骨架生成器
- `scripts/apply-mod.ps1` — 模块源码同步到上游
