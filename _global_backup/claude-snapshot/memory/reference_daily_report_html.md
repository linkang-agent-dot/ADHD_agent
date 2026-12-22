---
name: reference_daily_report_html
description: 每日日报/工作节点已 HTML 化每天浏览器弹出，含通用 txt→HTML 渲染器
metadata: 
  node_type: memory
  type: reference
  originSessionId: c63c1018-eea1-4f38-a96b-ff6e2ad0358e
  modified: 2026-08-03T13:42:06.683Z
---

`~\.claude\scripts\` 下几个 Windows 定时任务的产出 HTML 化、每天用默认浏览器自动弹出：

- **通用渲染器** `render_report_html.py` —— `python render_report_html.py <in.txt> <out.html> [标题]`。无外部依赖，自带深色样式。同吃两种格式：①标题行+"N. 标题 —— 一句话"卡片+【段落】小节（日报）；②轻 markdown（`#/##/###` 标题、`|表格|`、`**粗体**`、`-/N.` 列表）。`#` 当页面大标题，`##`→h2，`###`→h3；整组都含 `——` 的列表渲染成卡片。**复用它，别再为别的报告现写 HTML**。
- **每日日报** `daily_report_scan.ps1`（21:00）→ `claude -p` 出 `每日日报\_latest.txt` → 渲染 `_latest.html` → 浏览器弹出（兜底 notepad txt）。
- **每日工作节点** `daily_plan_scan.ps1`（10:00）→ `claude -p` 出 `~\_daily_plan.txt` → 渲染 `~\_daily_plan.html` → 浏览器弹出 + 保留 flag/气泡。
- **节日日报**（X3/X2）走另一条：python 直接生成 HTML，`open_festival_report.ps1` + 任务 `ClaudeFestivalReportOpen`（09:20）每天开"今天更新过的"。

改这些 .ps1 注意 [[feedback_atomic_write_and_escape_pitfalls]]：含中文必须 UTF-8+BOM，否则定时任务静默崩。

## ⚠️ 用户交互会话里说「写个日报」的正确姿势（2026-08-03）
先查 `KB\工作计划\每日日报\{今天}.txt` 是否已被 21:00 自动任务生成（对比 `_latest.html` mtime 判有没有弹窗）。**已生成 → 只做增量补写**：自动版的固有盲区=漏掉 21:00 之后才推进的会话内容（08-03 挖孔立项就是这样漏的），对照 `_today_user_prompts.txt` 找漏项，补日报 txt 两份 + 同步回写工作line（三节增量行+五节排期行，python 按行号插入姿势见 C--Windows-System32 的 daily-report-format-prefs）+ 重渲 HTML 弹出。别从头重写一遍。

## ⚠️ 渲染器要扛住"模型换排版"（2026-07-27 修）
日报 txt 由 `claude -p` 每天现写，**排版会漂**：07-27 那版突然改用 `====` 框、`── N. 标题 ────` 小节头、`·` 项目符号 + 80 列硬回车折行。老渲染器只认 `1./①/-/*`，全掉进"普通段落"分支 → 一行一个 `<p>`，页面碎成一堵墙（132 个 `<p>`、0 个列表）。
**结论：日报生成端不可控，渲染器必须容错**。已加进 `render_report_html.py`（备份 `.bak.20260727`）：
- `====` 纯装饰行丢弃；`────`/`━━━`/`═══` 纯行 → `<hr>`；`── 标题 ────` → `<h3>`
- 列表标记扩到 `·` `•` 和状态 emoji（✅❌🔄⚠️⭐🔴🟡🟢🛟🎯）
- **缩进续行并回上一条**（列表项或上一段），中文↔中文拼接不加空格、涉及英数才留空格（`join_wrapped`）
修完今天 132`<p>`→4，49 `<li>`/9 `<h3>`；老格式（07-26/07-15/_daily_plan）逐字节零差异，07-21/22/24 只变好。以后再遇"日报页面很怪"先看是不是又漂了新符号，往这三处加规则，别改生成端 prompt。

