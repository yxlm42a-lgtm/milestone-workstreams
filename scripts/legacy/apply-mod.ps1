# DEPRECATED (v2.0.0) — 保留供 Windows 兼容与历史参考。
# 新用法：python3 scripts/apply_mod.py <模块> --root DIR [--dry-run] [--no-backup]
# v1.x 无备份且不校验路径；v2 默认备份并做 symlink 越界防护。
#requires -Version 5.1
<#
.SYNOPSIS
  把某个里程碑模块的源码同步到上游源码树。
.DESCRIPTION
  约定：
    mods/<模块>/server/**  ->  <Root>/upstream/source/**        （服务端源码）
    mods/<模块>/client/**  ->  <Root>/upstream/source-client/** （客户端源码，若存在）
  可在模块目录放 sync-map.json 覆盖默认映射：
    { "server": "upstream/source/src", "client": "upstream/source-client/src/source" }
.PARAMETER ModuleDir
  模块目录名，例如 "M2-titles"
.EXAMPLE
  .\apply-mod.ps1 M2-titles
#>
param(
    [Parameter(Mandatory = $true)][string]$ModuleDir,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$mod = Join-Path $root "mods\$ModuleDir"
if (-not (Test-Path $mod)) { throw "module not found: $mod" }

# 默认映射
$map = @{
    'server' = 'upstream/source'
    'client' = 'upstream/source-client'
}
$mapFile = Join-Path $mod 'sync-map.json'
if (Test-Path $mapFile) {
    $custom = Get-Content $mapFile -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($p in $custom.PSObject.Properties) { $map[$p.Name] = $p.Value }
}

$copied = 0
foreach ($kind in $map.Keys) {
    $srcDir = Join-Path $mod $kind
    if (-not (Test-Path $srcDir)) { continue }
    $dstRoot = Join-Path $root $map[$kind]
    Get-ChildItem $srcDir -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($srcDir.Length).TrimStart('\')
        $dst = Join-Path $dstRoot $rel
        if ($DryRun) {
            Write-Host "[dry-run] $($_.FullName) -> $dst"
        }
        else {
            New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
            Copy-Item $_.FullName $dst -Force
            Write-Host "$kind -> $dst"
        }
        $copied++
    }
}
Write-Host "apply-mod done: $ModuleDir ($copied files)"
