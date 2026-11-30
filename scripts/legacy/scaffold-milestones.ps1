# DEPRECATED (v2.0.0) — 保留供 Windows 兼容与历史参考。
# 新用法：python3 scripts/scaffold.py --root DIR --project-name NAME --modules "..."
# 本文件行为已被 scripts/scaffold.py 完全覆盖，且已通过 17/17 文件字节级回归对比。
#requires -Version 5.1
<#
.SYNOPSIS
  生成"项目里程碑工作区"骨架。
.EXAMPLE
  .\scaffold-milestones.ps1 -Root "C:\Users\me\Desktop\MY-SERVER" -ProjectName "我的私服" -Modules "M0|baseline|基线审查|DONE","M1|core|核心系统"
#>
param(
    [Parameter(Mandatory = $true)][string]$Root,
    [Parameter(Mandatory = $true)][string]$ProjectName,
    [string]$ModuleList = "",
    [string]$Upstream = ""
)

$ErrorActionPreference = 'Stop'
$Modules = @($ModuleList -split ';' | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' })

function Write-Utf8([string]$Path, [string]$Content) {
    $dir = Split-Path $Path -Parent
    if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    [System.IO.File]::WriteAllText($Path, $Content, [System.Text.UTF8Encoding]::new($true))
}

function Fill([string]$Template, [hashtable]$Vars) {
    $out = $Template
    foreach ($k in $Vars.Keys) { $out = $out.Replace("__${k}__", [string]$Vars[$k]) }
    return $out
}

foreach ($d in @('mods', 'tools', 'docs', 'data', 'upstream')) {
    New-Item -ItemType Directory -Force -Path (Join-Path $Root $d) | Out-Null
}
if ($Upstream -and (Test-Path $Upstream) -and -not (Test-Path (Join-Path $Root 'upstream\source'))) {
    New-Item -ItemType Junction -Path (Join-Path $Root 'upstream\source') -Target $Upstream | Out-Null
}

# ---------- 模板（单引号 here-string，占位符 __X__ 替换） ----------
$tplRootAgents = @'
# AGENTS.md — __PROJECT__ 项目总规则

## 项目定位
__PROJECT__。上游源码在 upstream\（只读参考），自定义功能在 mods\M*。

## 里程碑工作流（强制）
每个模块产出 5 份文档：
1. AGENTS.md —— 模块规则 + 开工流程
2. M<N>-REQUIREMENTS.md —— 需求、验收标准、不做什么
3. M<N>-IMPLEMENTATION.md —— 实现方案、协议、文件清单
4. M<N>-TEST-REPORT.md —— 构建 exit code、测试结果、截图/DB 证据
5. M<N>-HANDOVER.md —— 下一步执行清单 + 给新会话的提示词

## 工作规则
1. 一个会话只做一个模块（上下文超过约 200K tokens 就开新会话）
2. 开工先读本模块 AGENTS.md → HANDOVER 下一步 → REQUIREMENTS → IMPLEMENTATION
3. 只改本模块目录；改上游时源码放 server/ 或 client/，用 tools\apply-mod.ps1 同步
4. 构建必须独占，构建前停掉其它构建进程
5. 交付必须带：变更文件清单、构建 exit code、测试结果、真机截图路径
6. 禁止：手改生成文件、擅自改数据库迁移、删其它模块文件
7. 编译 0 error 不等于验证通过；必须有截图/DB 证据

## Token 纪律
1. 每个会话只读本模块的 HANDOVER + REQUIREMENTS + IMPLEMENTATION 三份文档
2. 不通读其它模块、不通读上游全部源码；按 IMPLEMENTATION 的文件清单直接打开
3. 同一文件读过后不重复读
4. 上下文约 150K tokens 时立即写 HANDOVER 并结束会话，换新会话继续

## Lead 审查门（强制）
1. 模块完成一项任务后向 Lead 报告：变更文件 / 构建 exit / 测试结果 / 截图路径 / DB 证据
2. 等待 Lead 审查通过后再做下一项
3. Lead 决定：继续本模块 / 开新会话 / 调整优先级 / 返工
4. 不自行扩大范围

## 构建命令
服务端：（填写）
客户端：（填写）
'@

$tplModuleAgents = @'
# AGENTS.md — __ID__ __NAME__

本目录是本里程碑独立工作区。用 DSH 在此目录新建会话开发本模块。

## 规则
1. 开工先读本目录 README.md，再读 __ID__-HANDOVER.md 的「下一步（执行清单）」
2. 只改本目录文件；改上游时源码放 server/ 或 client/，运行 ..\..\..\tools\apply-mod.ps1 __DIR__
3. 构建必须独占
4. 完成时更新 TEST-REPORT（证据）与 HANDOVER（交接）
5. 不要动其它 M* 模块的文件

## 开工流程（新会话第一步）
1. 读 README.md 确认模块
2. 读 __ID__-HANDOVER.md 的「## 下一步（执行清单）」—— 这就是任务
3. 读 __ID__-REQUIREMENTS.md 确认验收标准
4. 读 __ID__-IMPLEMENTATION.md 了解已有实现
5. 逐项执行；每完成一项在 HANDOVER 打勾并写证据位置
6. 完成后更新 TEST-REPORT 和 HANDOVER
7. 清单为空 = 已完成，向 Lead 报告，不要自创任务

## 完成一项后的动作
1. 更新 HANDOVER 打勾 + 证据位置
2. 向 Lead 报告：变更文件 / 构建 exit / 测试结果 / 截图/DB 证据
3. 等 Lead 审查通过后，再做下一项

## 当前状态
__STATUS__
'@

$tplReq = @'
# __ID__ REQUIREMENTS — __NAME__

状态：__STATUS__

## 目标
（一句话）

## 需求清单
- [ ] 功能点 1
- [ ] 功能点 2

## 验收标准
- 构建 exit 0
- 测试 passed
- 真机截图 / DB 证据

## 不做什么
- 不改其它模块
- 不手改生成文件 / 迁移
'@

$tplImpl = @'
# __ID__ IMPLEMENTATION — __NAME__

## 方案
（实现思路）

## 协议 / 数据结构
（如涉及网络协议，写字段表）

## 文件清单
| 文件 | 作用 |
|---|---|
| | |
'@

$tplTest = @'
# __ID__ TEST-REPORT — __NAME__

## 构建
- 命令：
- exit code：

## 测试
- 测试：
- passed / failed：

## 真机证据
- 截图路径：
- DB 查询：
'@

$tplHandover = @'
# __ID__ HANDOVER — __NAME__

状态：__STATUS__

## 下一步（执行清单）
- [ ] 1. 读需求，列出实现文件
- [ ] 2. 实现功能
- [ ] 3. 构建并记录 exit code
- [ ] 4. 真机验证并截图
- [ ] 5. 更新 TEST-REPORT 与本文档

## 审查记录
| 项 | 状态 | Lead 意见 |
|---|---|---|
| | | |

## 已知问题
（无）

## 给新会话的提示词
你在 __ID__ __NAME__ 模块工作。先读本目录 AGENTS.md，按 HANDOVER 的「下一步（执行清单）」逐项执行，完成后更新 TEST-REPORT 与 HANDOVER。
'@

$tplReadmeItem = @'
# __DIR__

本模块（__ID__）交付文档：
- __ID__-REQUIREMENTS.md
- __ID__-IMPLEMENTATION.md
- __ID__-TEST-REPORT.md
- __ID__-HANDOVER.md
'@

$tplRootReadme = @'
# __PROJECT__

## 模块进度
| 模块 | 名称 | 状态 | 工作目录 |
|---|---|---|---|
__ROWS__

## 怎么开发
在 DSH 新建会话，工作目录选 mods\<模块>，首条消息：
读本目录 AGENTS.md 和 HANDOVER.md，按下一步执行清单逐项执行。

## 工具
tools\apply-mod.ps1 <模块> —— 模块源码同步到上游
tools\build-server.ps1 / build-client.ps1 / start-db.ps1 / start-server.ps1 / package.ps1
'@

$tplRootHandover = @'
# HANDOVER — __PROJECT__ 当前状态

## 已完成
（按模块填写）

## 当前环境
（数据库 / 端口 / 测试账号）

## 下一步
从 docs\模块索引.md 里第一个 TODO 模块开始，打开该模块 HANDOVER.md 执行清单。

## 已知遗留
（问题、风险、待验证项）
'@

# ---------- 根文件 ----------
Write-Utf8 (Join-Path $Root 'AGENTS.md') (Fill $tplRootAgents @{ PROJECT = $ProjectName })
Write-Utf8 (Join-Path $Root 'HANDOVER.md') (Fill $tplRootHandover @{ PROJECT = $ProjectName })

$rows = New-Object System.Collections.Generic.List[string]
$idxRows = New-Object System.Collections.Generic.List[string]
foreach ($m in $Modules) {
    $p = $m -split '\|'
    $id = $p[0]; $slug = $p[1]; $name = $p[2]
    $status = if ($p.Count -ge 4) { $p[3] } else { 'TODO' }
    $dir = "$id-$slug"
    $icon = if ($status -eq 'DONE') { 'DONE' } else { 'TODO' }
    $rows.Add("| $id | $name | $icon | mods\$dir |")
    $idxRows.Add("| $id | $name | $status | mods\$dir |")

    $d = Join-Path $Root "mods\$dir"
    foreach ($sub in @('server', 'client', 'sql', 'tests')) { New-Item -ItemType Directory -Force -Path (Join-Path $d $sub) | Out-Null }
    $vars = @{ ID = $id; NAME = $name; STATUS = $status; DIR = $dir }
    Write-Utf8 (Join-Path $d 'AGENTS.md') (Fill $tplModuleAgents $vars)
    Write-Utf8 (Join-Path $d 'README.md') (Fill $tplReadmeItem $vars)
    Write-Utf8 (Join-Path $d "$id-REQUIREMENTS.md") (Fill $tplReq $vars)
    Write-Utf8 (Join-Path $d "$id-IMPLEMENTATION.md") (Fill $tplImpl $vars)
    Write-Utf8 (Join-Path $d "$id-TEST-REPORT.md") (Fill $tplTest $vars)
    Write-Utf8 (Join-Path $d "$id-HANDOVER.md") (Fill $tplHandover $vars)
}

Write-Utf8 (Join-Path $Root 'README.md') (Fill $tplRootReadme @{ PROJECT = $ProjectName; ROWS = ($rows -join "`n") })
$idx = "# 模块索引`n`n| 模块 | 名称 | 状态 | 工作目录 |`n|---|---|---|---|`n" + ($idxRows -join "`n") + "`n"
Write-Utf8 (Join-Path $Root 'docs\模块索引.md') $idx

# ---------- tools 占位 ----------
Write-Utf8 (Join-Path $Root 'tools\apply-mod.ps1') @'
param([Parameter(Mandatory=$true)][string]$ModuleDir)
$root = Split-Path $PSScriptRoot -Parent
$mod = Join-Path $root "mods\$ModuleDir"
if (-not (Test-Path $mod)) { throw "module not found: $mod" }
Write-Host "module: $mod"
Write-Host "按模块 IMPLEMENTATION.md 写明的映射，把 server/ 与 client/ 同步到 upstream。"
'@

Write-Host "scaffold done: $Root"
Get-ChildItem $Root | Select-Object -ExpandProperty Name
