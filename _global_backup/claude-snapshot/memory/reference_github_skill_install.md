---
name: reference_github_skill_install
description: 从 GitHub 装第三方 skill 的本机做法 + 公司网 HTTPS 吊销检查失败的绕法
metadata:
  node_type: memory
  type: reference
  originSessionId: 3bfd1d82-df37-47f3-a4d9-ff382aa949c4
  modified: 2026-10-12T06:09:37.219Z
---

本机（公司网）从 GitHub 拉东西的坑与做法（2026-10-12 装 morluto/rea 时踩出）：

- ☠ `git clone` 大仓会断（`fetch-pack: unexpected disconnect` / `early EOF`）；`gh` CLI 未安装。
- ☠ curl 直连报 `CRYPT_E_REVOCATION_OFFLINE (0x80092013)` = schannel 证书吊销检查离线，**不是**网不通 → 加 `--ssl-no-revoke` 即可。
- 做法：`curl --ssl-no-revoke https://api.github.com/repos/<o>/<r>/git/trees/HEAD?recursive=1` 列树 → 只下 skill 目录的文件（`raw.githubusercontent.com/<o>/<r>/main/<path>`）到 scratchpad 新空目录 → 通读 + grep 可疑指令 → `cp -r` 到 `~/.claude/skills/<name>/`（先查同名不存在）。新会话生效。
- 已装：`reverse-engineer-anything`（来自 morluto/rea `.agents/skills/`）。**只是说明书**，真正干活要另注册 REA MCP 服务（`npx -y rea-agents@latest`，先跑只读 setup plan）；Ghidra/IDA/JADX 等引擎需自备。截至 10-12 MCP 未注册。
