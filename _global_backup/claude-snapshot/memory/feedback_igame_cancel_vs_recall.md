---
name: iGame 活动 cancel vs recall
description: iGame 活动操作规则合集（12-01 合并）：下线按状态选 recall/cancel（X2 无审批态一律 cancel）；部署前查已有同节日单+按合服后服列表重筛+全量漏提对账；时长在 iGame 定不改配置；带预告期活动 startTime 要提前。
type: feedback
originSessionId: c540f3a7-ccbb-44c2-bcba-b55e73c2c111
modified: 2026-12-01T09:50:03.366Z
---

## 1. 下线：recall vs cancel（任务+状态分层）
- 任务层：①部署申请＝`submit`；②下线活动＝recall / cancel 都属于这里，按当前状态选：
  - 部署申请状态（审核中 / 已审未到 startTime）→ 撤回 recall：`activity/operation/recall`，单 id，多个循环；
  - 上线中状态 → 取消 cancel：`activity/operation/cancel`，批量 `ids`（逗号字符串，数组会 400）+ `reason`。
  - 不要用 `del`（对待审核活动无效）。
- Why：04-15 用户纠正三次后定稿；recall 不是为了「改」，和 cancel 目的相同（不让活动上/让它停），区别只是当前状态。04-08 已因混淆出过事故。(原 igame_cancel_vs_recall)
- 先确认状态（审批中 / 已审未到时间 / 已上线）再选接口。(原 igame_cancel_vs_recall)
- X3（1090）实测 10-16（万圣每日礼包 15197）：上线中 status=5 → cancel → 6=取消待审批（活动还在跑，玩家还能买）→ 另一人放行 → 7=已取消。☠X3 部署脚本查重闸门把 7 算活跃单，同 cfg 取消后重上会被误拦，要显式排除原单 id（范例 `igame-x3-activity-deploy\deploy_halloween_dailypack_reup_20261016.py`）。(原 igame_cancel_vs_recall)
- X2 实测 06-11（拓荒节 13541/13542 已完成）：X2 提交即直发无审批态（status 直接 20=已部署），recall 返回 success 但是空操作（updatedAt 不动、部署还在，别被 success 骗）⇒ X2 一律 cancel（逗号字符串 ids，成功 20→7）。P2 有审批流场景的 recall 仍未实测，下次 P2 下活动时验。见 [[workflow-x2-festival-launch-table]]。(原 feedback_igame_cancel_vs_recall)

## 2. X3 部署前两道检查 + 全量漏提对账
- ①提单前拉 iGame `/ark/activity/list`，按节日名/组的所有 cfg 列出状态 2/4/5/7/9 的单，逐张核时间、服列表、是否本该存在；可疑先报用户，别自己撤。②因合服，服列表除 Server 表 MergeTo 判活，再用 iGame 提单页服务器下拉框交叉：接口 `_common/global_game_info/getServers`（`GET /ark/game_info/brief_maps`，igame-query.js `--game x3 read`），10-23 有 113 服（含 9998 测试服），已合服不在里面。☠别用 `serverMgr/serverList/getServerList`（导量管理表，只有 1980 后 104 服，老服全不在）。Why：用户 10-23 要求；万圣出过撤回重提（15299→15306），10-19 合服剔 20 服后存量单的服失效，脚本查重（同 cfg+同服+时间重叠）抓不到别的 cfg 旧错单和已合服。10-23 首跑：W1 的 13 张单+15200 仍带 10-19 合掉的 20 服（15200 双实例 10-20 已热更修）。(原 igame_deploy_precheck_existing_and_merge)
- 工具：skill 目录 `igame_festival_precheck.py --keyword <节日> [--servers ...]` 一次跑完①②；部署脚本闸①死服/闸②查重见 skill `igame-x3-activity-deploy`。相关 `KB\产出-数值设计\X3_8-10月节日需求\_决策记录_按模块.md`。(原 igame_deploy_precheck_existing_and_merge)
- 全量漏提对账（11-13 黑五 100657 漏提后用户「有没有漏提的东西，别跟上次一样」）：`KB\产出-数值设计\X3_11月黑五节日\DLC4781放行批_20261113\全量对账\collect.py`（AO 并集＝ActvOnline master+df 节日 GroupId 或备注含节日名 ∪ 提单总表 ∪ 机检 v3；实时拉 iGame 单+GroupSchedule 宿主）→ `classify.py`（A 已开/B 本批/C 后续节点/D 随宿主/E 未来节点/F 用户定不上/G 不确定）；换节日改 GroupId、关键词和 B/C/E/F 字典复用。判据：每个主玩法的 BP/集市/拼图/累充/每日充值逐个看随宿主（GroupSchedule StartTime0+DurationType2）还是单独提；BP 和积分榜几乎都要单独提，最易漏。(原 igame_deploy_precheck_existing_and_merge)
- ☠判「开没开」只认 status 4/5/7/9 + responses 里 deploy=success 数，别只看自己单号：有人可能另建同 cfg 单（11-13 邹翰翎另建 15473，我的 15472 作废）。(原 igame_deploy_precheck_existing_and_merge)

## 3. 时长在 iGame 定，不改配置
- 活动/子活动「开几天」一律在 iGame 提单窗口定，不改 GroupSchedule DurationType/Duration 等。子活动随宿主的，告诉用户要改的是宿主那张单的窗口（及连带影响）由用户定。Why：10-26 万圣露娜拼图开 5 天，我把 GroupSchedule 10770 从随宿主改成固定 5d 塞进修复 MR，用户「我后台开5天不就好了」，已撤回。相关 [[reference_x3_config]]。(原 activity_duration_in_igame_not_config)
- ☠X3 节日每日礼包(ActvType=29) TC=0 走 iGame：新 AO 必须随节日配置 MR 加进 `gdconfig/Tools/table_exporter/PostProcessData.py` 的 SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS(+注释)，否则 ExportTable 报「不能是0」；先例万圣 103012~14 / 黑五 103015~17（2b320cbfd59）。(原 activity_duration_in_igame_not_config)
- 顺带：判 commit 有没有夹带文件看 `git show --stat`，别看提交前 `git diff --stat`（10-26 误报「.githooks 被提交」）。(原 activity_duration_in_igame_not_config)

## 4. 「X 点开始」＝玩家可玩时刻，带预告期要提前
- 用户说活动「周四 UTC0 开始」＝玩家那刻能玩（比赛开始），不是 iGame startTime；带预告期的（如公会远航赛 PreviewMinutes=60）iGame 开始要提前预告期时长。提单前查主表有没有预告/Preview 列；dry-run 汇报分开写「iGame 开始 / 玩家可玩(比赛)开始 / 结束 / 展示期结束」让用户确认。Why：10-28 远航赛灰度单 15385 按字面填 00:00，分组拖到 01:00，用户「是不是应该提早一个小时上啊」「这个得严肃注意一下」，撤回重提 15386（23:00）；交接文档明明写了没对照。规则已写进 skill `igame-x3-activity-deploy`。相关 [[project_x3_alliance_mobilization]]。(原 igame_start_vs_race_start)
