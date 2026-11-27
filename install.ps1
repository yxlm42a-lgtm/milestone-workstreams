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
