---
name: reference_gemini_cli_antigravity
description: Gemini 命令行客户端=Antigravity CLI(agy)；Gemini CLI 个人账号 2026-06-18 已停服
metadata:
  node_type: memory
  type: reference
  originSessionId: fc0a073a-b31c-45d3-9779-234b2be5e0e8
  modified: 2026-11-23T03:17:24.809Z
---

- ☠ Gemini CLI（npm `@google/gemini-cli`）自 2026-06-18 起不再服务个人账号（免费/AI Pro/Ultra），Google 登录报 "This client is no longer supported for Gemini Code Assist for individuals"。只有付费 Gemini API Key 或企业 Code Assist 许可还能用。
- 替代品 = **Antigravity CLI**，命令 `agy`。2026-11-23 本机已用 `winget install --id Google.AntigravityCLI -e` 装好 1.5.14（路径 `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Google.AntigravityCLI_...\agy.exe`，已加进用户 PATH，要新开终端才认得）；升级用 `agy update`。
- 本机同时还装着 @google/gemini-cli 0.70.0，个人账号登不上，用户还没决定删不删。
- **Why:** 用户想要一个类似 Claude Code / Codex 的 Gemini 命令行端，先装了 Gemini CLI，登录时才发现个人账号已停服。
- **How to apply:** 用户再要 Gemini 命令行时，直接用 `agy`，别再推荐 Gemini CLI。
- （已过时，见下条）2026-11-23 实测：国内直连时 `agy models` 能列出模型（Gemini 4 Neon 等），但 `agy -p` 报 "Eligibility check failed ... not currently available in your location"，要走代理才能用（用户当时说不设代理）。多模型协同的落地入口=`KB\方法论\多模型协同\README_落地方案.md`。
- ✅ 2026-11-23 当天已解决：报「地区不可用」的根因是**账户 BUG**，不是网络（用户改好账户后直连可用，不需要代理）。`agy -p "..." --model gemini-pro-orchestrator-neon` 实测能正常回复。以后再报这个错，先查账户状态，别先怀疑网络。
- 11-23 无头评审用法：`agy -p "..." --model gemini-pro-orchestrator-neon --mode plan --sandbox --dangerously-skip-permissions --print-timeout 900s`。不加跳过权限的参数时，读图要用 command 权限，会被自动拒绝，结果空输出；超时设 300s 会超时，看 3 张图约需 6~10 分钟，建议放后台跑。把截图和 BRIEF.md 放进同一目录、cwd 设到那里。评审范本=`KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120\实机验收\自测_20261123\agy-review\`。
- leader 查 agy 窗口在干嘛：提示词历史=`~/.gemini/antigravity-cli/history.jsonl`(含 conversationId)；会话过程=`~/.gemini/antigravity-cli/brain/<conversationId>/.system_generated/logs/transcript.jsonl`(逐步含工具调用/GRFal 提交的 model=)。11-23 导量视频脚本窗口=5c97ac86，产物在 `KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\`。
- ☠11-24 实测无头 agy -p 一启动私有内存就 ~8.5G(非逐渐泄漏)，跑时 Monitor 设 >14G 或 E<6G 直接杀；11-23 无头 `agy -p` 跑 10 版导量脚本：22:03 已完成交付，但进程没退，私有内存涨到 **24GB**，把系统提交量顶到 78/85G、E 盘分页从 40→54G 吃光 E 盘。⇒ 无头 agy 任务必须 ①包一层看门狗：输出「已完成」或交付目录 README 出现后立刻结束进程 ②跑的时候 Monitor 盯 agy 私有内存，>8G 报警 ③别和 Unity+多窗口同时整夜跑。
- 11-24：普通 `agy` 交互窗口 leader 派不进（只吃键盘；`agy remote-control` 走 Google 云不可用）。可接入口=`agy acp`(ACP stdio)/`-p --input-format stream-json`/`--conversation <id>` 续会话。已派 Codex 01a20765-17a8 做「可派单 agy 对话窗口」`C:\ADHD_agent\AgyDispatch\`(agy_chat.py+send.py+reports)，做好后 agy 派单走它。
- 展示柜源片视频直链=`https://demo.tap4fun.com/showcase_e0dcba6e/` + 批次json里该条的 `mp4` 字段(如 media/b88/T2946.mp4)，要登录；批次json在 `KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\b*.json`。
- 🔴11-24 用户令：**别再用后台/无头 agy**（「感觉是有BUG」：一启动 8.5G、跑 10 分钟 0 产出）。Gemini 活一律进用户开的 agy 交互窗口（贴派单路径），等 AgyDispatch 派单桥做好再自动派。
- ✅11-24 **AgyDispatch 已交付+leader 验收通过**(☠leader 用 Start-Process 起的对话版窗口用户桌面看不见→用户令「就得派普通版本，不然我看不到」：在做 send_plain.py 注入用户自开的普通 agy 窗口，01a20765-eaf0；做好前给用户粘贴句)(10:35 派单→回「leader 验收收到」)：用户双击 `C:\ADHD_agent\AgyDispatch\agy_chat.cmd --session <名>` 开可对话窗口；leader `python C:\ADHD_agent\AgyDispatch\send.py list` / `send.py <名> <md>` 派单；回报 `AgyDispatch\reports\<名>.md`，盯用 `watch.py <名>`(codex_reports_watch 不认)。关窗口=Job Object 清整棵 agy 树。☠agy(ACP 或 -p)起步私有内存就≈8.5G，窗口 8G 告警是常态，同时最多开 1~2 个。
- ✅11-24 11:37 **普通 agy 窗口派单可用**：`python -X utf8 C:\ADHD_agent\AgyDispatch\send_plain.py list`(看 PID/会话/忙闲) → `send_plain.py <PID> <md>`(注入一行「读 <md> 并按要求执行（leader 派单）」+回车，忙/有草稿时排队) → Monitor `watch.py plain-<PID>`。用户自己开普通 agy 告诉 leader 即可派；首派=113620 小额随机转盘效果图。
- 11-24：send_plain 派单前先看目标窗口是不是用户自己在用(transcript 最近有步骤=忙)；用户在跑自己的活时派单只会排队到空闲，急的事请用户另开一个普通 agy 窗口。

- ☠send_plain 派单可能一直卡在 inbox（11-25）：窗口屏幕看着空闲，但 transcript_state 是 busy（上一轮有没结束的异步任务），worker 就一直不注入。发出 30 秒后要看派单进没进 `processing/plain-<PID>`；没进就用 `send_plain.py list` 换一个 idle=True 的窗口，原派单挪到 `failed/cancelled_by_leader/`。

## ☠agy 读哪些上下文（11-26 从 agy.exe 字符串核出来的）
- 启动时读：全局 `~/.gemini/GEMINI.md`、`~/.gemini/AGENTS.md`，加上 cwd 下的 `AGENTS.md`/`GEMINI.md` 和 `.agents/rules/`。11-26 两个全局文件都**不存在**；窗口一般从 `C:\Users\linkang` 起，只读到那份 `AGENTS.md`（CLAUDE.md 行为规范的副本）。
- **读不到** Claude 的 `MEMORY.md`、memory topic 文件和 `~/.claude/skills`。`brain\<cid>\` 只有 scratch，不跨对话保留记忆。⇒ Gemini「读不懂参考逻辑」的根因就在这。派单时要把需要读的 memory/KB 路径写全，或者建全局 `~/.gemini/GEMINI.md` 挂 memory 索引（11-26 用户批准已建，内容=开工读CLAUDE.md+MEMORY.md索引+美术必读清单）。
