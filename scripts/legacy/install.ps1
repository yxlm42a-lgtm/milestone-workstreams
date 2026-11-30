# DEPRECATED (v2.0.0) — 保留供 Windows 兼容与历史参考。
# 新用法：./install.sh [--target DIR] [--copy] [--force]
# 注意：本脚本遇到同名目录会直接 Remove-Item -Recurse -Force（无备份），
#       install.sh 会先备份为 <name>.bak.<timestamp> 再替换。
# 安装本 skill 到 DSH 用户 skills 目录
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$dshHome = $env:DSH_HOME
if (-not $dshHome) { $dshHome = Join-Path $env:APPDATA 'dsh-desktop\harness' }
$dest = Join-Path $dshHome 'skills\milestone-workstreams'
if (Test-Path $dest) { Write-Host "已存在，先删除: $dest"; Remove-Item $dest -Recurse -Force }
New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
Copy-Item $here $dest -Recurse -Force
Write-Host "已安装到: $dest"
Write-Host "重新打开 DSH 会话（或刷新 skill 目录）后即可使用 milestone-workstreams"
