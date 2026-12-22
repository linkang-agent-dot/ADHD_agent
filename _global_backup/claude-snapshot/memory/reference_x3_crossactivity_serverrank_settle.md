---
name: reference_x3_crossactivity_serverrank_settle
description: X3 跨服活动挂的「内容表本服榜(ServerRank)」要在 ServerActivityRankMeta.CheckCanHaveRank 里按 ActvType 显式放行，否则整榜不结算；弹珠 11-07 万圣漏发实例 + 至尊皮显示锁定连带
metadata:
  node_type: memory
  type: reference
  originSessionId: c054217e-131b-4aa3-8e4e-8f13780c658d
  modified: 2026-11-18T09:58:00.174Z
---

- ☠跨服活动（ActvOnline.CrossServerRank=1，游戏服上是 IsGlobal 镜像）的本服榜，只有 `ServerActivityRankMeta.cs` `CheckCanHaveRank` 的 switch 列了该 ActvType 才会建榜/结算/删榜；没列 = 活动中照样能写分看榜，结束**静默不发奖无日志**。11-07 万圣弹珠 2033 整榜漏发即此（Marble 未列）。新玩法挂 ServerRank 或克隆到跨服前，先查这四处 switch（CheckCanHaveRank/HandleActivityRankInfo/DeleteActivityRankInfo/枚举榜ID）。前例：2740 尼罗转盘榜 169（ServerRank 被清空）。
- 判法：logcli prod `{env="prod",type="app/v1"} |~ "RankType.<榜号>|<榜号>_[0-9]"` 结束时刻有无 `SendRankRewards`；跨服榜在 CenterService，本服类榜通常也在 Center 日志里出现（601~614 那类）。
- 至尊皮(HeroSkin.AdvanceFromSkinID>0, IsHide=1)：服务端发组件道具(UseEffect22)直接解锁不校验前置；客户端列表只显示前置传说皮卡 ⇒ 没前置=卡显示锁定（玩家报「拿到了没法解锁」）。排至尊皮投放时，组件和前置传说皮要保证同一批人都拿到。
- 舆情群(cidCHXNyAzmv1My7yOEXZAKaw==) dws 只读得到「消息通知」自动预警，人工消息加密；要原话去 AICS 按 aics 标签找单（`x3_bug_dingtalk_loop.py` 的 `ark()` 可直接复用）。玩家口径：Sea/海洋=本服榜，World/世界=跨服榜。
- 11-18 老虎机 103791 审查（`KB\产出-数值设计\X3_11月黑五节日\老虎机排行榜发奖审查_20261118\`）：①☠Center 跨服活动在 iGame **下线/取消 = 立刻按当前名次发奖**（`CrossActivityMgr.DeleteActivityAsync` 先 `OnActivityTimeEnd`）；没有改结束时间的接口，改时间只能下线重提，会发两份奖。②结算邮件放在 MailMgr 内存延迟队列里（10 秒～5 分钟），而「已发奖」标记先落盘，窗口内 Center 崩溃会丢邮件且不会补发；结算窗口内别动 Center，可按日志 `SendRankRewardMails: ID … data` 人工补发。③游戏服本服榜白名单仍无 507。
关联 [[reference_x3_beta_server_logs_logcli]] · [[feedback_release_impact_server_vs_client]] · `KB\方法论\X3线上BUG修复自动化流程.md`

## 漏发榜补发：名次重建口径（11-07 2033 补发实证，mailId 4927470）
- ★名次源首选 `v1090.ods_user_activity` `activity_type='3'` 的 `activity_score`（=服务端每次写榜的分，attribute1 带 activityCfgID）：取每人 max、`max_by(server_id,created_at)` 当结算所在服、同分按首次达到 max 的时间。验证两道：①和道具流水重算（弹珠=actv_marble 消耗1214+1217 ×ScorePerMarble）逐人对账 ②和同活动已正常结算的跨服榜 `SendRankRewardMails` 日志里的 score 对账（2033 案 140/140、61/61）。
- ☠合服判据别信 Server 表第4列日期（是开服日不是合服日）：看 ods 里源服号最后出现时刻（第八批=11-03 上午）。活动中途合服的玩家，服务端累计分会带到目标服；只要合服后在目标服写过分就归目标服榜。
- ☠按 server_id 分组时别加单服号分数预过滤（HAVING），会把中途换服号玩家的前半段砍掉造成假差异。
- 落地：名单/导入/文案 = `KB\产出-补发邮件\X3\2026-11-07_万圣弹珠本服榜2033漏发_*`；文案沿用模板1000018官方译文裁剪（同尼罗169先例）；提交后 status=2 要另一人放行。
- ☠「补发只覆盖 63/98 服」不是漏取：榜有上榜门槛 `RankCfg.RankCondition`（2033=80000，2032=150000），没人达标的服本来就不发。核覆盖面先查门槛再逐服对（11-09 逐服表 `KB\_自动流水\BUG排查\X3_万圣弹珠2033_逐服核对_20261109.csv`，漏0多0）。
- 11-09 根因修复：master !5317 / dev !5318 / df !5319，四处 switch 补 Marble；Hotfix dll 热更生效，只对热更后新开的实例有效。
- 服务端不碰主仓也能编译：`D:\X3Marble2033_20261109\build_hotfix.py <ref> <outdir>`（git archive server + 共享客户端目录，按 MakeLink 映射复制，再 dotnet build GameServer.Hotfix）。

## ☠ 公会侧条目无展示期坑（2026-11-26 远航赛定位）
- UnionActivityMeta 建条目 `actvEndShowTime=endTime`，只有 MainRankID 属 RankCfg catalog 16(ACTIVITY_SELF_UNION) 才 +ActvEndShowTime；catalog 18(UNION_CROSS_RANK) 等跨服联盟榜 ⇒ endTime 当刻 RealRemoveActivity。
- 凡「Center 在 OnActivityTimeEnd 结算→回推游戏服→公会侧按 GetActivityData 落地」的设计都会静默丢（无报错）。新做公会跨服活动：结算要么在 endTime 前、要么公会侧落地不依赖条目、要么条目保留到展示期。
- 本地 GM 立即结算在 endTime 前，测不出；验收必须跑真实到期结算。
