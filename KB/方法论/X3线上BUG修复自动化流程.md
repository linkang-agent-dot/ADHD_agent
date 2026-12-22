---
tags: [kind/方法论, proj/X3, domain/BUG修复]
status: v0.1（2026-10-20，按「合服后万圣之约出现两个」一案整理）
---

# X3 线上 BUG 修复自动化流程

> **执行载体 = 现有流水线 `KB/方法论/tools/x3_bug_dingtalk_loop.py`**（计划任务 `X3NewBugDingTalk` 工作日 9-21 点每 30 分钟；Jira 节日新单 → 无头 claude 排查 → 机器人私聊方案 → 用户在对话里定方式 → `--decide` → 无头修复 → 改 Jira；见 memory `workflow_x3_bug_dingtalk_loop`）。本文是它两段 prompt（排查 / 修复）该怎么做的展开说明。
> 范本案子：`KB/产出-验证报告/X3_合服双实例修复_20261020/`（报告 + 决策记录 + 截图）。
> **10-30 更新**：①监控范围除当前节日外，加了**公会远航赛**（`FESTIVALS` 里的「远航赛」项，`strong_only`，只认远航赛自己的专有词和 14 语种活动名，盯到 12-31）；②**Claude 没额度会自动换 Codex**：某个阶段没交出 REPORT/RESULT，且最终 result 是额度、限流或登录类报错，就用 `codex exec --json` 带同一份 prompt 重跑（日志里是「换 Codex 重跑」）。详见 memory `workflow_x3_bug_dingtalk_loop` 末节。
> 目标：用户只在 ⛔ 闸门处拍板，其余步骤 agent 自动跑完；每一步都留可复查的证据（日志行 / Mongo 文档 / 截图 / commit）。
> **10-20 已按本案补进流水线 prompt**：排查段放开 iGame 只读查询 + feval 取证、先对照已知根因库并跑同类扫描器、方案写副作用并优先代码热更；修复段加代码 MR（master + df、不自动合）、本地服复现验证与还原、五节报告存 KB 并用 `x3_dingtalk_report.py` 发。备份 = 会话 scratchpad `x3_bug_dingtalk_loop.py.bak_20261020`。

## 一张表看全流程

| # | 步骤 | 自动化程度 | 用什么 | 产出 / 判据 |
|---|---|---|---|---|
| 1 | 接报，定位到配置行 | 自动 | `git show origin/<b>:gdconfig/tsv/ActvOnline__ActvOnline.tsv` 按名字/ID 查；`x3-repo-config-query` | 活动号、类型、合服隔离等关键列 |
| 2 | 查线上部署 | 自动（只读） | iGame `/ark/activity/list`（`igame-x3-activity-deploy` 的 `query-activity.py <单号>`） | 单号、服列表、状态、逐服下发结果 |
| 3 | 现场取证 | 自动（需用户给设备 IP） | 设备 feval `IP:9999`（memory `reference_x3_feval_device_probe`）：`am.GetActivityIdsByCfgID(cfg).Count`、实例字段、玩家 basic | 实证数据（不是代码推断）。☠ feval 不支持三元 / 泛型构造，用 `var` + 枚举器逐个取 |
| 4 | 根因 | 半自动 | 读服务端代码 + 已知根因库（memory `reference_x3_server_activity_duplicate`、`reference_x3_server_merge_shield`） | 根因落到 `文件:行`，并说明为什么现有防线没拦住 |
| 5 | 影响面扫描 | 自动 | 同类模式全量扫（本案：`KB/方法论/tools/x3_merge_ticket_audit.py --since "<合服时刻>"`） | 受影响单 / 服 / 玩家清单 |
| 6 | 出方案 | 自动出草案 | 优先「代码修 + 热更」，运维手段（GM 删实例 / 撤单重提）只当兜底；先查副作用（本案：删实例会触发 `OnRemoveActivity` 清空邀请函） | 方案 + 被否决方案 + 副作用清单 |
| ⛔ | **用户拍板方案** | — | 钉钉机器人发方案（`x3_dingtalk_report.py`） | 用户回复 |
| 7 | 写补丁 | 自动 | 独立 worktree（☠ sparse 用 `git -C <wt> sparse-checkout`，别写进主仓共享配置；编服务端先按 `server/MakeLink.py` 建 8 个 junction，见 memory `workflow_x3_multiagent_worktree`）；只改热更层优先（主程序 `server/GameServer` 不可热更） | `dotnet build GameServer.Hotfix` 0 错误；客户端共享文件跑 `x3_offline_csc_check.py` 新增 0 |
| 8 | 提 MR | 自动 | master（线上热更）+ dev_festival 各一份，不同基线各自重做（非 cherry-pick）；`gitlab_mr.py create` 后回读 | MR 号、`can_be_merged`、diff 只含本次文件（跟 merge-base 比） |
| 9 | 本地服复现 + 验证 | 自动（需 3080 空闲） | `x3-local-server`（起停服）+ `x3_gm.py`（含 `--csid` 的 Center GM）+ `x3_local_mongo.py`（造数据）+ Unity 桥（客户端计数、截图） | 修复前 / 修复后对比表 + 日志行 + 截图。☠ 玩家约 5 分钟存一次盘、优雅停服不补存：造的数据先确认落库再停服 |
| 10 | 还原现场 | 自动 | 备份 → 逐字节还原（dll / 源码 / Mongo 文档 / 玩家字段 / 残留引用）→ 原版起服 | 主仓 `git status` 条数与开工前一致；GM 正常响应 |
| 11 | 报告 + 归档 | 自动 | 五节报告（问题 / 根因 / 修复 / 验证 / 新老兼容；**已自测的不写测试建议**）→ `x3_dingtalk_report.py` 发钉钉 → KB `产出-验证报告/<案子>/` 放报告、FINAL 截图、`_目录说明.md`（含决策记录） | 钉钉 success、KB 目录、memory 指针 |
| ⛔ | **合入 / 线上热更** | 人工 | Maintainer 合 MR、服务端同事发热更 | — |

