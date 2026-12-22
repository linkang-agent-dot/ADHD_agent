---
name: reference_background_scheduled_tasks
description: "本机 Windows 计划任务里所有 Claude 自动任务清单（触发时间/脚本路径/产出），问\"后台有什么自动任务\"或要新增/改/停自动任务时先读"
metadata: 
  node_type: memory
  type: reference
  originSessionId: cc067ea9-0727-440e-9ade-fd05cb35fe86
  modified: 2026-10-28T01:54:23.946Z
---

本机（C:\Users\linkang）跑的 Claude 后台自动任务清单。查/改前先 `Get-ScheduledTask | ? TaskName -match 'Claude'` 核对实际状态（本文件是快照，可能漂）。

## 任务清单（2026-06-10 建，2026-09-04 实核）

> ⚠️ **2026-09-04 实核**：新增 `ClaudeX3AnniversaryMonitor`（周年庆，每小时 :40，首跑 exit 0 全绿）。
> 🆕 **2026-10-16**：万圣日报脚本 `skills/x3-festival-monitor/x3_halloween_daily.py` 已建（克隆周年；W1 102 服=114 去 2640~2750；对比侧=周年 96 服；白名单 100614(9 份累充相同 120 包)+强制并入弹弹乐锚点 130096-100、哈妮 CP644 2020011-15/17；demo=x3_halloween_daily）。**10-17 已建计划任务 ClaudeX3HalloweenMonitor（每小时 :30）**，W2 是否切 114 服未定。

> 🆕 **2026-10-16 晚**：万圣日报已改成按**实际开场时刻**对齐（`LAUNCH_TS=2026-10-16 15:46` 北京=iGame 审批放行；周年 `BENCHMARK_LAUNCH_TS=09-04 08:00` 准点）。分时 x 轴=开场后第 N 小时，同比=开场后 X 小时对 X 小时；`LAUNCH_EVENTS` 在图上打竖线（每日礼包下线/重上）。☠ 共用 `_arpc_weekly.py` 会把不足 7 天的周按比例放大（开场 0.2 天时显示 +1006%），⏳待用户定是否改成「不足 1 天不出核对行」（会影响各节日脚本）。
> ✅ **2026-09-23**：`ClaudeX3FestivalMonitor`（夏日节）用户确认干掉 → **Disabled**（未删）。空跑到 D96，每轮查数仓 ~30min。同日新增通用**自动收工** `skills\x3-festival-monitor\_festival_autostop.py`：`autostop_if_ended(FESTIVAL_END_TS)` 放 `if __name__=="__main__":` 里 main() 前（回算模式自动跳过），下线+24h 后按**脚本文件名反查**引用它的已启用计划任务→`schtasks /DISABLE`→exit 0，任务名不用写。**已通用接入全部 5 个 x3_*_daily.py**（夏日/世界杯/深海/马戏/周年）；**新节日监控脚本克隆自这些即自动带上**。⇒ 世界杯任务会在下一次触发时自动禁用；周年庆 10-03 08:00 后自动停。累充监控(cumulative)是滚动窗口无 END，不接。
> **仍在白烧 token 的死任务（待用户点头就删）**：`ClaudeX3WorldCupMonitor`（世界杯 7/20 已收，每小时 :35）· `WC-GuessDashboard-Daily12`（世界杯竞猜看板，决赛后无用，每天 12:00）。三个都 State=Ready。删法 `Unregister-ScheduledTask -TaskName X -Confirm:$false`，脚本照深海/马戏先例保留不删。

<!-- 旧版实核记录 -->
## 任务清单（2026-06-10 建，2026-08-18 实核）

> ⚠️ 2026-08-18 实核：**ClaudeX3WorldCupMonitor（世界杯7/20已收）/ ClaudeX3FestivalMonitor（夏日节6月已收）两个每小时监控仍 Ready/Running 在白烧 token**，WC-GuessDashboard-Daily12 同为决赛后待删项——待用户确认后清（删前按 CLAUDE.md「操作前防线：删文件前先列保留/删除清单」）。~~ClaudeX3CircusMonitor~~ **已删除（2026-08-18 用户确认「马戏可以关了」，Unregister，脚本 x3_circus_daily.py 保留照深海先例）**。ClaudeBugScan/ClaudePalworldIntel/ClaudeMorningPriority 三个 Disabled 属已知状态。用户计划周末新增自动化：候选=周末只读巡检(结算/邮件放行/数仓复验)、收官回归自动重跑、节日END自动禁用监控任务。

