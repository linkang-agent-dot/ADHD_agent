# 双倍券残留预占 GM 释放（11-24，AI-45360）
- **问题**：11-23 17:52～22:46 GP 支付停摆期间，玩家发了 PrepareGiftCouponReq 但没付成款，留下的预占没取消也没结算。!6120 之后这些预占要一直占券到活动结束后 1 小时，玩家买其他券包报 1010064。
- **决策**：走 GM，按名单释放。用户 11-24 拍板。
  - 否决方案：改 `CountsAsReservation`，让准备超过 N 小时的预占自动失效。这样能全服统一生效，但改动的是公共规则。
- **修复**：!6164，commit 4fb8a7092a6，GM 是 `gmgiftcouponpackreleasestale [minAgeMinutes=60]`。
  - 只释放没取消、没结算、准备时间早于 now 减 minAge 的预占，标记 cancelProof=gm_release_stale。
  - 迟到的付款回调由 !6120 的 PaidUnsettled 兜底。
- **名单**：`coupon_release_list_1123.csv`，60 个玩家、43 个服。来源是 Loki 里 11-23 17:45～22:50 的 PrepareGiftCouponReq。
- **执行步骤**：
  1. MR 合并后做服务端热更。
  2. 先对 2560 服 2465969 试跑一次，用 `gmgiftcouponpackstatus` 对比执行前后的 `pending=`。
  3. 试跑没问题再按名单批量执行。
  4. 验证 2465969 能买到 3740008。

## 11-24 晚：已热更，正式服发 GM 的方法（接手看这里）
- 用 `C:/Users/linkang/.claude/skills/igame-gm-send/scripts/send_gm.py`，参数 `--env prod --server <服> --players <账号uid> --cmd <命令>`。每条都会进 iGame 审批队列，要人放行；60 人就是 60 单。
- 命令名：`giftcouponpackreleasestale`，可选参数分钟数，默认 60。核对用 `giftcouponpackstatus` 看 `pending=`。不用带 gm 前缀，服务端会自动转小写并补上（send_gm.py 注释里有实测记录）。
- 怎么判断成功：放行后查 `gm-operate/detail?id=<操作单号>`，returnInfo 里要有 `errCode:0`、`released=N`，再执行 status 看 pending 降到 0；最后让玩家试买 3740008。
- 顺序：先试跑 2560/2465969（status → release → status），通过后再按 csv 批量执行，逐单查 detail 汇总 released 的数量。

- 11-24 20:4x 试跑已提交：14868 是 status，14869 是 releasestale，目标都是 2560/2465969，正在等审批。审批结果用 `igame-gm-send/scripts/poll_gm_detail.py 14868 14869` 轮询。
- ✅ 11-24 20:45 试跑通过：14869 返回 errCode0、released=3（3 个 token）；14868 返回 pending=0（结果显示它在释放之后才执行）。命令名和热更都确认可用。还差：玩家实际买一次 3740008，以及其余 59 人的批量执行。
- 11-24 20:5x 已批量提交剩下 59 人的 releasestale，单号 14870~14928，单号和玩家的对应在 `release_ops_batch.json`，正在等审批。查结果：`poll_gm_detail.py $(seq 14870 14928)`，汇总每单的 released 数和 errCode。
- 11-24 20:50 已用法语回复 AICS 工单 6b0544f27ca8951e536e43b0（2465969，AI-45360），回读确认送达：告诉玩家已修好、请重启游戏再买。没有承诺补偿。玩家在工单里还提到没收到 50% 折扣券，客服 16:28 已经回过，这次没有回应这一点。
- ✅ 11-24 20:57 批量执行完成：59 单全部 errCode0。19 人共释放 24 个预占；40 人 released=0，说明他们当时没有残留预占（预占已经正常结算或取消过）。原始结果见 `release_batch_results.txt`。加上 2465969 的 3 个，一共释放 27 个，这个案子的 GM 部分结束。