## 闸门（只有这几处等人）
1. **方案拍板**：是否代码修、修在哪层、副作用怎么兜。
2. **共用环境**：本地服 3080 / 共享 Unity 有人在用时先问（判据：Unity `isPlaying` + 日志里不是自己的 `OnGmCmdReq` / `OnLoginReq`）；用户说「不用管」就直接做。
3. **线上动作**：合 MR、热更、iGame 撤单、正式服 GM，一律不自动。

## 还要补的自动化（按价值排）
- ✅10-21 已补**客服群来源**：钉钉群「X3-客服问题反馈专用」每轮增量读，节日反馈（客服机器人判非bug/转运营、客服人工贴的，这些不会建 X3NEW）以 `CS-月日时分` 入队，手动 `--add-cs "<消息时刻>"`。为什么：只扫 Jira 时万圣 8 条群反馈 0 识别。⏳日报 BUG 汇总页签（`_halloween_bug_digest.py`）仍只扫 Jira，未同步。
- **没有 Jira 单的口头报障入口**：流水线只认 X3NEW 单号（`--add X3NEW-xxxx`），本案是用户口头报 + 给设备 IP，得手工走。要加 `--add-text "<描述>" [--device <IP>]` 入队。
- **线上非节日 BUG**：流水线按用户 10-20 口径只筛节日单；要扩到全部线上 BUG 需用户放开口径。
- **步骤 3 设备取证脚本**：把 feval 的「按活动号数实例 + 打印关键字段 + 玩家合服信息」做成一条命令（这次手搓了 4 轮表达式）。
- **步骤 9 复现骨架**：把「部署 → 停服 → 造 Mongo 副本 → 改玩家字段 → 起服 → 计数 → 换 dll → 再计数 → 还原」串成一个带 `--restore` 的脚本，每步自动备份。本案的 6 步配方在 memory `reference_x3_server_merge_shield` 末节。
- **步骤 5 扫描**：每种根因配一个「同类模式扫描器」，以后接报先跑扫描器判是不是老问题复发。

## 本案的数字（给估时参考）
接报 → 根因确认约 1 小时（含设备取证）；补丁 + 两支 MR 约 40 分钟；本地复现验证约 40 分钟（含一次「道具没落库」误判）。

## 2026-10-23 来源与频率调整
- 计划任务 X3NewBugDingTalk 改为每天全天每 20 分钟。
- 主来源改为 AICS 直连（iGame `/ark/ticket/all/page`，挑 AI 标「AI交互/BUG」且 AI总结判为节日的）+ 舆情群「1090 新舆情」预警，两路都用 sonnet、只读问题加判断、不出方案；Jira X3NEW 仍用 opus 出方案；客服群只作复核、不入队。
- auto-L2 的 X3NEW 带「session <AICS 工单号前14位>」，AICS 已在查就跳过。细节见 memory workflow_x3_bug_dingtalk_loop 末节。

