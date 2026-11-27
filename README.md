# milestone-workstreams

把大型项目拆分为多个**里程碑工作区**（M0..Mn）的 DSH Skill。

每个里程碑 = 一个独立文件夹 + 一个独立会话；只读该模块的几份文档，做完写交接文档给下一个会话。内置 **Token 纪律** 与 **Lead 审查门**，适合长期、多模块、多人协作的大项目。

## 适用场景

- 软件系统 / 游戏私服 / 插件平台 / 内容工程 / 系统迁移
- 任何"功能多、周期长、单会话上下文会爆"的项目

## 它生成什么

```
<项目根>/
├── AGENTS.md            # 全局规则（构建/所有权/验收/禁改/Token 纪律/Lead 审查门）
├── HANDOVER.md          # 当前状态交接
├── README.md            # 项目总览 + 模块进度表
├── upstream/            # 上游源码（只读）
├── mods/                # 里程碑工作区
│   ├── M0-baseline/
│   │   ├── AGENTS.md
│   │   ├── M0-REQUIREMENTS.md
│   │   ├── M0-IMPLEMENTATION.md
│   │   ├── M0-TEST-REPORT.md
│   │   ├── M0-HANDOVER.md      ← 下一步执行清单
│   │   └── server/ client/ sql/ tests/
│   └── M1-.../
├── tools/               # apply-mod / build / start / package
└── docs/
```

## 安装

把本仓库放进 DSH 的用户 skills 目录：

```powershell
# Windows
$dest = Join-Path $env:DSH_HOME 'skills\milestone-workstreams'
New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
git clone <本仓库地址> $dest
```

或直接运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

安装后新开会话即可在 skill 目录看到 `milestone-workstreams`。

## 使用

对 AI 说：

> 用 `milestone-workstreams` 开发这个项目，规格在 `xxx.md`

流程：

1. AI 读规格 → 给出里程碑拆分表（M0..Mn + 验收标准）→ 你确认
2. AI 运行 `scripts/scaffold-milestones.ps1` 生成骨架和 5 份文档
3. 每个模块开一个新会话，工作目录选 `mods/M<N>-xxx`，首条消息：
   > 读本目录 AGENTS.md 和 HANDOVER.md，按"下一步（执行清单）"逐项执行。
4. 每完成一项 → 模块会话向 Lead（主会话）报告 → Lead 审查 → 决定下一步

## 脚本

| 文件 | 作用 |
|---|---|
| `scripts/scaffold-milestones.ps1` | 生成整个项目骨架（参数：Root/ProjectName/ModuleList/Upstream） |
| `scripts/apply-mod.ps1` | 把模块源码同步到上游树 |
| `references/templates.md` | 文档模板与拆分示例 |

### scaffold 用法

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/scaffold-milestones.ps1 `
  -Root "C:\Users\me\Desktop\MY-PROJECT" `
  -ProjectName "我的项目" `
  -Upstream "C:\path\to\upstream-source" `
  -ModuleList "M0|baseline|项目基线审查|DONE;M1|core|核心系统;M2|feature|某功能"
```

模块格式：`M编号|slug|中文名[|DONE]`，多个用 `;` 分隔。

## Token 纪律（核心设计）

1. 每个会话只读本模块的 `HANDOVER` + `REQUIREMENTS` + `IMPLEMENTATION`
2. 不通读其它模块、不通读上游全部源码
3. 上下文约 150K tokens 就写 HANDOVER 收尾，换新会话
4. 每完成一项 → 报告 Lead → Lead 审查批准 → 下一项

## License

MIT
