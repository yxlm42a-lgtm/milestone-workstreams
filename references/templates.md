# 模板参考

模板正文在仓库 `templates/` 目录，`scaffold.py` 直接读文件生成，不在代码里硬编码。

## 1. 文件对照

| 模板 | 生成到 | 替换占位符 |
|---|---|---|
| `plan.md` | `milestones/NNN-name/PLAN.md` | `__NAME__` |
| `handover.md` | `milestones/NNN-name/HANDOVER.md` | `__NAME__` `__DIR__` `__STATUS__` |
| `test-report.md` | `milestones/NNN-name/TEST-REPORT.md` | `__NAME__` |
| `module-agents.md` | `mods/<ID>-<slug>/AGENTS.md` | `__ID__` `__NAME__` `__STATUS__` `__DIR__` |
| `module-requirements.md` | `mods/<ID>-<slug>/<ID>-REQUIREMENTS.md` | 同上 |
| `module-implementation.md` | `mods/<ID>-<slug>/<ID>-IMPLEMENTATION.md` | 同上 |
| `module-test-report.md` | `mods/<ID>-<slug>/<ID>-TEST-REPORT.md` | 同上 |
| `module-handover.md` | `mods/<ID>-<slug>/<ID>-HANDOVER.md` | 同上 |
| `agents-root.md` | `AGENTS.md` | `__PROJECT__` |
| `handover-root.md` | `HANDOVER.md` | `__PROJECT__` |
| `readme-root.md` | `README.md` | `__PROJECT__` `__ROWS__` |
| `readme-module.md` | `mods/<ID>-<slug>/README.md` | `__ID__` `__DIR__` |
| `index.md` | `docs/模块索引.md` | `__ROWS__` |
| `tools-apply-mod.ps1` | `tools/apply-mod.ps1` | 无 |

> 文档模板共 8 份（3 份轻量 + 5 份模块）；其余 6 份是完整初始化所需的根文档/索引/工具占位。全部集中在 `templates/`，不重复保存。

## 2. HANDOVER 必填字段

`--status` 只解析前四个标题，其余供人和下一个会话阅读。缺哪项就在交接时补哪项。

| 字段 | 标题 | 写什么 |
|---|---|---|
| 当前阶段 | `## Current Phase` | 一句话，如「实现中」「待验收」 |
| 已完成 | `## Done` | 已交付项 + 证据位置 |
| 下一步 | `## Next` | **带勾选框的具体动作**，可从零执行 |
| 当前阻塞 | `## Blockers` | 阻塞原因+需要谁决策；无则写「无」 |
| 已验证事实 | `## Verified` | 已跑通的命令/接口/数据，附路径 |
| 测试情况 | `## Test Status` | 构建 exit code、用例数、截图路径 |
| 重要文件路径 | `## Key Files` | 下一个会话要改的文件，直接给路径 |
| 技术决策 | `## Decisions` | 选了什么方案、为什么、否决了什么 |
| 注意事项 | `## Notes` | 坑、限制、别碰的地方 |
| 下一会话提示词 | `## Next Session Prompt` | 复制即用，新会话第一条消息 |

**「Next」为空 = 本里程碑已完成。** 此时新会话应向 Lead 报告，不要自创任务。

## 3. 写法要求

- **Next 必须可执行**：写「改 `src/auth/login.ts` 的 token 过期判断」，不写「优化登录」。
- **证据必须可点开**：路径、命令、截图文件名，不写「已测试」。
- **不要留空占位**：模板里的「（无）」是默认值，交付前替换。
- **模块五份文档沿用 1.x 标题**（`## 下一步（执行清单）` 等），不要改成轻量模式的四标题，否则 `--status` 对模块目录只报存在性、不解析内容。

## 4. 自定义

- 改模板直接改 `templates/*.md`，下次 scaffold 生效；不要改 `scaffold.py`。
- 新增占位符需同步改 `scaffold.py` 的 `fill()` 调用，否则会残留 `__X__`。
- 占位符格式固定为 `__大写名__`，别用 `{}` 或 `${}`，避免与 shell 冲突。