**顺带（同日）**：顶栏由 1 个按钮改成 2 个——「📋 复制全文」+「📋 复制一句话版」。起因是一句话版渲染成卡片后拖选复制会碎（序号/标题/描述各成一块），而唯一那个按钮复制的是整份全文。`extract_oneliner()` 从源 txt 抠【一句话版本】小节塞进隐藏 `<pre id="copysrc1">`，没有该小节就不出这个按钮（如 _daily_plan markdown）。教训：**卡片好看但不可复制**，凡是给人"拿去粘贴"的小节，都要配一个复制按钮而不是指望拖选。

## ⚠️ claude -p 静默失败防线（2026-06-09 加，daily_plan_scan.ps1）
`claude -p` headless 即使退出码 0，也可能没真正写出 txt（实测 06-06~06-09 连续 4 天没写 `_daily_plan.txt`、日志却记"成功"，渲染步骤把旧 txt 重渲一遍 → HTML mtime 天天刷新但**内容冻在旧日期**，是 mtime 新/内容旧的静默失败，同源 [[feedback_daily_report_crossday_bleed]]）。
- 修复：渲染前加**新鲜度闸门**——校验 `_daily_plan.txt` 首行日期 == 今天(`-match [regex]::Escape($today)`)。`exitCode 0 且 fresh` 才算成功并渲染+弹成功气泡；否则记真失败(区分非0退出/退出0但txt未刷新)、**跳过渲染**(HTML 保旧 mtime 便于一眼看出今天没更新)、弹⚠️警告气泡。
- 其它两条同架构链路(daily_report/festival)如出现同样"看着更新实则旧"，照搬这道首行日期闸门。

## ⚠️ 人工说「做做日报」时先看 21:00 任务是不是正在跑（2026-09-22）
21:00~21:20 之间用户喊「做做日报」，**ClaudeDailyReport 很可能是 Running 状态**（正文 21:12 落盘、
工作line 回写到 21:17 才收尾）。判据：`Get-ScheduledTask -TaskName ClaudeDailyReport` 的 State。
⇒ **State=Running 就先等它退出再动**（`while ... State | grep -q Running; do sleep 30; done` 挂后台），
否则双写同一份产物，自动链最后那次覆盖会把人工增量整段吃掉（违反 [[feedback_no_two_agents_one_file]]）。

**自动链的两个固定盲区**（09-22 实测，等它跑完后要人工补）：
1. **正文 1~N 节 + 工作line 第五节回写会做，但【工作line 改动】【本可顺手补】【Codex 巡检】三节不追加**
   —— prompt 里它们排在优先级末尾，预算耗完就掉了。人工补扫时默认补这三节。
2. **21:00 之后（或临近）才收口的事会漏**。09-22 漏的是 MR !2632 累充白名单八行对齐（10:51 已合），
   自动版只记成了另一件「补 6 个包」。补漏靠 **GitLab API 实查当天 MR 状态**，别只读 transcript 自述。
3. **可视化同步（tree.json + _render_workline_html.py）事实上已死** —— `工作line_tree.json` mtime 停在 2026-07-10，
   而文件头仍宣称「日报回写时自动同步」。要么补跑要么改说明，别让它继续当假承诺。
4. **6d「Codex 巡检」节的口径已经失效** —— `CodexMemory\errata\open\` 09-22 实测积压 **1,078 条**，
   而 prompt 限「每天最多 3 条」⇒ 按此速率要 ~1 年才清完，这一节每天只是在复述同一个数字。
   要么改口径（批量归类 / 只挑近 30 天 / 历史条目直接归档），要么把它从日报链里摘掉。

## ⚠️ 别用 Stop-ScheduledTask 「停掉卡住的日报」（2026-10-15 实测）
用户嫌慢让「再跑一条」，我 21:20 `Stop-ScheduledTask ClaudeDailyReport` 后以为停了，结果**只杀了外层 ps1，里面的 `claude -p` 子进程照跑**：21:24 照常写出日报、21:25 回写工作line，21:26 才退出。真正丢的只有外层的**渲染 HTML + 弹窗**那一步（_latest.html 停在旧版）。
⇒ 判「卡没卡」看 `C--Windows-System32\<会话>.jsonl` 的 mtime 还在不在涨，在涨就是没卡（当天 21:00 起跑、21:26 才完，正常偏慢）；**别停任务**，等它写完再补增量。若已经停了：查 `每日日报\{今天}.txt` mtime，写出来了就只需手动 `render_report_html.py _latest.txt _latest.html` + 打开，再按 append_delta 补 21:15 后增量。
