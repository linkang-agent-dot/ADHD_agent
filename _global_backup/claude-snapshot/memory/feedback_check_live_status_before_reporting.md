---
name: feedback_check_live_status_before_reporting
description: 报任何「现状」前先实查（12-01 合并）：审批/单子/分支/Jira 外部状态要现查；X3 配置诊断前重 fetch 读对的分支并写 commit 号；接手在途案子先查分支历史+远端重复 MR+现行口径；答案子现状先读入口文档顶部🔒条再看案子板
metadata:
  node_type: memory
  type: feedback
  originSessionId: b8df6227-2ee2-4300-8ab7-b1e6c16aca7e
  modified: 2026-12-01T09:49:38.047Z
---

总原则：回复里每个状态判断，要么带刚实查的证据（分支@commit、单号 status、文件时间），要么明确标「记录如此、未实查」。旧记录、旧快照、旧交接、看板都会静默过期，读旧值不报错只给错结论。

## 1. 外部状态（审批 / 单子 / 分支 / 权限 / Jira）
- 报「审批没催 / 单没过 / 分支没推 / 权限没有」前先用工具实查：iGame 用 `KB\方法论\tools\igame_activity_list.py`，git 先 fetch 再比 origin。Why：10-08 照假期前安排说「W3 审批还没催」，实际 15051~15070 全是 status=4；同日照旧 memory 说福箱分支「未 push」，实际已推。(原 check_live_status_before_reporting)
- Jira 状态会滞后：判「功能有没有」先查代码/配置里有无现成系统或直接问用户。Why：11-03 按 Jira 把主城特效（X3NEW-3751「开发中」）、船只套装、主城皮肤套装报成待开发，三个都已做完。(原 check_live_status_before_reporting)
- 相关 [[feedback_report_real_state_not_almost_done]]。