| 任务名 | 触发 | 干啥 | 脚本/prompt |
|--------|------|------|------------|
| **ClaudeMorningPriority** | ~~每天 09:00~~ **已停用** | 跨项目今日优先 top-3（长期产出失败，已并入 DailyPlan） | `.claude\scripts\morning_priority_scan.ps1` + `_prompt.txt`（保留未删，回退用） |
| **ClaudeDailyPlan** | 每天 10:00 | **今日工作简报**（跨项目 top-3 + X2 节点 timeline+Jira+BUG）→ HTML 弹浏览器 | `.claude\scripts\daily_plan_scan.ps1`（2026-06-15 改：显式 `--model sonnet5` + 预算 5→8）+ `daily_plan_prompt.txt` |
| **ClaudeBugScan** | ~~工作日每小时~~ **已停用(2026-07-06)** | 扫 Jira 名下未解决 BUG 写 `_my_bugs_summary.txt`；因当前无 QA、且 30 天烧掉约 $1649 名义 token 成本，用户要求停。任务保留未删，QA 回归后 `Enable-ScheduledTask ClaudeBugScan` 即恢复 | bug-scan skill |
| **X3NewBugDingTalk** | 每天全天每 5 分钟（10-27 改；10-23~10-27 每 20 分钟；原工作日 9-21 点每 30 分钟） | 10-20 起改跑 `KB\方法论\tools\x3_bug_dingtalk_loop.py`=BUG 钉钉闭环（新单自动排查→私聊方案→群回复→自动修→改 Jira），详见 `KB\方法论\X3线上BUG修复自动化流程.md`；旧通知脚本 jira_new_bug_dingtalk.py 已被取代 | 2026-10-19 建 / 10-20 改 / 10-23 加 AICS 直连+舆情群、sonnet 只判断 |
| **ClaudeFestivalReportOpen** | 每天 09:20 | 自动打开节日日报 HTML（扫 `KB\产出-数据分析\节日日报_实时\`；**2026-07-06 修复：改为把当天更新过的每份 `*_latest.html` 逐一打开**——原"只开最新一份"在多节日并行时永远只弹最后刷新的那个，世界杯/深海曾连续4天没被弹出。同日改：**脚本 -Prefix 改可选，默认循环 X3/X2/P2**，任务只调一次脚本） | `open_festival_report.ps1`（$scanDir）。⚠️改此任务两坑：schtasks `/tr` 有**261字符上限**(塞不下多次调用→让脚本自己循环)；`schtasks /change` 会**交互式要密码卡死**→改任务动作用 `Set-ScheduledTask -Action`。⚠️第三坑(2026-07-31)：`Register-ScheduledTask` 建每小时任务时 `-RepetitionDuration ([TimeSpan]::MaxValue)` 会报"任务XML值超出范围"——**无限重复=直接省略 -RepetitionDuration**（StartBoundary 在过去也没事，repetition 照常从下一个整点续跑） |
| **ClaudeP2CumRevMonitor** | 每天 09:12 | P2 大盘累计付费监控(近2个月滚动·全服·北京日切)：三张折线=日流水/累计/ARPU。节日=dim_iap.iap_type『混合-节日活动』(P2 dim表干净自带标记·无需白名单)，归属按日期窗切(拓荒节5/12-6/09→深海节6/10-7/01→世界杯竞猜7/02+·窗口由日流水曲线实测)。产出 `KB\产出-数据分析\节日日报_实时\P2累计付费日报_latest.html`。**P2节日占大盘44% vs X3仅6-10%**(2026-07-06首跑)。新节日=FEST_WINDOWS头部加一项 | `skills\p2-festival-monitor\p2_cumulative_monitor.py`(克隆X3版·TRINO_AWS/v1041.dl_user_order/pay_price无pay_status列) |
| **ClaudeDailyReport** | 每天 21:00 | 生成工作日报 txt + 回写 `工作line.md` 三/五节；**2026-08-03 加挂 6d Codex 错误仓库巡检**（扫 `~\.codex\errata\open\` 每天≤3条：double-check→成立的解决方案写正式知识库→移 resolved；日报末尾出【Codex 巡检】四件套节=问题/复核/方案/写入位置；fail-open 可整段跳过） | `_daily_report.py`（在 C--Windows-System32 项目目录）+ `daily_report_prompt.txt` 步骤6d |
| **ClaudeX3FestivalMonitor** | ~~全天每小时~~ **Disabled(2026-09-23)** | X3 节日收入监控（06-19 08:30 后转夏日节第三批 1910-1930） | [[x3]] x3-festival-monitor |
| **ClaudeX3SwitchBatch3** | 一次性 2026-06-19 08:30 | 夏日节日报 批二(1880-1900)→批三(1910-1930) 自动切换，跑完自删 | `skills\x3-festival-monitor\_switch_batch3.py`，详见 [[x3]] |
| **ClaudeX3WorldCupMonitor** | 全天每小时(:35) | X3 世界杯节日收入监控(D0=2026-06-26·全服1-98=server_id 1000-1970·累充100597·END 07-20)，产出 `KB\产出-数据分析\节日日报_实时\X3世界杯日报_latest.html`；决赛后(7/20+)删任务 | `skills\x3-festival-monitor\x3_worldcup_daily.py`(克隆夏日脚本仅改配置块)，详见 [[x3]] |
| ~~**ClaudeX3DeepSeaMonitor**~~ **已删除(2026-07-31 换马戏节)** | ~~全天每小时(:50)~~ | X3 深海节收入监控(D0=07-03·END 07-17)，节日结束用户要求换马戏节日报，已 Unregister；脚本 `x3_deepsea_daily.py` 保留未删 | [[x3]] |
| **ClaudeX3CircusMonitor** | 全天每小时(:50) | X3 马戏节收入监控(D0=2026-07-31 UTC0点·87服D35+显式清单1170-2290·累充100599/100600双份白名单相同61包·UTC日切·END 08-14北京08:00·对比侧=深海节59服)，产出 `KB\产出-数据分析\节日日报_实时\X3马戏节日报_latest.html`；8/14后删任务 | `skills\x3-festival-monitor\x3_circus_daily.py`(克隆深海脚本仅改配置块)，详见 [[x3]] |
| **ClaudeX3AnniversaryMonitor** | 全天每小时(:40) | X3 周年庆收入监控（D0=2026-09-04 UTC0点=北京08:00·**96服 D35+ 显式清单 1170-2630**（取自 iGame W1 部署单 w1_igame_payload_20260904.json）·累充 100601（100601/100602/100604 白名单集合相同 104 包）·UTC 日切·END 2026-10-05 08:00 北京 D0-D30（10-08 实测改，原 10-02 截掉三天）·对比侧=马戏节 87服），产出 `KB\产出-数据分析\节日日报_实时\X3周年庆日报_latest.html`，日志 `~\_x3_anniversary_daily_log.txt`；**2026-09-23 起一式两份**：脚本末尾调 `KB\方法论\tools\demo_publish.py` 同步推到 https://demo.tap4fun.com/x3_anniversary_daily/ （带内网登录闸门·固定URL·发布失败只打日志不影响本地）；10-02 后删任务（demo 页留着当归档或手动删） | `skills\x3-festival-monitor\x3_anniversary_daily.py`（克隆 x3_circus_daily.py 仅改配置块），详见 [[x3]] |
| **ClaudeHalloweenW2Reminder / W3Reminder** | 一次性 2026-10-26 10:30 / 10-31 10:30（10-16 建，过期 1 天自删） | 弹窗提醒用户：万圣段2/段3开了，照第一周做法在 MuMu 线上包等新 DLC→让 Claude 跑活动界面录屏验收 | `.claude\scripts\halloween_week_reminder.ps1 -Week -Content`（BOM，MessageBox） |
| ~~ClaudeHalloweenCompassMailReminder~~ **已删(10-16 方案改成补偿)** | ~~一次性 2026-10-18 10:30~~ | 弹窗：给万圣每日礼包新买家补发「罗盘预告」邮件（第一批 mailId 4888592） | 内联 MessageBox |
| **ClaudeX3HalloweenMonitor** | 全天每小时(:30)（2026-10-17 建） | X3 万圣节收入日报：W1 102 服、按实际开场 10-16 15:46 对齐、对比周年；产出 `KB\产出-数据分析\节日日报_实时\X3万圣节日报_latest.html` + demo https://demo.tap4fun.com/x3_halloween_daily/ ；日志 `~\_x3_halloween_daily_log.txt`；END 11-07 08:00 后 autostop 自动禁用 | `skills\x3-festival-monitor\x3_halloween_daily.py`（纯 python） |
| **ClaudeWorktreeAutoClean** | 每小时 :15（2026-10-09 建） | x3-project 闲置 worktree 自动清理：调 `x3_worktree_triage.py --json` 判安全→HEAD 与 logs/HEAD 都闲置≥120 分钟才删→删前把小的 ignored 文件备份到 `C:\ADHD_agent\_worktree_autoclean_backup\`；`~\.config\superpowers\worktrees` 孤儿只报不删；有删除/C盘<15G/有孤儿才弹气泡。纯 python 直调，不烧 token | `KB\方法论\tools\x3_worktree_autoclean.py`（`--dry-run` 可试跑）；报告 `KB\_自动流水\worktree清理\worktree清理_latest.md` + `autoclean_log.txt` |
| **ClaudeCaseBoardMonitor** | 每天 09:30 / 14:30（2026-10-29 建，StartWhenAvailable） | 在途案子半天巡检：GitLab 实查看板里每案提到的 MR（project 2859，!1000 以下老仓号跳过）+ 案子入口文档(P:/R:/W: memory、KB 目录说明)里比看板「更新」新的内容 + 本人 x3-project 近期提交标题(git log，GitLab MR 列表接口 500/坏 JSON 不能用) → 无头 claude **opus**(sonnet 每次判的集合不一样，10-29 换) 判 done→✅待归档 / drop→⏸暂停（在做/等人且≥14天没动且无14天内合入 MR，天数代码卡死不信模型）/ update→改卡在·下一步 → 写回 project_case_board.md（写前备份留30份；块被改过就跳过）+ 刷新看板 HTML，改动行带「- 巡检:」理由；有变化弹气泡。用户 10-29 要求（看板很多其实已完成/暂时丢弃） | `KB\方法论	ools\case_board_monitor.py`（`--dry-run`/`--no-llm`）；报告 `KB\_自动流水\案子巡检\案子巡检_latest.md`，bak/ 是看板备份，`_last_claude_out.txt` 排查用 |
| **ClaudeDiskAutoPurge** | 每天 12:40（2026-10-28 建，StartWhenAvailable） | C/D 过期过程稿自动清：`D:\KB_录屏过程稿` jpg/png>3天、TEMP 闲置>48h 会话目录、活会话拆帧旧帧>3天、x3_protogen_bak 留 5、x3_cfg_bak_*>2天。纯 python，不烧 token | `KB\方法论\tools\disk_auto_purge.py`（`--dry-run`）；报告 `KB\_自动流水\磁盘清理\磁盘清理_latest.md` + `purge_log.txt` |
| **ClaudeWindowIdleWatch** | 每 5 分钟（登录后起跑 + 一次性起点重复；2026-11-26 建，pythonw 无黑框，IgnoreNew，限时 4 分钟） | 窗口空闲/待反馈钉钉监控：扫 Claude(sessions/<pid>.json status+jsonl 尾)/Codex(thread-writer-locks 被占用+rollout 尾 task_started/complete)/Gemini(send_plain list+transcript 尾)，「停了」=一轮做完空闲≥10分钟且不在等后台/进程退出/在跑≥30分钟无写入，「需要反馈」=status=waiting/AskUserQuestion未答/末尾提问或阻塞关键词；每窗口每轮只报一次，22~9点只报需要反馈；leader linkang-e7 不报。纯 python，不烧 token | `KB\方法论\tools\window_idle_dingtalk_watch.py --once`（`--dry-run`/`--test`/`--idle-min`）；状态 `KB\_自动流水\window_idle_watch\state.json`、日志 `watch_log.txt`、可选 `config.json` 覆盖阈值；发送走 `x3_dingtalk_report.py` |
| **ClaudeX3CumRevMonitor** | 每天 09:10 | X3 大盘累计付费监控(近2个月滚动·北京日切)：**4个服段页签**(全服/世界杯1-98服/深海59服/总效果1-88服=成熟服基本盘·看节日净拉动认它·节日收入均已按服段过滤)×四张折线图(日流水/**节日占比%**(2026-08-24加:日占比+累计占比+各节日分线)/累计付费/ARPU)，总付费 vs 各节日(尼罗滚动/夏日/世界杯/深海·CASE链每单只归一个节日·复用包130020/021/1002001按时间窗归属)，**图上竖线标注各节日上线时间点**(含夏日批二/批三)；ARPU分母=当日总付费人数。产出 `KB\产出-数据分析\节日日报_实时\X3累计付费日报_latest.html`(文件名带"日报_latest"→09:20 FestivalReportOpen 会自动弹)。**新节日上线=FESTIVALS头部加一项(谓词+窗口+颜色+d0)，需要就SEGMENTS加服段页签** | `skills\x3-festival-monitor\x3_cumulative_monitor.py` |
| ~~**ClaudeX2FestivalMonitor**~~ **已删除(2026-06-29 D17 收工)** | ~~全天每小时(:05)~~ | X2 拓荒节日报(2026-06-12 D0~06-29 D17)，产出 `~\X2拓荒节日报_latest.html`；节日结束用户确认停，已 Unregister | [[reference_x2_festival_monitor]] |
| **ClaudeCodexLessonsWeekly** | 每周五 16:00 | Codex LESSONS 规则卡每周蒸馏巡检（2026-08-10 建）：扫 `CodexMemory\errata\open\` 中 checkpoint 后新增条目（≤80/次）→再犯的在 LESSONS.md 计数+1并移 resolved、新坑×2 提炼新规则、孤例留 open；健康检查（inject_lessons hook 在位/handoffs 体积>500MB 报警/open 剩余数）；**效果指标=周再犯次数**，某规则周内再犯≥3→报告标"建议升级 PreToolUse 硬拦截"。产出 `KB\_自动流水\Codex蒸馏\Codex蒸馏周报_latest.md`+日期归档（17:00 归纳周报可顺带带给用户）。首跑 2026-08-10 实弹全过。注：Stop hook 未被 --settings 真正关掉（merge 语义盖不掉），但本任务不解析 stdout、新鲜度闸门只认报告文件首行日期，无害 | `codex_lessons_distill.ps1`(BOM) + `codex_lessons_distill_prompt.txt` + `headless_settings.json`；checkpoint=`CodexMemory\errata\_distill_checkpoint.txt`；sonnet+$5 |
| **ClaudeTokenWeeklyReport** | 每周五 17:00 | ①Token 用量周报 ②**本周归纳清单**(2026-06-15加挂)：扫7天KB/memory改动→`claude -p`按模块列「知识\|对应模块\|来源」→`~\归纳验收周报_latest.md`+气泡。两步独立fail-open。**产出已迁中文名+流水归档(2026-07-06)**：`KB\_自动流水\Token周报\Token周报_{date}.md/html`+`Token周报_latest.html`，两个 py 已同步改路径/文件名；工作line每日备份同步迁 `KB\_自动流水\工作line备份\`（daily_report_scan.ps1 $bakDir 已改，带BOM保存） | `token_weekly_scan.ps1`(末尾归纳段) + `token_weekly_report.py`/`_html.py`(token) + `handover_review_prompt.txt`(归纳) |
| **WC-GuessDashboard-Daily12** | 每天 12:00(北京) | X3世界杯竞猜运营看板：拉iGame(prod)实时竞猜+赛程交叉分类→对阵总览/已上线/待上线/待发奖/已发奖 HTML | `KB\产出-数值设计\X3_世界杯\_gen_竞猜运营看板.py`(数据源 `wc_dashboard_data.json`:对阵确定加schedule、发完奖加settled);产出 `..\世界杯竞猜运营看板.html`;决赛后删任务。⚠️任务**直调python.exe+脚本路径**(非.bat·中文路径在cmd/.bat下Task环境编码崩→result1;直调python Unicode传参=result0) |
| **ClaudeX3PiggyBankDaily** | 每天 10:30 | 异国美酒储蓄罐回归报告**每日图表更新**:拉datain日数据→重绘ARPPU/日流水折线+储蓄罐vs纯异国美酒礼包堆叠面积+大盘均值线→回写HTML(只更图表+数据截至日期;漏斗/表/KPI是上线窗快照不动)。**纯python直调**(非claude -p、非.bat) | `KB\产出-数值设计\X3_异国美酒储蓄罐\_daily_update.py`(import ai-to-sql的_datain_api.execute_sql,DATAIN_API_KEY走User环境变量,q()带3次重试抗datain抖动);产出 `..\异国美酒储蓄罐_增加档位分析.html` |
| **ClaudeWeeklyBackup** | 每周一 12:00 | **全局 .claude 周镜像备份**：把 `~\.claude` 的 memory/agents/hooks/settings.json/skills(仅文本代码配置且单文件≤512KB) robocopy /MIR 到 `C:\ADHD_agent\_global_backup\claude-snapshot\`；commit+push 由每日 18:00 的 **PushADHD** 任务顺带完成（☠ 10-28 实撞：10-21 auto sync 收进一个 109MB zip ⇒ GitHub 100MB 硬上限拒收，PushADHD **静默推送失败 6 天**、只 commit 不报错；判据 `git status -sb` 的 ahead N 持续增长；修法=逐个 commit-tree 重建未推送提交剔大文件 + 加 .gitignore，备份分支 `backup/before-strip-zip-20261028`；查大文件 `git rev-list --objects origin/main..HEAD | git cat-file --batch-check` 按 size 排）（git 里 auto sync commit 落在周一 18:00）。周一 12:00 后改的 memory/skill 要等下周一才进快照；日志 `_global_backup\backup_log.txt`（2026-07-13 核实自动在跑） | `C:\ADHD_agent\scripts\weekly_global_backup.ps1` |
| **帕鲁情报巡检**(计划任务名待核对,脚本已就位) | 每天 12:00/18:00 | 幻兽帕鲁1.0 情报巡检：B站增量+WebSearch(补丁/meta)扫描，判定有无真情报(新补丁/强度共识变化/图鉴数据错误/新玩法验证)，有则小改攻略合集HTML(`C:\Users\linkang\Desktop\幻兽帕鲁1.0_攻略合集\`)，报告写 `KB\_自动流水\帕鲁情报\帕鲁情报_latest.md`。⚠️stdin管道喂prompt乱码坑2026-07-17已修(见下条+[[reference_headless_claude_cli]]) | `C:\ADHD_agent\skills\palworld-tools\palworld_intel_scan.ps1` + `palworld_intel_prompt.txt`；状态 `intel_state.json`(bili_last_ts增量水位) |
| **ClaudeCodexLessonsWeekly** | 每周五 16:00 | Codex LESSONS 规则卡每周蒸馏：扫 `CodexMemory\errata\open\` checkpoint 后新增（≤80条/次）→再犯计数+1/同类≥2提炼新规则→移resolved；健康检查(inject hook在位/handoffs<500MB/open余量)；产出 `KB\_自动流水\Codex蒸馏\Codex蒸馏周报_latest.md`(+日期归档)，新鲜度闸门认首行日期；某规则周内再犯≥3→报告建议升级硬拦截。首跑2026-08-10基线：再犯1/新规则1/open剩412 | `.claude\scripts\codex_lessons_distill.ps1` + `codex_lessons_distill_prompt.txt`（checkpoint=`errata\_distill_checkpoint.txt`），机制见 [[codex-cli-docs]] LESSONS 节 |
| **GameRadar-Daily** | 每天 09:00 | 策略游戏雷达(中/美/日) + 八款游戏新活动/界面线索；HTML 弹浏览器，图内嵌单文件 | `C:\Users\linkang\game-radar\run_daily.ps1`（纯 Python；退出码+mtime 闸门，详见 [[reference_game_radar]]） |
| **ClaudeMorningPriority/X3Monitor 退出码偶发 1** | — | 退出码 1 不一定真失败（claude -p 退出码不可靠）；DailyPlan 有新鲜度闸门兜底，X3Monitor 看产出 HTML 是否当日刷新判断 | — |

## 关键架构

- **晨间简报合并（2026-06-10）**：原本 09:00 MorningPriority（跨项目 top-3，极简 txt）+ 10:00 DailyPlan（只 X2，详细 HTML）两次弹窗冗余，且 MorningPriority 长期产出失败（`_今日优先.txt` 根本不存在）。
  合并方案 = **以 DailyPlan 健壮脚本为底盘**（有新鲜度闸门/HTML 渲染/flag/失败气泡），把跨项目 top-3 加成报告最顶一节，X2 详情保留在下。10:00 一次弹窗。MorningPriority 停用（脚本未删，可回退）。
- **新鲜度闸门**（daily_plan_scan.ps1 核心）：claude -p 退出码 0 也可能没真写出今日 txt（静默失败）→ 脚本校验 `_daily_plan.txt` 首行含今日日期才渲染 HTML，否则保留旧 mtime + 弹失败气泡。所以**改 prompt 时首行必须保持 `# {标题} {today}` 含日期**，否则闸门会判失败不渲染。
- **工作line.md = 单一事实源**：`C:\ADHD_agent\KB\工作计划\工作line.md`，每晚 21:00 DailyReport 自动写回三/五节（timeline 状态 + deadline 速查），早上 DailyPlan 读它出 top-3。三者闭环。