## 10-27 改「先报后查」
- 用户：「机器人那个太慢了，不用查具体BUG，先给我报有这个问题」。
- 认出节日问题即私聊报警（节日/命中活动/玩家·服·包版本/AI总结/工单链接）；AICS、舆情、客服群只报不查，要查在对话里说 → `x3_bug_dingtalk_loop.py --investigate <单号>`；X3NEW 仍自动出方案。
- 计划任务改为每 5 分钟一轮；节日模块名单每天自动从 master 配置重建（同活动组扩展 + 14 语种活动名），不再靠手补别名漏新活动（起因 AI-43538 猜酒杯漏判）。

## 补充：memory 并入（2026-12-01 清理）

> 以下原在 memory `workflow_x3_bug_dingtalk_loop.md`（上文多处「见 memory 末节」即指这些）。

- 现行口径（10-27 起）：计划任务 `X3NewBugDingTalk` **每 5 分钟、全天**；入队即私聊报警（节日/命中词/玩家·服·包版本/AI总结/工单链接）；AICS/客服群/舆情（`ALERT_ONLY_SRC`）只报不查，stage=`alerted`，要查跑 `--investigate <单号或前缀>`；X3NEW 仍自动出方案。处理方式在对话里定：跑 `python KB\方法论\tools\x3_bug_dingtalk_loop.py --decide X3NEW-XXXX "<原话>"`；钉钉群「BUG处理·Claude」已弃用。
- 状态/日志 `~/.x3-bug-loop/`（`--status` 看各单阶段，`--add X3NEW-xxxx` 手动入队，`--add-cs "<消息时刻>"` 手动入客服群单，`--dry` 空跑一轮）；报告归档 `KB\_自动流水\BUG排查\<单号>.md`。阶段 new→investigating→proposed→decided→fixing→done；同一时间每个槽只跑一个后台进程；排查超 45 分钟 / 修复超 120 分钟自动杀。
- 🔒只筛节日：`--add` 也做节日校验，非节日单拒绝入队。判定照搬节日日报 BUG 汇总（节日专有词=T1、节日模块名+别名=T2、撞常驻玩法名降掉、只靠英雄名不算、正文明说别的节日且没提当前节日→不算）；只扫 X3NEW 不扫 AI/CS 上游单。
- ☠`festival_text()`：描述含 `auto-L2` / `【排查结论】` / `【数据层】` 的单只看**标题 + 【玩家原话】**（建单机器人顺手查的结论会提节日道具导致误判 T2，10-21 3864/3865 误推），QA 手工单照旧全文；同口径同步在 `skills/x3-festival-monitor/_halloween_bug_digest.py`。
- ☠**换节日必在脚本 `FESTIVALS` 加条目**（since=D0-3 / until / cfg_kw / strong / heroes）。远航赛作为伪节日项（cfg_kw=`公会远航赛`，到 12-31）必须带 `strong_only=True`，否则共用的 MODULE_ALIAS 会把大富翁/猜酒杯误判成远航赛。
- 节日模块表每天自动重建：首轮 `git fetch origin master`，按「行名含 cfg_kw 的行 + 同 GroupId 的行」圈活动，名字取中文 r[2] + ActvGroup 入口名 + i18n 14 语种 `TXT_ActvOnline_ActvName_<id>`，与非节日行任一语种撞名的丢掉；缓存 `~/.x3-bug-loop/festival_modules.json`。☠道具名（如放大镜/лупы）仍要手补 MODULE_ALIAS；漏判单重排＝从 state.json `aics_seen` 删工单号。
- AICS 直连：`POST https://webgw-cn.tap4fun.com/ark/ticket/all/page` body `{"pageIndex":1,"pageSize":100,"waitTimeAsc":false}`（waitTimeAsc 必填）；消息 `GET /ark/ticket-chat/ticket-message-all?ticketId=`；headers 同 iGame（`~/.igame-auth.json` 的 token/clientId/gameId/regionId + origin/referer igame.tap4fun.com）。`deviceInfo` 有 userId/serverId/storeVersion（末段=DLC 号）/rlevel/gameLang。
- ☠AICS 筛选标签别写死：11-24 漏报双倍券（AI-45360）因只认 `AI交互/BUG`，现已放开一级标签「疑似BUG」。再漏报先回放 `aics_bugs` 的标签和总结看卡在哪关。
- ☠AICS 列表不按创建时间排，按时间窗筛用 `updatedAt` 一直翻页到整页都早于起点才停；玩家消息取「非 SYSTEM/CUSTOMER/AI 的 CHAT_MESSAGE」。
- AICS 回复玩家：`POST /ark/ticket-chat/reply/player` body `{messageType:"CHAT_MESSAGE", id:uuid4().hex, content:"<p>…</p>", resolved:false, ticketId}`。☠玩家不回话约 20 分钟聊天自动结束，之后回复返 500 `ark_chat_error_10002`；已结单（SOLVED/COMPLETED/CLOSED）也返 500；`/initiative-ticket/batchCreate` 林康账号无权限。批量找反馈+回复现成工具＝万圣勋章案 `aics_scan.py` + `aics_reply.py`。
- 舆情群 `cidCHXNyAzmv1My7yOEXZAKaw==`「1090 新舆情」预警：☠cursor 必须每轮落盘（没新消息也记 since），否则漏预警。客服群「X3-客服问题反馈专用」`cidTFAF1g46ePAC830nNHb/Vw==` 只作复核；读群时 cursor 只推到 now-20min 等客服机器人摘要到齐（玩家ID/服号只在摘要里）；☠dws `--max-items 500` 回测跨多天会截断，按 2-3 天分段。
- ☠无头调 claude 必须直接调 `%APPDATA%\npm\node_modules\@anthropic-ai\claude-code\bin\claude.exe`（经 claude.cmd 多行 prompt 在首个换行截断），带 `--permission-mode bypassPermissions`；☠`--settings {"hooks":{"Stop":[]}}` **盖不掉用户级 Stop hook** ⇒ 输出改 `stream-json --verbose` 落盘、`out_text()` 拼全部 assistant 文本，spawn 带 env `X3_HEADLESS_LOOP=1` 让闸门脚本放行。丢失报告可从 `~/.claude/projects/C--x3-project/<session>.jsonl` 用 `out_text()` 找回。
- Codex 兜底（10-30）：某阶段没交 REPORT/RESULT 且最终 result 是额度/限流/登录类报错（或零输出）→ `codex exec --json` 带同一 prompt（前加 `CODEX_PREFIX`）重跑，输出 `<单号>.<阶段>.codex.out.txt`；超时被杀不换引擎。直接调 `node %APPDATA%\npm\node_modules\@openai\codex\bin\codex.js`，不经 codex.cmd。
- ☠机器人 `dingjmwomovvvles2xfc` 加不进群（`not app creator`），用户发给机器人私聊的回复读不到（只推机器人回调）；用户与自己的单聊 `dws chat message list --user 6469094858846336` 可读。
- ☠判活：`loop.log` 只记事件，无新单时一行不写 ⇒ 日志空白≠任务停了；看 `Get-ScheduledTaskInfo X3NewBugDingTalk` 的 LastRunTime/LastTaskResult=0，再 `--dry` 空跑。
- ☠11-02 C 盘写满把 state.json 截成 0 字节（之后每轮 JSONDecodeError，整天无报警）⇒ `save()` 已改写 `.json.tmp` 再 `os.replace`。看到「运行失败: JSONDecodeError」先 `ls -la state.json` + `df -h /c`；恢复＝取最近 `state.json.bak_*`，从 loop.log 备份日之后的「已报/跳过」行补回 `aics_seen`（24 位 hex）和 `seen`（X3NEW-n），坏文件留 `state.json.broken_<日期>`。
- ☠改这个脚本用 Edit 工具，别用 bash heredoc 里的 python 字符串替换（`\n`、行尾 `\` 会变真换行；Windows `open(p,"w")` 会把 LF 改 CRLF）。
- 已知覆盖盲区：同事钉钉私下转给用户的报障（无 AICS 工单、不在客服群）监控覆盖不到（11-24 大富翁礼包买不了）。
- 成本：按单计费（每张新单一次排查 + 回复后一次修复），不按轮询计费。
