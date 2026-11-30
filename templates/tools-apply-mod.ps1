param([Parameter(Mandatory=$true)][string]$ModuleDir)
$root = Split-Path $PSScriptRoot -Parent
$mod = Join-Path $root "mods\$ModuleDir"
if (-not (Test-Path $mod)) { throw "module not found: $mod" }
Write-Host "module: $mod"
Write-Host "按模块 IMPLEMENTATION.md 写明的映射，把 server/ 与 client/ 同步到 upstream。"