## ⚠️ claude -p 调度任务静默失败通用根因（2026-06-11 修，DailyPlan+DailyReport 同时中招）

- **现象**：claude -p 退出码 0，但目标 txt 没刷新到今日 → 新鲜度闸门判失败、弹失败气泡、HTML 保旧 mtime。两个日报 06-09~06-11 连续静默失败。
- **根因**：**预算在走到「写文件」步之前就被耗尽**。
  - 早间 DailyPlan：Jira curl 用 `currentUser()` 致 400 + curl SSL handshake 偶发失败，agent 反复重试烧光 `--max-budget-usd 5`。
  - 晚间 DailyReport：重负载日（如 132 条提问 + 改 工作line.md + 写 2 文件）$5 不够。
  - （另：06-07 两个任务都因 `claude.cmd` 不在 PATH 报错，是独立的环境问题，已自愈。）
- **修法（已落地，可复用到任何 claude -p 调度 prompt）**：
  1. prompt 里把**写文件设为最高优先级**：明确「先把核心内容写盘保底，再做次要分析/回写」，并把外部依赖（Jira 等）限「最多重试1次，失败就跳过继续」。
  2. 外部查询用**验证过的健壮写法**（Jira：`assignee=linkang`+`statusCategory!=Done`，SSL 失败走 PowerShell+Tls12，见 [[reference_jira]]）。
  3. **重负载任务预算给够**：DailyReport 已从 `--max-budget-usd 5` → `8`。
  - 排查口诀：先看 `_daily_plan_log.txt`/`_daily_report_log.txt` 区分「exit≠0(环境/PATH)」还是「exit 0 但未刷新(预算耗尽/没写盘)」；后者去对应 prompt 加写盘护栏 / 提预算。

