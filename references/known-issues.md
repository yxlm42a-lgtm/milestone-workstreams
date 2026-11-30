# Known Issues

日期 | 场景 | 现象 | 建议 | 状态
---|---|---|---|---
2026-11-27 | v1.x `scaffold-milestones.ps1` | 只生成 `tools/apply-mod.ps1`，SKILL.md 却声称还生成 `build-server.ps1` 等 5 个脚本 | 以脚本实际产出为准；v2.0 文档已改成只描述真实产物 | 已修正
2026-11-27 | v1.x `apply-mod.ps1` | 覆盖目标文件前不备份 | v2.0 默认备份为 `<名>.<扩展名>.YYYYmmdd-HHMMSS.bak`，可用 `--no-backup` 关闭 | 已修正
2026-11-27 | v1.x `apply-mod.ps1` | `sync-map.json` 值可写 `../..` 或绝对路径，可写到项目外 | v2.0 校验键与值、解析真实路径、拒绝越界与 symlink 逃逸 | 已修正
2026-11-27 | v1.x `install.ps1` | 遇同名目录直接 `Remove-Item -Recurse -Force`，无备份 | `install.sh` 先 `mv` 为 `<name>.bak.<timestamp>` 再安装 | 已修正
2026-11-27 | 脚本编码 | v1 写 UTF-8 **带 BOM** 且 CRLF，README 表格行又是 LF，同文件混排 | v2 统一 UTF-8 无 BOM + LF；回归对比在归一化后 17/17 字节一致 | 已记录
2026-11-27 | Windows 沙箱 | `tempfile.mkdtemp()` 建的目录 DACL 受限，子目录写入报 `WinError 5` | 测试改用自建目录 `tests/_tmp/case-<uuid>`；`MWS_TEST_ROOT` 可覆盖 | 已规避
2026-11-27 | Windows 控制台 | 状态输出中文在 `pwsh -Command` 捕获下显示为乱码（`gbk` vs UTF-8） | 真实终端正常；脚本层不做特殊处理，测试断言只用 ASCII | 已知限制
2026-11-27 | Windows symlink | 非管理员/无开发者模式时 `os.symlink` 失败，symlink 逃逸测试无法执行 | 相关用例标 `NOT RUN`；`apply_mod` 用 `realpath` 校验，不依赖创建 symlink | 已知限制
2026-11-27 | 备份累积 | `.bak` 文件只增不减，长期会占空间 | 不做自动清理；人工确认最新版本可用后再删，见 `workflow-details.md` | 设计如此
2026-11-27 | 旧项目升级 | 1.x 项目没有 `.mws-manifest.json`，`--force` 无法靠清单判定 | 内置原版模板路径白名单（`KNOWN_RE`），旧项目也能安全覆盖 | 已兼容
2026-11-27 | Git Bash on Windows | `ln -s` 在未开开发者模式/`MSYS=winsymlinks:nativestrict` 时**静默复制**而非建链接，脚本仍报「installed (symlink)」 | 装完用 `[ -L "$DEST" ]` 复核；需要真链接请开开发者模式或改 `--copy` 显式复制 | 已知限制
2026-11-30 | install.sh 验证 | Windows + PortableGit bash、7 个用例（安装/重复/无 --force/--force 备份/--copy/--help/目标在源内） | 全部 PASS；Linux/macOS 未实测 | 部分验证

## v2.0.0 released
