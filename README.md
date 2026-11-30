# milestone-workstreams

把大型项目拆成多个**里程碑工作区**（M0..Mn）的 DSH Skill。

一个里程碑 = 一个独立目录 + 一个独立会话；只读该里程碑的几份文档，做完写交接文档给下一个会话。内置 **Token 纪律** 与 **Lead 审查门**，适合长期、多模块、多会话的大项目。

## 适用场景

- 软件系统 / 游戏私服 / 插件平台 / 内容工程 / 系统迁移
- 任何"功能多、周期长、单会话上下文会爆"的项目

## 两种模式

| 模式 | 产物 | 用途 |
|---|---|---|
| 完整初始化 | `mods/M<N>-<slug>/` + 五份模块文档 + 根 README/索引 | 从零起一个多模块项目（兼容 1.x） |
| 轻量里程碑 | `milestones/NNN-name/` + PLAN/HANDOVER/TEST-REPORT | 在已有项目上追加一个里程碑 |

两种模式共用模板读取、路径校验与冲突保护逻辑，可以同时存在于一个项目里。

## 安装

```bash
./install.sh                      # 默认符号链接到 ${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}
./install.sh --copy               # 复制模式
./install.sh --force              # 覆盖同名 skill（先备份为 <name>.bak.<timestamp>）
./install.sh --target DIR         # 指定 skills 目录
```

Windows 兼容入口：`scripts/legacy/install.ps1`（已 deprecated，无备份）。

## 用法

```bash
# 完整初始化
python3 scripts/scaffold.py --root . --project-name "我的项目" \
  --modules "M0|baseline|项目基线审查|DONE;M1|core|核心系统;M2|feature|某功能"

# 追加轻量里程碑（自动编号 001-）
python3 scripts/scaffold.py --root . --milestone login

# 查看状态（只读）
python3 scripts/scaffold.py --root . --status

# 把模块源码同步到 upstream
python3 scripts/apply_mod.py M1-core --root .            # 默认备份
python3 scripts/apply_mod.py M1-core --root . --dry-run  # 只打印
python3 scripts/apply_mod.py M1-core --root . --no-backup
```

模块格式：`M编号|slug|中文名[|DONE]`，多个用 `;` 分隔。

## 脚本

| 文件 | 作用 |
|---|---|
| `scripts/scaffold.py` | 完整初始化 / 轻量里程碑 / 状态查看 / 安全追加 |
| `scripts/apply_mod.py` | 模块源码逐文件同步到 upstream，默认备份 |
| `install.sh` | 跨平台安装（符号链接 / 复制 / 覆盖备份） |
| `templates/` | 14 份模板，唯一来源 |
| `scripts/legacy/` | 1.x PowerShell，保留但 deprecated |

退出码：`0` 成功 / `2` 参数错误 / `3` 文件冲突或被拒映射 / `4` 部分失败。

## 文档

渐进式加载：默认只读 `SKILL.md`；按需再读 `references/` 下的 `templates.md`、`examples.md`、`workflow-details.md`、`known-issues.md`。

## 与 1.x 的差异

- 新增轻量里程碑模式、`--status`、`--force` 安全边界、`.mws-manifest.json`
- `apply_mod` 默认**备份**目标文件（1.x 无备份），可用 `--no-backup` 回到旧行为
- 新增路径与 symlink 越界防护
- 完整初始化输出与 1.x **字节级一致**（归一化 CRLF/BOM 后 17/17 文件相同）

## License

MIT