## ⚠️ DailyReport 瞬时静默失败 → 加自愈重试（2026-06-15）

- **现象**：`ClaudeDailyReport`（21:00）06-12~15 连续 4 天失败 —— `claude -p` 退出码 0 但没写出今日 `_latest.txt`，新鲜度闸门判失败、`_latest.txt` 冻在 06-11。`--model opus` / `$null|` 喂 stdin / `--max-budget 8` 三道已知修复当时都在了。
- **定位**：交互环境用**原样命令**手动复现（把 `_latest.txt` 设回过期态再跑）→ **176s 正常写出、exit 0、成功**。即命令本身没 bug，是 21:00 headless 跑的**瞬时态**失败（API 抖动/模型路由/资源争用，重跑即好）。无法在交互会话稳定复现。
- **修法（已落地）**：`daily_report_scan.ps1` 把 `claude -p` + 新鲜度闸门包进**最多 3 次自愈重试循环**，刷新到今日即 break；每次尝试写日志。re-run 必成立 → 重试能兜住这类瞬时失败。备份 `daily_report_scan.ps1.bak.20260615b`。
- 排查口诀：DailyReport 失败先看是否「exit 0 但 _latest.txt 没刷新」；是 → 八成瞬时态，手动 `Start-ScheduledTask ClaudeDailyReport` 或直接重跑命令多半即好；重试循环现已自动兜底。同源 DailyPlan 若复发可照搬此重试块。
- **重试仍救不回的两种实测（06-16/06-17）**：① 06-16 三次重试全失败、第3次 exit 1 报 `API Error: The socket connection was closed unexpectedly`——21:00 那一刻 API 网络层整段抖、背靠背重试撞同一波；② 06-17 三次全 exit 0 但不写盘、**无任何报错**——claude 真返回成功却没写文件。两次都是手动重跑即成。
- **增强（2026-06-18 落地，仍在观察）**：(a) 重试改**带间隔退避** `@(0,120,240)` 秒，跨过 21:00 短时提供商抖动（治 socket 类）；(b) **每次尝试把 claude 完整输出+真实耗时落盘** `~\_daily_report_attempts.txt`（治"exit 0 不写盘"——此前成功路径不记 $result，连日失败手里没证据；下次失败看这个文件即可判断 claude 报错/没调Write/预算耗尽/提供商degraded）。备份 `daily_report_scan.ps1.bak.20260615b`。**根因尚未坐实**，靠 attempts 文件取证后再定。
- ⚠️ 猜测但未证实：用户频繁切 team/onehub provider，若 21:00 活跃 provider 是 onehub 且不稳，claude -p 可能拿到 degraded 响应/空结果却 exit 0。等 attempts 取证。