## 2. X3 配置现状诊断：读对分支、读最新 tip、结论带 commit
- 禁止直接读主仓工作区当权威（它是「某个会话此刻 checkout 的东西」）。用 `git show origin/<分支>:tsv/X.tsv` 定向读，或 `git worktree add` 再读；工具用 `--branch origin/dev_festival`（如 `x3_pack_rate_compare.py`）。注：当年事故的老仓 `C:\x3\gdconfig` 已禁用，现真源是 `C:\x3-project\gdconfig\tsv\`，同一规则适用。Why：09-08 周年集市返场皮，主仓停在别人的 `codex/x3-supreme-preview-rank-i18n-20260903` 分支，整场分析三处与 df 不符（W1 组1348「134800 主城皮 50,000 券」根本不存在、纪念卡 limit 19 实为 20、硬木板 x1 实为 x1000），且用假前提论证「W2-W4 加 30,000 更轻」，整段论证链作废。(原 x3_reread_tip_before_diagnosing)
- 节日期 df 一天推三四次：每次「下结论 / 报阻塞」前重 fetch（不是开工 fetch 一次就够），分析跨度超半小时下结论前再 fetch 并 diff 关心的表；结论和产物页脚写「数据源 `origin/dev_festival @ <commit>`」。Why：09-01 弹珠案在 `82732c4c` 读到高级店 6 档 6,000 券，连出两轮「$643 买穿、要加 4,400 券货架」，tip 已到 `bd161707` 是 8 档 16,000 券、7 天最多产 14,232 券根本买不满，两轮结论作废（81157 撤店、集市主城皮删、纪念卡改价也没看见）；09-08 fetch 一次用两小时，df 合入弹弹乐光效、qa 前进 10 提交（`0eec5b2e` 修掉「qa 导表死、Reward 断号」），三个结论被推翻。(原 x3_reread_tip_before_diagnosing)
- 解到 scratchpad 的 tsv 树是冻结快照，重跑分析前重新 `git archive`。报数给「判据+怎么复算」，tip 变了别人能自己重算。(原 x3_reread_tip_before_diagnosing)
- 判「我改了什么」永远用三点 diff `origin/<目标>...HEAD`，两点 diff 会把对侧前进算进来（09-08 冒出 23 个文件误以为改坏）。(原 x3_reread_tip_before_diagnosing)
- ☠建 worktree 前先 `git log -1 --format=%ci origin/<b>` 看 tip 日期是不是今天：10-10 主仓 `git fetch -q` 被 SSH 警告淹掉静默失败，WT 建在 09-23 旧 tip 上，撞号工具才露馅。重做＝备份旧提交→reset 到新 tip→重放同一批 clonerow→比对新旧行逐字一致。`x3_new_id_collision_check.py` 在 worktree 里跑 HEAD 时取的是主仓 HEAD，不可信，以 `git diff --stat origin/<b> HEAD` 为准。(原 x3_reread_tip_before_diagnosing)
- 一旦发现读错分支，已给出的每个数字都在正确分支重跑再交付，不只改被发现那一处。(原 x3_reread_tip_before_diagnosing)
- 相关 [[feedback_x3_branch_strategy]]（qa 落后一整轮）、[[reference_x3_marble_gacha]]。

## 3. 接手在途案子：先查分支历史、重复 MR、现行口径
- 开工前 `git log --since=<交接日期> -- <功能目录>` + 找该案子最新「验收交接」，确认要做的事没被别的窗口做掉，再报工作量。Why：11-09 星璃老虎机按 11-04/05 交接准备做 v5 主界面（排 2~3 天），建 WT 才发现 Codex 11-06 已提交 v5 代码+DK、11-09 已实机录屏，全在 !5230 基座里。(原 check_branch_history_before_taking_over)
- ☠防重复实现：开工时和提 MR 前都查——`git fetch` 后 `git log --remotes --since=<当天> -S<新AO号>` + `git ls-remote origin 'refs/heads/*<功能关键词>*'` + GitLab project 2859 `merge_requests?search=<关键词>`；号段查重只查表行不够。有命中先问 leader 是否重复派单；重复以先开的 MR 为主，后来者只补差异行、不动对方分支。Why：11-30 钓鱼前期版两窗口并行，对方 12:25 先开 !6406~6408，测完才发现。(原 check_branch_history_before_taking_over，两条同事件已去重)
- 引用任何数值前先查该案现行口径文件（钓鱼＝`收口_20261109/ACTIVE_NUMERIC_POLICY.json`），交接包「用户确认表」可能已被同文件顶部后续覆盖说明作废（11-10 纪念卡 320/800→150/300 误用半天）。(原 check_branch_history_before_taking_over)
- 交接/提案写「已定」的投放不代表已配进配置：逐条去 Reward 表核（11-10 钓鱼「总榜前20发赤鲸15174、前50发底效」奖励组里根本没有）。反向也会漏：定稿设计稿→配置（落没落）、配置→设计稿（是不是旧稿）两头对；找定稿搜案子目录 `FINAL_*` 和各子目录 `_目录说明.md`（11-10 钓鱼图鉴 FINAL 10 档 6 卡从没落配置，我只读配置错写成「卡从没设计过」）。(原 check_branch_history_before_taking_over)
- 用户/leader 点头的定稿当场 copy 进 KB `_FINAL_可落库\`；`D:\KB_录屏过程稿` 只当可丢过程稿（3 天内会被 ClaudeDiskAutoPurge 清，11-09 老虎机图标/转轮图成品被清）；对比页 HTML 内嵌 base64 是无损 PNG，可作应急恢复源。(原 check_branch_history_before_taking_over，见 [[feedback_recording_drafts_on_d]])
- 派单前提同样会过期，接派单先核 MR 实时状态与已有验收目录，见 [[feedback_leader_no_hands_on]] §3。

## 4. 答案子现状/排期：入口文档顶部 > 案子板
- 回答案子现状或出新版产物前：① `sed -n 1,15p` 读入口文档（`_目录说明.md`）顶部全部 🔒 用户决定条 ② `ls -t` 看产物目录最新文件和改动时间（别的窗口刚动过没）③ 再看案子板。Why：11-19 圣诞排期只看板出两错——问「贬值转盘/掉落合成谁做」其实 11-18 已定张力；漏了另一窗口下午写进 `_目录说明.md` 顶部的「猜酒杯挪阶段1」，用户「不是加了吗」。看板巡检同步有延迟。(原 case_board_lags_entry_doc)
- 发现别的窗口正在改同一产物先停手，问用户归谁，见 [[feedback_no_two_agents_one_file]]。(原 case_board_lags_entry_doc)
