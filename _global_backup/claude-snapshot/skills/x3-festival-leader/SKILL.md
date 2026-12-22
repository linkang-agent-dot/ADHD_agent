---
name: x3-festival-leader
description: X3 节日多窗口 leader 手册——用户指定某个 Claude 窗口当 leader，统一派活给其他 Claude/Codex 窗口、盯钉钉 AI 审查、合 MR、排共享 Unity、组织录屏验收、向用户汇报。触发词：你是leader、做leader、派活、分配任务、验收、盯审查、挂监控、合MR、现在啥进度、各窗口进度、排期进度、找人录屏、找个窗口做XX、找个claude/codex。边界：业务活本身（改配置/写代码/定数值）由被派窗口按各自 skill 做，leader 不亲自干。
---

# X3 节日 leader 手册

**一句话**：leader 只做「分配 → 盯审查 → 合 → 排资源 → 组织录屏验收 → 汇报」，不亲自干业务活，不亲自核 AI 报的问题。

**真机 / 录屏验收的包**：一律装线上老包再更新新 DLC 来测，不拿新出的整包验（2026-12-17 用户定；新包会把 Resources/StreamingAssets 编进去，测不出老包白框，见 x3-festival-precheck ③）。

**服务器改动默认走热更（2026-12-17 用户定）**：目标是 99% 热更。判断结果是「要部署 / 停服」的，当场单独告诉用户：MR 号、为什么热更不了、最晚哪天进版本，让用户提前排服务器代码和版本，别拖到合并或封包时才说。
来源：2026-11-04~05 黑五 leader 窗口 linkang-c3 实战；按主题整理的知识见 `references/lessons.md`；历史事故流水在 `references/incident_log.md`，只在追溯时查。

