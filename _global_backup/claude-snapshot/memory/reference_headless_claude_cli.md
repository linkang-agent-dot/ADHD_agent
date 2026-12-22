---
name: reference_headless_claude_cli
description: 本机脚本无头调 claude CLI（claude -p）的正确姿势——必须关 Stop hook 否则 JSON 输出被收工自检回复顶掉；走订阅无需 API key
metadata: 
  node_type: memory
  type: reference
  originSessionId: 4462650a-475a-4ef5-b2e1-05b0d53e1bcf
---

本机任何脚本/计划任务无头调用 claude CLI 时的固定姿势（2026-07-02 game-radar 切 Claude 实测）：

```
%APPDATA%\npm\claude.cmd -p --output-format text --model sonnet --settings "{\"hooks\":{\"Stop\":[]}}"
```
prompt 走 stdin。

**⚠️ 核心坑：Stop hook 污染输出**。用户 settings.json 配了 Stop hook（`pending_verify_gate.py` 收工自检），无头 `-p` 模式下它会追加一轮对话，`-p` 返回的"最终输出"变成模型对自检的回复，把真正的 JSON/答案完全顶掉。**必须 `--settings '{"hooks":{"Stop":[]}}'` 覆盖关闭**。 🔴**10-22 实测：这招不一定盖得住**（后台排查动过临时文件时自检照样拦，REPORT 被顶掉）——稳妥做法=spawn 带 env `X3_HEADLESS_LOOP=1`（`pending_verify_gate.py` 见到即放行）+ 用 `--output-format stream-json --verbose` 拼全部 assistant 文本再解析，见 `KB\方法论\X3线上BUG修复自动化流程.md`。

其他要点：
- 走订阅授权（`~/.claude` 凭据），**不需要 ANTHROPIC_API_KEY**（本机也没配）；计划任务以当前用户跑即可读到凭据。
- 副作用（可为加分项）：无头 claude 会加载 CLAUDE.md + memory，回答能结合用户自己的项目经验。
- 输出解析要容错：即便关了 Stop hook，最好仍从输出里正则抠 JSON（`re.search(r"\[.*\]", txt, re.S)`）。
- subprocess 用 `claude.cmd` 全路径（`os.environ["APPDATA"]\npm\claude.cmd`），Windows CreateProcess 可直接跑 .cmd。

活用例：[[reference_game_radar]] 的 `analyze.py analyze_with_claude()`。

## ⚠️ stdin 管道喂 prompt 会乱码，改用参数传或显式设 UTF8（2026-07-17 帕鲁情报巡检实测踩到）

- **现象**：`Get-Content $promptFile -Raw -Encoding UTF8 | & $claude -p ...`（管道喂 stdin）跑出来，claude 收到的 prompt 里中文全变问号（路径/文件名/指令文字乱码），靠上下文反查真实文件才恢复原意；巡检本身仍算"跑成功"（exit 0、报告按时写出），乱码是静默的，不看输出内容根本发现不了。
- **根因**：PowerShell 管道把字符串传给**外部（非 PS）可执行文件**时，用 `$OutputEncoding` 这个 preference 变量重新编码成字节流，而不是直接透传 UTF-8；Windows PowerShell 5.1 下 `$OutputEncoding` 默认常是系统 OEM codepage（中文系统=GBK/936），不是 UTF-8——中文字符经这层编码转换必坏。`-Encoding UTF8` 只管 `Get-Content` **读文件**这一步，管不到**管道传给外部进程**这一步，两处编码互相独立，光设前者没用。
- **两种脚本架构的风险对照**：稳定跑的 `daily_plan_scan.ps1`/`bug_scan.ps1` 都是把 prompt 当**命令行参数**传（`$null | & claude -p $prompt ...`，`$null |` 只是喂空 stdin 防止 CLI 卡死等 stdin，不涉及内容管道），参数走进程创建 API 不经 `$OutputEncoding` 转码，天然安全；`palworld_intel_scan.ps1`、`token_weekly_scan.ps1` 用的是 `Get-Content -Raw | & claude -p`（内容本身走 stdin 管道）架构，才踩到这个坑。
- **修法（已在两处落地，2026-07-17）**：管道架构的脚本在管道前显式 `$OutputEncoding = [System.Text.Encoding]::UTF8`，强制 PowerShell 用 UTF-8 给外部进程编码 stdin 内容。参数架构的脚本不受影响，无需改。
- **排查口诀**：任何 `claude -p` 调度任务如果发现 prompt 里的中文/结果内容莫名其妙"看起来像另一件事"（张冠李戴、指代不明、路径读不通但程序又正常退出写了文件），先怀疑 stdin 管道乱码，而不是模型理解错了——去 `_intel_last_output.txt` / `_handover_review_claude_out.txt` 之类的原始输出文件里肉眼查有没有问号乱码。新写管道架构的调度脚本，开头直接带上这行 `$OutputEncoding` 设置，别等踩坑。

## ☠ 探测「新会话有没有某 MCP 工具」别直接问，会假阴性（2026-09-22）

`claude -p "list your tools starting with mcp__UnityMCP"` → 答 **NONE**，但其实是有的。
根因：**MCP 工具在本机 harness 里是 deferred**（不进直接工具列表，只在 system-reminder 里报名字），模型按「我的工具列表」如实回答就成了 NONE。

**正确探法 = 让它跑 ToolSearch**：
```bash
"$APPDATA/npm/claude.cmd" -p "Use the ToolSearch tool with the query: unity editor gameobject prefab console. Then report the exact names of any tools it returned that contain 'Unity'." --output-format text --model sonnet --settings '{"hooks":{"Stop":[]}}'
```
实测返回 10 个：`manage_editor / read_console / manage_gameobject / manage_prefabs / find_gameobjects / refresh_unity / unity_docs / unity_reflect / manage_ui / execute_code`。

另：`--debug` 配 `-p` 在本机**不往 stdout/stderr 吐任何 MCP 连接日志**，别指望拿它判连通；判连通用 `claude mcp list`（它真起进程握手），判工具可见性用上面的 ToolSearch 探法。

## ☠ 长 prompt 别走命令行参数：Windows 命令行上限 32767 字符（2026-10-29 案子巡检实测）

- prompt 一旦塞进文档证据（>100KB）就超 CreateProcess 上限，报 `[WinError 2]`/`206` 类错误。
- 修法：python `subprocess.run([claude.exe, "-p", ...], input=prompt.encode("utf-8"))` 走 stdin。乱码只发生在 **PowerShell 管道**转码（见上节），python 直接喂 UTF-8 字节没问题，已实测中文正常。
- 同日另一坑：GitLab `projects/2859/merge_requests` **列表**接口 per_page=100 / `updated_after` 直接 500、翻页还吐坏 JSON；要「我近期做了啥」改用本地 `git -C C:\x3-project log --remotes=origin --author=linkang --since=…`（<1 秒）。单个 MR `/merge_requests/<iid>` 正常。活用例 `KB\方法论\tools\case_board_monitor.py`。
