# AUDIT — 1.x 源码行为审计

基线 commit `b01947c`。以下全部来自源码，不来自 README/推测。

## 1. 文件 / 参数 / 输入 / 输出 / 副作用 / 问题

| 文件 | 参数 | 输入 | 输出 | 副作用 | 现有问题 |
|---|---|---|---|---|---|
| `scripts/scaffold-milestones.ps1` | `-Root`(必填) `-ProjectName`(必填) `-ModuleList`=`""` `-Upstream`=`""` | 项目名、模块串 `id\|slug\|name[\|STATUS]`（`;`分隔）、上游路径 | `<Root>/` 下根文档 + `mods/M*-*/` + 6 份文档 + `docs/模块索引.md` + `tools/apply-mod.ps1` | 建 5 个目录、建 junction、**无条件覆盖同名文件** | ①`.EXAMPLE` 写 `-Modules` 实为 `-ModuleList`；②SKILL.md 声称生成 `build-server.ps1` 等 5 个脚本，**实际只生成 `apply-mod.ps1`**；③无冲突检测、无 DryRun、无退出码 |
| `scripts/apply-mod.ps1` | `-ModuleDir`(必填) `-DryRun`(switch) | `mods/<模块>/<kind>/**`、可选 `mods/<模块>/sync-map.json` | 复制到 `<Root>/<map[kind]>/` | 建目标目录、`Copy-Item -Force` 覆盖 | ①无备份；②源目录缺失静默 `continue`；③无路径校验（`..`/绝对路径可穿越）；④无逐文件错误处理；⑤无退出码 |
| `install.ps1` | 无 | 仓库自身 | 复制到 `$DSH_HOME/skills/milestone-workstreams` | **`Remove-Item -Recurse -Force` 删旧目录后复制** | ①删除前不备份，不可恢复；②无 Python/SKILL.md 校验；③无 `--copy/--force` 语义 |
| `SKILL.md` | — | — | 144 行 | — | 常驻上下文偏大；脚本说明与实际不符 |
| `references/templates.md` | — | — | 110 行 | — | 与脚本内置模板重复（脚本注释亦承认"已内置"） |

## 2. 参数映射

| 1.x | 2.0 |
|---|---|
| `-Root` | `--root` |
| `-ProjectName` | `--project-name` |
| `-ModuleList` | `--modules` |
| `-Upstream` | `--upstream` |
| `-ModuleDir`（位置参数） | 位置参数 `module` |
| `-DryRun` | `--dry-run` |
| （无） | `--milestone NAME` |
| （无） | `--status` / `--list` |
| （无） | `--force` |
| （无） | `--no-backup` |

## 3. 原版目录结构（scaffold 实际产出）

```
<Root>/
├── AGENTS.md  HANDOVER.md  README.md
├── mods/  tools/  docs/  data/  upstream/
├── upstream/source        # 仅当 -Upstream 存在时创建 junction
├── docs/模块索引.md
├── tools/apply-mod.ps1
└── mods/M<N>-<slug>/
    ├── AGENTS.md  README.md
    ├── M<N>-REQUIREMENTS.md  M<N>-IMPLEMENTATION.md
    ├── M<N>-TEST-REPORT.md   M<N>-HANDOVER.md
    └── server/ client/ sql/ tests/
```

## 4. 模板清单（脚本内 here-string，共 8 份）

`tplRootAgents` `tplModuleAgents` `tplReq` `tplImpl` `tplTest` `tplHandover` `tplReadmeItem` `tplRootReadme` `tplRootHandover` + `docs/模块索引` + `tools/apply-mod.ps1` 内联。

## 5. 覆盖行为

- 全部 `WriteAllText`，**同名文件一律覆盖**，无备份、无提示
- 编码：`UTF8Encoding($true)` → **UTF-8 带 BOM**
- 换行：here-string 随源文件 CRLF；README 的 `__ROWS__` 用 `` `n `` 连接 → **该处 LF**，文件内 CRLF/LF 混排
- `upstream/source` 已存在则跳过，不覆盖

## 6. sync-map.json 真实语义（已确认）

```json
{ "server": "upstream/source/src", "client": "upstream/source-client/src/source" }
```

- 键 = **模块下的子目录名**（`server`/`client`/任意自定义如 `shared`）
- 值 = **相对 `<Root>` 的目标路径**
- 覆盖默认映射，逐键合并
- 源目录不存在 → 静默跳过

> 结论：与任务书假设一致，键是短键而非 `mods/foo/server`。Python 必须保持该语义。

## 7. DryRun 行为

`-DryRun` 只 `Write-Host`，**不建目录、不复制、不改文件**。Python 版需等价，并用测试证明前后文件系统完全一致。

## 8. 1.x 功能保留清单

- [x] 目录骨架 mods/tools/docs/data/upstream
- [x] 根 AGENTS.md / HANDOVER.md / README.md
- [x] 模块 6 份文档（AGENTS + README + 4 份 M<N>-*）
- [x] 模块子目录 server/client/sql/tests
- [x] docs/模块索引.md
- [x] tools/apply-mod.ps1 占位
- [x] upstream junction
- [x] ModuleList 解析与 DONE 状态
- [x] apply-mod 默认 server/client 映射
- [x] apply-mod sync-map.json 覆盖
- [x] apply-mod DryRun
- [x] 逐文件复制、目标覆盖
- [x] PowerShell 脚本保留（移入 legacy）
