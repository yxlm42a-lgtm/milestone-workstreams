---
name: milestone-workstreams
description: "把大型项目拆成多个里程碑工作区（M0..Mn），一个里程碑一个目录一个会话，用 PLAN/HANDOVER/TEST-REPORT 做交接。Use for milestone, workstream, handover work — 里程碑、工作流、交接；单个任务预计超过一个上下文窗口时也应主动触发。"
license: MIT
type: workflow
tags: ["milestone", "workstream", "workspace", "scaffold", "handover", "project-management", "dsh"]
---

# Milestone Workstreams

把大型项目切成多个里程碑工作区，一次只做一个，做完写交接文档给下一个会话。

## When to Use

- 长周期工程项目：功能多、周期长、单会话会爆上下文
- 多阶段、多模块，需要按依赖顺序推进
- 需要跨会话交接，换会话不能失忆
- 单个任务预计超过一个上下文窗口

## When NOT to Use

- 单会话就能做完的小任务
- 纯问答、纯咨询
- 用户明确要求改用其他项目管理工具
- 不需要里程碑或跨会话管理的普通任务

## Prerequisites

- Python 3.8+，只用标准库
- Windows 兼容入口在 `scripts/legacy/`（PowerShell，已 deprecated）

## Core Concepts

- **PLAN.md** — 目标、范围、步骤、验收标准
- **HANDOVER.md** — 交接单。固定标题 `## Current Phase` / `## Done` / `## Next` / `## Blockers`，`--status` 只认这四个，识别不到输出 Unknown
- **TEST-REPORT.md** — 命令、预期、实际、结论
- **Token Discipline** — 只读本里程碑的 3 份文档，不通读其他模块，上下文约 150K 时收尾
- **Lead Review Gate** — 每完成一项先报告（变更 / exit code / 测试 / 证据），批准后再继续
- **Milestone 隔离** — 一个里程碑一个目录一个会话，不跨目录改文件

完整项目模式仍保留 1.x 五份模块文档：`AGENTS.md` + `<ID>-REQUIREMENTS` / `-IMPLEMENTATION` / `-TEST-REPORT` / `-HANDOVER`。两种模式并存，不互相替代。

## Workflow

1. **初始化**：`scaffold.py --project-name ... --modules ...`；已是旧项目先跑 `--status` 看状态
2. **拆分**：按依赖顺序切里程碑，给用户一张表（模块/名称/依赖/验收）确认后再动手
3. **隔离**：一里程碑一目录一会话；要改上游源码，用 `apply_mod.py` 同步
4. **执行**：读 HANDOVER 的 `Next` 逐项做，每项留下构建/测试/截图证据
5. **审查**：Lead 检查拆分、依赖、文件冲突、测试证据、最终交付，通过才进下一项
6. **交接**：更新 HANDOVER（含「下一会话启动提示词」），新会话据此直接续做

第 2、3、5 步的细节读 `references/workflow-details.md`；写文档时读 `references/templates.md`。

## Scripts

| 脚本 | 作用 |
|---|---|
| `scaffold.py --project-name N --modules "M0\|b\|基线;M1\|c\|核心"` | 完整初始化：目录 + 五份模块文档 + README + 索引 |
| `scaffold.py --milestone NAME` | 新建轻量里程碑 `milestones/NNN-name/`（PLAN / HANDOVER / TEST-REPORT） |
| `scaffold.py --status` / `--list` | 只读：里程碑阶段、完成项、下一步、阻塞、缺失文档 |
| `apply_mod.py MODULE --root DIR [--dry-run] [--no-backup]` | 把 `mods/<模块>/{server,client,...}` 逐文件同步到 upstream |

用运行环境实际的 skill 根目录变量（如 `${CLAUDE_SKILL_DIR}`）拼路径；不确定就先用工具确认变量名，不要凭空假设。

## References

- `references/templates.md` — 模板清单与字段指引（模板正文在 `templates/`）
- `references/examples.md` — 填写示例：通用软件工程 + 游戏私服
- `references/workflow-details.md` — 完整流程、Lead 审查清单、回滚、FAQ
- `references/known-issues.md` — 已知问题与平台差异