## 🎯 DailyReport 连续失败真根因坐实（2026-06-25，前面所有猜测作废）

- **真根因**：`ClaudeDailyReport` 计划任务 cwd=`C:\Windows\System32`，`claude -p` 据此加载的是 **`C--Windows-System32` 项目的 memory**（不是 `C--Users-linkang`！）。那里的 `daily-report-from-transcripts.md` 把日报输出路径写成旧的 **`C:\Users\linkang\工作日报_{date}.txt`**（home，错），claude 听 memory 不听 prompt → **每晚都成功生成、却写错地方**；新鲜度闸门只认 KB `每日日报\_latest.txt`，永远判失败。06-08~06-24 home 里堆了 16 份 `工作日报_{date}.txt` 就是铁证。
- **为什么之前查不出/手动跑能成**：① 手动跑 cwd=`C:\Users\linkang` → 加载 linkang memory（无此坑）→ 听 prompt 写对 KB ✅；② 脚本成功路径不记 $result，直到 06-18 加了 `_daily_report_attempts.txt` 才抓到 claude 自报"日报已生成：C:\Users\linkang\工作日报_2026-06-24.txt"——一眼看穿写错路径。**之前"瞬时态/socket/provider"全是误判**（socket 那次 06-16 是真插曲，但不是连续失败主因）。
- **修法（2026-06-25 落地，治本+兜底）**：① 改 `C--Windows-System32\memory\daily-report-from-transcripts.md`+`daily-report-format-prefs.md`，顶部钉死输出路径=KB `每日日报\{date}.txt`+`_latest.txt`、首行须含今日日期；② `daily_report_scan.ps1` 加路径漂移保险：闸门没过但 home 有今日 `工作日报_{today}.txt` 就自动搬到 KB 救活。
- **通用教训**：调度任务 cwd 决定 `claude -p` 加载哪个项目 memory；System32 cwd 的任务（DailyReport/BugScan）吃 `C--Windows-System32` memory，别以为是 linkang 的。改这类任务行为先看它的 cwd→对应 memory 目录。

