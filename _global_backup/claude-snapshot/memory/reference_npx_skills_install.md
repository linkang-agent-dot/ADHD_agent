---
name: npx-skills-install
description: 用 npx skills add 从 git 仓库装/更新 skill 的固定姿势与落盘位置
metadata: 
  node_type: memory
  type: reference
  originSessionId: d45c1806-9e97-4044-acda-edd10fa9f03e
---

装/更新 skill：`npx skills add <git地址> --skill '<名字>'`（如 `git@git.tap4fun.com:skills/dingtalk-workspace.git --skill 'dws'`）。

- 实体落在 `~\.agents\skills\<名字>`，通过 **Junction** 链到 `~\.claude\skills\<名字>`（Claude Code）及 Cursor / Gemini CLI 等其他 agent 目录，一次安装多端生效。
- 重复执行 = 覆盖更新到仓库最新版，可放心重跑。
- 公司内部 skill 仓库前缀：`git@git.tap4fun.com:skills/`。已装：`dws`（钉钉全产品能力，2026-07-03）。

## ☠ dws skill 只装了说明书，没装 CLI（2026-10-19 补装）
- `npx skills add` 只落 SKILL.md（当时 references/ scripts/ 都缺），**钉钉 CLI 本体要单独装**：GitHub `DingTalk-Real-AI/dingtalk-workspace-cli` releases 下 `dws-windows-amd64.zip`（对 checksums.txt 验 sha256）→ 放 `C:\Users\linkang\bin\dws.exe`（v1.0.64）。
- ☠**撞名**：npm 全局有个无关的建站工具也叫 `dws`（`AppData\Roaming\npm\dws`，`--format` 报 Unknown arguments）。Git Bash 里 `~/bin` 排在前面能盖住；PowerShell 可能仍命中 npm 那个——判据 `dws --version` 应显示 `dws version v1.0.x`。
- 登录：`dws auth login --device`（后台跑，读输出拿授权链接给用户扫码，900s 过期）；`dws auth status --format json` 看 `authenticated`。
- 补 references：从 `git@git.tap4fun.com:skills/dingtalk-workspace.git` clone 后拷 references/ scripts/ 进 `~\.agents\skills\dws\`。
