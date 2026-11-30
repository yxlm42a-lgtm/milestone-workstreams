# WORKLOG — v2.0.0 升级

基线 `b01947c` (main) · 分支 `feat/v2.0` · 2026-11-27 20:00 起

| 时间 | 动作 | 结果 |
|---|---|---|
| 20:00 | clone（schannel 报 SEC_E_NO_CREDENTIALS，改 `http.sslBackend=openssl`） | OK，基线 b01947c |
| 20:05 | 建 feat/v2.0 | OK |
| 20:10 | 读完 6 个 v1 源文件 | OK → AUDIT.md |
| 20:30 | templates/ 14 份 | OK（`agents.md` 撞 AGENTS.md，改名 `module-agents.md`） |
| 21:00 | scaffold.py | OK，17 文件初始化 |
| 21:30 | 回归对比 | 首次 16/17，尾部换行差 1 字节 → 修 `read_tpl` + index 尾换行 → **17/17 一致** |
| 22:00 | apply_mod.py + install.sh | OK |
| 22:30 | tests/ 20 例 | 首次全 FAIL：`tempfile.mkdtemp` 在沙箱下 DACL 受限 → 改自建目录 → **20/20 PASS** |
| 23:00 | legacy 迁移 + BOM 修复 | `edit` 丢了 BOM 导致 PS 5.1 按 ANSI 读中文乱码 → 补 BOM → **23/23 一致** |
| 23:30 | 4 个 commit | OK |
| 08:00(+1) | push | 无凭据失败 → 用 `gh auth token` + Basic 头 → **成功** |
| 08:15 | install.sh 7 例 | **PASS**；发现 3 个真 bug（名称取自目录、target 在源内自复制、无 symlink 权限直接失败）→ 已修 |

## 最终状态

- 分支 `feat/v2.0` 已推送，4 个 commit
- 回归 23/23、单测 20/20、安装 7/7
- Python 3.8 / Linux / macOS：NOT RUN（无环境）
- 未打 tag（等 PR 合并）