## 🔁 晨报/日报合并升级：晨报改跨项目任务规划版 + 工作line 回写强化（2026-07-08）

- **背景**：工作line.md 三/五节自 06-24 起断档半个月没自动刷新。两个根因：① 21:00 prompt 把回写(6b)排在"预算护栏"之后，预算紧就被跳过；② "今日无变化就不动文件"被宽松判定——日期自然推进（倒排表过期）没被当成变化。07-07 的 API 断连只是叠加事故。
- **改法（已落地）**：
  - `daily_plan_prompt.txt`（10:00 晨报）**重写（07-08 当天用户二次收敛为极简两节版）**：只输出 ①Deadline 倒排表(14天内·算剩N天) ②"今天可以做"清单(≤6条·必做在前)。不拆细、无 top-3/挂起/X2周期等独立节；Jira 全项目查询保留但只当输入不单独成节。数据源=工作line 五节；开头带"工作line 超 3 天没更新就顶部报警"自检；首行闸门格式 `# 今日工作简报 {today}` 未动。
  - `daily_report_prompt.txt`（21:00 日报）6b 回写强化：明确回写=第二优先级不许因预算跳过；"无变化"须过三关（无过期日期/无实际推进/无新决定）才成立，**日期自然推进本身就是变化**；动了文件必须同步改「最后更新」为今天。6b(1) 改成固定节【今日 timeline 完成情况】：逐条对照当天早上 `_daily_plan.txt` 的"今天可以做"清单标 ✅/🔄/❌(没动的写滚明天)，简报缺失则对照工作line 五节今天到期项，全节≤8行。
- **验证口径**：次日早看 `_daily_plan.txt` 是否新格式；晚看工作line「最后更新」是否=当天。工作line 内容 2026-07-08 已手动刷新到位（世界杯R16收尾/深海节运营期），回写从当晚起接手。
- **工作line 可视化（2026-07-08 同日加）**：`KB\工作计划\工作line_tree.json`（层级数据：主工作流→分支→每件事）+ `_render_workline_html.py`（渲染器）→ `工作line_可视化.html`（可折叠甘特，本地直开）。21:00 日报 prompt 6b(3) 会在工作line 有变化时同步 json+重渲（fail-open）。手动刷新=改 json 后跑一次渲染器。status 枚举：done/active/critical/pending/external/auto/paused。

## ⚠️ DailyReport 新鲜度闸门被 10:00 早版打穿（2026-07-08 修）

- **现象**：07-07 21:00 claude -p 第 1 次就 API 断连（exit 1, `Connection closed mid-response`），但 3 次重试一次没触发——直接判失败收场，当天只剩 10:00 早版（半天内容），HTML 没刷新、没弹窗。
- **根因**：自从加了工作日 10:00 早版（也写 `_latest.txt`，首行含当日日期），21:00 的新鲜度闸门"首行含今日日期"**在跑之前就恒为真**——闸门形同虚设：失败被误判 fresh 跳出重试循环，最终又因 exit≠0 判失败，重试机制整个失效。
- **修法（已落地）**：① 闸门加 mtime 校验——`_latest.txt` 必须在**本次尝试开始之后**被写过才算 fresh；② 最终成功判据从 `exit 0 且 fresh` 改成只看 fresh（claude -p 退出码不可靠，写完盘才断连不该白扔）。备份 `daily_report_scan.ps1.bak.20260708`。
- **通用教训**：新鲜度闸门若只查"内容像今天的"，任何**同日更早的写入方**（早版/别的任务）都会打穿它；正确判据 = 内容新鲜 **且** 本次运行期间写的（mtime > 尝试起点）。DailyPlan 等同架构链路如加早版也要照搬。
- 07-07 当天日报已于 07-08 手工补齐全天版（`每日日报\2026-07-07.txt` 重写 + 2026-07-07.html）。

## ⚠️ DailyReport「内容出了但没弹窗」= 任务 ExecutionTimeLimit 掐死渲染步（2026-07-28 修）