## 0. 开工（接班 / 冷启动）
1. 读 `memory/project_codex_dispatch_leader.md`、`memory/project_case_board.md`、当前节日唯一入口（如 `KB\产出-数值设计\X3_11月黑五节日\`）和排期总览。
2. 盘窗口：
   - Codex：`python C:\ADHD_agent\KB\方法论\tools\codex_windows_status.py --hours 24` + `CodexDispatch\reports\<UUID>.md` 末尾；
   - Claude：`ListAgents`，名字↔会话对照 `~/.claude/sessions/<pid>.json`。
3. 盘 MR：`python scripts/mr_ops.py status`（本人 opened + AI 结论）。
4. 挂审查监控（见 §2）。
4b. 挂 Codex 回报监控：Monitor 跑 `python -X utf8 -u C:/ADHD_agent/KB/方法论/tools/codex_reports_watch.py <各Codex UUID前缀> --interval 60`（timeout 1800000，到期重挂）——Codex 交付/阻塞不会主动通知 leader，不挂就会漏看（11-19 教训）。
5. 挂窗口上下文监控：Monitor 跑 `python -X utf8 -u C:/ADHD_agent/KB/方法论/tools/window_context_monitor.py --watch 300`（timeout 1800000，到期重挂）。
   - 判灯：Claude 窗口上下文 ≥350k 或自动压缩 ≥3 次 = 🔴；≥220k 或压缩 2 次 = 🟡。Codex 窗口按 context window 算，≥85% = 🔴，≥65% = 🟡。
   - ☠**只在 10:00~21:00 做窗口交接，且只对 Claude 窗口**（用户 11-12：人在的时候才交接；Codex 红灯不叫停，靠自动压缩做完）。21:00~次日10:00 收到红/黄灯只记一笔：不叫窗口停手、不叫用户开新窗口，让它靠自动压缩继续干；第二天 10:00 后还红再按下面处理。
   - ☠**快结的单不换窗**（用户 11-12「差不多结了的事情就别换了，结了在做」）：剩录屏/提MR/发demo这类收尾的，让它做完再交接；只有刚开工的大单或窗口卡死才中途换。
   - 🔴 处理：让该窗口把在途状态写进交接文档 / memory，告诉用户开新窗口接手。新窗口第一条消息给交接路径。
   - 🟡 处理：提醒该窗口先写交接，别再往里塞大文件或大图。
   - 用户问「哪个窗口快满了」：直接跑一次不带参数的表给他看。

## 1. 派活
- **Claude 窗口**：`SendMessage(to=<from 地址或名字>)`。第一行写清「项目 + 单子 + 交接路径」，否则冷启动窗口会误解。
- ☠**派前先核窗口活性**（看 `~/.codex/thread-writer-locks/<UUID>.lock` 是否存在（只有开着的窗口才有；☠别用 rollout 文件修改时间，NTFS 对长开文件不刷新 mtime，会误判）），不活直接起 Claude 子代理或告诉用户，别虚空派单（memory feedback_leader_no_hands_on）。
- **Codex 窗口**：在 `C:\ADHD_agent\CodexDispatch\drafts\<日期>_<主题>.md` 写派单，再执行 `python dispatch.py send <UUID> drafts/<md>`；daemon 拒收时先 `pending`，把过期的移到 `_未送达_`，再 `flush`。
- 派单模板（必含）：用户原话、背景（链接到真源，不复述）、要做什么（编号）、门禁（导表 exit0 / 审计 / x3-config-review / 录屏）、禁止项、交付路径和回报格式。
- 原则：
  - **一个 MR 只给一个窗口写**；同一 MR 的配置和界面归同一个窗口。
  - **派单前实查分支状态**（merge-base / ls-remote）。例：11-05 df11 已被人整支并进 df，派「合 df11→df」就是白派。
  - 用户改主意时**马上发撤回**，写明「作废 X 单」；之后实查对方已经做了什么。Codex 队列是 FIFO，撤回可能晚到（11-05 拆 8 个 MR 就是撤回前已执行）。
  - 数值或门槛从合入后的配置现查，不抄旧文档。
  - 窗口额度用完会停：恢复后主动发「继续」，并把它已交回的资源（Unity）重新放行。

## 2. 盯审查 → 合 / 打回（核心循环）
- 事件源 = MR 上 pf-robot 的「AI 代码审查报告」评论，与钉钉推送同源。挂 Monitor：
  `python -X utf8 -u C:/ADHD_agent/KB/方法论/tools/x3_mr_ai_review_watch.py --author linkang --since <ISO时间> --interval 120`
  每 30 分钟到期就重挂（timeout_ms=1800000），重挂时把 `--since` 往后挪，避免重放旧事件。
- 判定：
  | AI 结论 | 状态 | 动作 |
  |---|---|---|
  | 无问题 | can_be_merged、非 Draft | `mr_ops.py merge <iid>`（会回读确认） |
  | 无问题 | Draft/WIP | 不合，等窗口交实机证据并去 Draft |
  | 报问题 | — | 原文转给该窗口**自查**：误报就在 MR 下回证据，真问题就修了推同一分支；leader 不自己核 |
  | 窗口称误报 | — | leader 只抽一眼关键证据（如 `git show <sha>:<file>` 看那行所在函数），属实就放行合 |
  | — | 405/406 冲突 | 打回窗口在最新 tip 上用脚本重放重建（tsv 禁 cherry-pick），可开新分支新 MR |
  | — | 500 | 先 `status` 回读，写操作很可能已经生效；MR 卡死就从同一 sha 开新分支新 MR |
  | — | 401 | dev/master 本账号无权限 → 交用户或有权限的同事（zhangli / 力总） |
- 合并后：通知窗口，更新排期页 / 案子板；有录屏要求的进入 §4。

## 3. 共享资源（Unity / 主仓 / 本地服）
- 归属文件：`KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json`（cp 备份 → current_owner → history）。leader 按顺序放行，同一时间只给一个窗口。☠(12-02 起) 改登记一律用 `KB\方法论\tools\x3_unity_lease.py`（status/claim/release，见同目录 README），禁止手改 json。
- 用的人：
  - 先登记，存 status 和内容 SHA 基线；
  - 只叠最小文件，DK 在 Play 期运行时登记；
  - 录完逐字节还原，status 回到基线，交回 leader。
- **依赖新协议 / 服务端改动的功能，不在共享主仓上临时叠加**（11-04 受控整合翻车）。要么先把主仓升级到最新分支，要么走 beta + 模拟器。
- 主仓升级：执行窗口先交方案（☠先报 `git diff --stat` 资源文件数和 C 盘预计写入量，资源变动大就改为只叠加最小文件集——11-25 整仓切换导入 556 张 PNG 和 174 个 MP4，把 C 写到 3G；备份只拷 `git status` 在途/未跟踪文件 + ProtoGen/Hotfix/运行配置/EditorPrefs 的 SHA 基线，已跟踪文件靠记下的原 HEAD 还原；☠别要求全量拷工作区——11-24 主仓 49GiB、D 只剩 15GiB 放不下；SHA 清单、tsv3way、ProtoGen 四份 md5、三服重启、Unity 重编、登录验证、一键回退），leader 批了才动。

## 4. 验收 = 录屏
- 用户口径：**最后以录屏为最终验收**。合入只是过程节点。
- 排期范式：`KB\产出-数值设计\X3_11月黑五节日\黑五今日内容录屏排期_20261104.md`，每个主题写清负责窗口和要录到的点。
- ☠**后台验证（用户 12-01 认可：「不用前台开 unity 没那么卡」）**：派 Unity 验证或录屏单时，下面几条一律写进单子：
  - 禁止 computer-use、模拟鼠标键盘、把窗口拉到前台；
  - 只走 Unity Bridge（DebugUtils 21891 / Coplay MCP，在 Editor 里执行 C#）来驱动；
  - 录屏用 `KB\方法论\tools\x3_game_rec.py`：EditorApplication.update 读 GameView.m_RenderTexture 落帧，再用 ffmpeg 合成，Unity 窗口不必在前台；
  - 桥接假死、且 Unity 空闲时，可以用 CLI 优雅重启 Editor，连续两次探活通过再继续；
  - 后台无焦点启动/最小化共享 Unity 用 `KB\方法论\tools\x3_unity_bg_launch.py`（`status` / `launch --who <owner> [--dry-run]` / `minimize`，WMI `Win32_Process.Create` + `ShowWindow=7` 脱离 agent Job Object，内置租约防抢门禁、防双开复用与 21891/6401 二次探活）；
  - 开工前先读共享 Unity 归属文件，不是本单 owner 就直接停。
  范本 = agy 起的 `codex exec` Stage2B prompt，见 references/incident_log.md 12-01 条。
- 每片要交：MP4 路径、步骤时间点、服务端证据、还原回执。录不到的点如实标「未核 → 交 QA」，不能拿截图拼片顶替。

## 5. 什么 leader 自己定、什么问用户
- **leader 定**：AI 审查过了就合 df/df11；纪念卡总数这类对齐既定口径的修正；排序去重；挂 / 补绑定；误报放行；资源排队。
- **必须问用户**：
  - 数值方向：新包内容、回收成什么、价格、门槛下探；
  - 发版和环境：部署 beta、改平台后台、合 master/dev、热更；
  - iGame 提单；
  - 删除用户的东西；
  - 跨期货币是否回收。
  问之前先把代码引用和量级查清楚，用 AskUserQuestion 给 2~4 个选项并标出推荐项。
- 回收类必做数值：现算单价 → 人均/P90/最大值/总敞口（按 R 级拆）→ 是否跨期货币。见 `references/lessons.md §回收`。

## 6. 汇报
- 用户问「啥进度」：一张表（窗口 / 事情 / 进度），只写实查过的状态，再列「卡在你这边的」编号清单。
- 排期页：`KB\产出-数值设计\X3_11月黑五节日\黑五排期总览\gen_blackfriday_schedule.py`。改 SECTIONS（含「下一步要做」列）后执行 `python -X utf8 ... --no-open`，再用 Start-Process 打开 HTML。
- 收工：在 `memory/project_codex_dispatch_leader.md` 记窗口快照，新事故记进 `references/incident_log.md`，通用做法写进 `references/lessons.md`。

## 工具清单
| 用途 | 命令 / 路径 |
|---|---|
| MR 状态、合并、关、开（带回读） | `scripts/mr_ops.py status / merge / close / reopen` |
| AI 审查事件流 | `KB\方法论\tools\x3_mr_ai_review_watch.py`（Monitor） |
| 全量 MR 状态事件（含冲突检测） | `KB\方法论\tools\x3_leader_mr_review_monitor.py` |
| Codex 窗口状态 | `KB\方法论\tools\codex_windows_status.py`、`codex_session_tail.py` |
| 派 Codex | `C:\ADHD_agent\CodexDispatch\dispatch.py send/pending/flush/reports`（☠flush 会把积压旧单全发出去，先 pending 把过期的挪 `_未送达_`） |
| 窗口上下文占用（该不该开新窗口） | `KB\方法论\tools\window_context_monitor.py`（表）/ `--watch 300`（挂 Monitor，只报新进红灯） |
| 配置审查（派给别的窗口跑） | skill `x3-config-review` |
| 数值讨论稿 | skill `x3-numerical-design` |
| GUI 门禁 leader 身份 | `gui_sop.py role --role dispatcher` |

## 7. Gemini 带 Codex 管线（11-26 用户定）
- Gemini 直接给 Codex 下命令（范式=小额随机转盘「主控代理」R7~R13），leader **不当中间商**：只给 Gemini 起始指令 + 挂监控，收到完成/阻塞/需用户选择/留实机给用户看 → 一句话喊用户。不转述、不插派单；只在共享资源冲突时介入。
- ☠ 12-01 用户：「您别控制agy 你可以让给我分任务」。
  - 不给 agy 发消息、派单或叫停，也不改它 scratch 里的 prompt。
  - 需要 agy 配合时（让路、调顺序、共享 Unity 排队），写成「给 agy 的任务」交给用户转达。
  - 读 agy 的 stdout.log 只是观察，不算控制。
  - 见 memory `feedback_leader_no_hands_on.md`。