- **现象**：用户报「7.28 日报没出」。实则 `每日日报\2026-07-28.txt` + `_latest.txt` 都已写出（21:25/21:27，20KB，内容完整），工作line.md 也回写了（21:34）；**只有 `_latest.html` 冻在 07-27** → 浏览器没弹 → 用户以为没生成。
- **根因**：任务 `ClaudeDailyReport` 的 `ExecutionTimeLimit` 是默认 **PT30M**。21:00:15 起跑，claude -p 单次耗时已涨到 >25min（7/25 218s → 7/26 307s → 7/27 884s → 7/28 >1500s），21:30 到点整个任务被系统终止（LastTaskResult=**267014 = SCHED_S_TASK_TERMINATED**），日志停在「第 1/3 次尝试」没有结果行；ps1 里排在 claude 之后的**渲染 HTML + Start-Process 弹窗**从没执行。（claude 子进程反而活过了终止继续写完盘，所以内容齐全。）
- **修法**：`Set-ScheduledTask` 把 ExecutionTimeLimit 改 **PT2H**（脚本自带 3 次重试+退避 @(0,120,240)，最坏 ~50min，30min 一旦真进重试必被掐）。补今天：`python ~\.claude\scripts\render_report_html.py "<KB>\每日日报\_latest.txt" "<同目录>\_latest.html" "每日工作日报"` 再 `Start-Process` 那个 html。
- **排查口诀（区分三种"日报没出"）**：① txt 没今日 → 真没生成，看新鲜度闸门那几节；② **txt 有今日但 html mtime 是昨天 → 就是本条，看 LastTaskResult 是不是 267014**；③ 都新但没弹 → Start-Process/默认浏览器问题。
- **通用教训**：给 `claude -p` 调度任务加重试/加预算时，**必须同步核对任务的 ExecutionTimeLimit 覆不覆盖得住最坏耗时**，否则重试机制自己就会把任务顶到超时被杀，且尾部的产出/通知步骤全部丢失（失败还很隐蔽——内容是对的，只是没人看见）。
- 遗留：`工作line_tree.json` / `工作line_可视化.html` 仍冻在 07-10（6b(3) 同步链路 fail-open 且未固化），与本次无关。

## ⚠️ 调度脚本 `claude -p` 不带 `--model` 会漂移到停服模型（2026-06-15 DailyPlan 中招）

- **现象**：06-13 DailyPlan exit 1，报 `There's an issue with the selected model (claude-fable-5). It may not exist or you may not have access to it.`
- **根因**：脚本 `claude -p` **没指定 `--model`**，吃到 CLI 默认 model。本机默认漂到 `claude-fable-5`（已停服，本账号无权限，`.claude.json` 里残留 `claude-fable-5[1m]` 状态）→ 直接挂。注：settings.json 里 model 虽是 `opus[1m]`，但 `-p` 默认仍可能漂。
- **修法（已落地，可复用到任何 claude -p 调度脚本）**：命令行**显式写死 `--model sonnet5`**（日报/巡检这类轻结构化任务 sonnet5 够用、肯定有权限、还省钱），别依赖默认 model。
- 同次把 DailyPlan 预算 `--max-budget-usd 5` → `8`（与 DailyReport 对齐），解决并存的「exit 0 但未刷新(预算耗尽没写盘)」。备份 `daily_plan_scan.ps1.bak.20260615`。
- 🚫 **这些调度脚本绝不能加 `-NoProfile`**：脚本里的 `claude`/`ccr` 命令是 `C:\Users\linkang\Documents\WindowsPowerShell\profile.ps1` 里定义的函数（`function claude { & "...\claude.cmd" @args }`），加 `-NoProfile` 会让 `& claude` 直接找不到命令。任务 Action 当前是 `powershell.exe -ExecutionPolicy Bypass -WindowStyle Hidden -File ...`，保持不动。
- ❓ **未解**：2026-06-15 手动 `Start-ScheduledTask` 触发时，powershell 进程卡在脚本启动阶段(连第8行"开始生成"日志都没写、无 claude 子进程)，挂 11 分钟后被手杀。profile 已排除(仅两行函数、不联网)，根因未定。可能是手动触发的偶发态。验证修复优先让次日 10:00 自动任务跑，别反复手动触发硬怼。

## 🆕 一次性任务 `ClaudeX3Nile2750Reissue`（2026-09-15 建，跑完请手动删）

| 任务名 | 触发 | 干啥 | 脚本/prompt |
|---|---|---|---|
| **ClaudeX3Nile2750Reissue** | **一次性 2026-09-16 09:47** | X3 **2750 服**尼罗转盘**榜169 结算漏发** → ①先验 2750 到底有没有结算成功（正常服结算日有 70-85 人 `Item_11014` 尖峰 + 3 人皮肤；没有=失败）②失败才生成补发名单（口径=消耗 `Item_1128` 张数，边界同分全收）③撞车检查 ④生成 GBK 的 X3 格式奖励 CSV 并归档 ⑤**只 dry-run，⛔禁 `--send`** ⑥报告写 `KB\_自动流水\X3尼罗榜补发\2750_补发准备_20260916.md` | `.claude\scripts\x3_2750_reissue.ps1`(BOM) + `x3_2750_reissue_prompt.txt`；**唯一权威指令＝runbook** `KB\产出-补发邮件\X3\2026-09-16_2750榜169补发_RUNBOOK.md` |

- **为什么只针对 2750**：根因＝gdconfig `48c307d8`(2026-09-02) 清空 `ActvLuckyWheel[1023].ServerRank`，
  按**活动实例创建时刻**逐服滚动生效。2740(09-04 建) 已失败、**2750(09-06 建) 09-16 07:59:59 北京结算必失败**；
  修复计划＝周三(09-16)改 · 周四(09-17)部署 ⇒ 2760(09-18)/2770(09-20)/2780(09-23) 应能自救，**到日子要复核**。
- **09:47 这个点**：2750 结算后 ~1.75h，留数仓 ETL 延迟（约 1h）；避开 :00/:30。
- ⚠️ **runbook §七 文案还空着**——没文案时任务只出 CSV 就停，报告会注明。补上文案后才谈真发。
- 详见 [[reference_x3_luckywheel_complaint_check]] 案例6、[[reference_x3_igame_mail_import]]。
| **X3CommitReview** | 每周二 20:00 / 周四 09:30 | 用户 10-22 要求「每周二晚、周四早扫本周提交，我有时忘了扫」。`x3_commit_review_scan.py` 起无头 claude 只读审查上次扫描以来 linkang 在 df/dev/qa/master 的提交（模块分路+`x3_week_rows_crossbranch.py` 跨分支），报告 `KB\_自动流水\周提交审查\` + 钉钉私聊；状态 `~/.x3-commit-review.json`(last) | 2026-10-22 建 |

> 🆕 **2026-10-26**：`ClaudeX3MedalDebtLoop`（每 3h，17:45 起）＝万圣勋章回收多补扣回复查，纯 python 直调 `KB\产出-数据分析\X3_万圣_勋章回收多发_20261026\debt_loop.py`；会自动 push 分支 + 开 MR（四分支）+ 弹气泡；11-26 08:00 后自动禁用。

## ⚠️ DailyReport「周额度用完」失败 = 只能手动补（2026-10-29）
- 现象：日志 3 次都是 exit 1、约 8s 秒退，末行 `You've hit your weekly limit · resets ...`；重试退避没用。
- 补法：在交互会话里 `python ~\.claude\scripts\extract_today_sessions.py <YYYY-MM-DD>` 生成指定日期的提问 → 按 prompt 格式手写 `每日日报\{date}.txt` → 复制成 `_latest.txt` → `render_report_html.py` 出 html 并打开。工作line 回写那一步同样漏了，需要另外补。
- 额度重置前，DailyPlan / DailyReport 等 `claude -p` 任务都会失败。

## 主机异常进程自动清理（2026-11-06 用户授权启用）
- `HostRunawayProcessGuard`：登录及每5分钟执行`C:/Python314/pythonw.exe -X utf8 C:/ADHD_agent/KB/方法论/tools/host_process_guard.py --apply`，当前用户普通权限、无弹窗、无模型/token，90秒上限，不重入。
- 仅处理三类已验明签名：孤立全盘find找call_grfal.py且10万+句柄/IO停滞；stdin Python的_pyrepl报错刷屏；有原始启动源码证明的孤立逐key重载整张Text表审查。连续2/3轮命中，结束前重核身份；高CPU/长运行/孤立本身均不构成清理依据。
- 日志`C:/ADHD_agent/HostProcessGuard/latest.json`；历史events_YYYYMM.jsonl；可用`Disable-ScheduledTask -TaskName HostRunawayProcessGuard`停用。11项回归通过；首轮计划任务真实结果0、apply=true、无错误、无命中。
- 唯一入口：`C:/ADHD_agent/KB/方法论/主机异常进程自动清理.md`；规则/源码/安装/验证/停用均从这里接手。不要扩成杀全部Python/所有孤儿/所有高CPU进程。

- GamelabNight-HourlyReport-01a1e464（11-16 夜班 Codex 自建）：21:00~09:30 每整点跑 `KB\竞品节日限定知识库\scripts\hourly_report.py`，读 hourly_state.json 写夜班回报行；state >65min 未更新自动写「卡住」（不冒充进度）。夜班结束可停用。

**☠OpenClaw「国际机票推送」（11-19 查）**：OpenClaw gateway（开机自启 `Startup\openclaw-watchdog.vbs` → `C:\ADHD_agent\openclaw\watchdog.ps1`）的 cron `~/.openclaw/cron/jobs.json` 里，id ed08c32f「国际机票推送」每天 11:00（Asia/Shanghai）跑 `C:\ADHD_agent\openclaw\workspace\ctrip_tracker.py --direct`。11-19 无界面浏览器被携程反爬（whaleguard）拦了，OpenClaw 代理就自己用**可见 Chrome 反复开携程调试，还杀了全部 chrome 进程**（把用户浏览器也关了）。用户问「携程网页一直自动打开」= 先查这里。会话日志在 `~/.openclaw/agents/main/sessions/`。🔒11-19 用户令停：`openclaw cron disable` 网关不响应，已直接改 jobs.json enabled=false（备份 jobs.json.bak_before_disable_ctrip_20261119）；⚠️网关内存态可能回写覆盖，次日 11:00 复核，必要时重启 OpenClaw。

## ⚠️ DailyReport 撞额度：11-30 没出日报（2026-12-01 修）

- **现象**：11-30 当晚 `每日日报\2026-11-30.txt` 没生成，`_latest.*` 停在 11-29；任务 LastTaskResult 仍是 0（脚本自己吞掉失败）。
- **根因**：21:00 三次 `claude -p` 都在约 10 秒内 exit 1，报 `You've hit your org's monthly spend limit … your 5-hour limit resets 10pm (Asia/Shanghai)`。退避只有 120s/240s，三次都落在限额里。
- **修法**：`daily_report_scan.ps1`（备份 `.bak.20261201`）识别 `spend limit|usage limit|rate limit|limit resets|hit your` → 解析 `resets 10pm` → 等到重置后 +3 分钟再跑一次。只等一次；最长 180 分钟；解析不出就等 60 分钟；这次不算进重试次数。任务 ExecutionTimeLimit 从 PT2H 改成 **PT4H**，盖住等待加运行时间。
- **补跑某天**：先 `python extract_today_sessions.py YYYY-MM-DD`，再在 prompt 前面加「补跑说明：今天=那天、不要重跑提取脚本」，在 cwd=`C:\Users\linkang` 下 `claude -p`。12-01 已用这个办法补了 11-30，补跑前备份了 `工作line_2026-12-01_补跑1130前.md`。
- **排查口诀加一条**：日报没出先 `tail ~/_daily_report_attempts.txt`。看到 limit 字样就是额度问题，不是闸门或路径问题。
- **ClaudeDiskWatchSonnet**（12-02 建）：每 2h 用 Sonnet 无头跑 `KB\方法论\tools\disk_watch_sonnet.ps1`（prompt=`disk_watch_sonnet_prompt.md`，闸门=`disk_watch_helper.py`）——三盘 <15G 黄/<5G 红；D/E:\X3Worktrees 五条件全满足才 worktree remove；有未提交+MR已合只备份到 E:\wt_backup_<日期> 不删；过程稿 >3 天搬 E 留链接（E 搬完须 ≥15G）；有黄红灯/待确认才发钉钉，日志 `KB\_自动流水\磁盘清理\disk_watch_sonnet_<日期>.md`；建 WT 前门槛 `wt_space_gate.py`；说明见 `三盘空间自动清理.md` 末节
- **X3_Checkin10_Codex**（12-10 建，一次性 2026-12-11 02:00）：跑 checkin10_overnight.py：Codex 开发↔无头 Claude 验收循环到 08:40（不开 Unity，后台录屏），每轮钉钉，任务书/日志/报告在 KB\产出-数据分析\X3_节日持续付费含金量_r5a_三节对比_20261210\codex*；跑完可删任务
