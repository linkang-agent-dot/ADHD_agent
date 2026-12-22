# 官方 4078 专项审查：有同类锁券问题，4075 未覆盖这一关闭时点

**结论：有。** 指定 master `a5ebf674d3e`（包含 `dc596638c73`）在 Prepare 成功后，现金路由仍可能弹支付方式浮窗；关闭这个浮窗只回调失败，不取消服务器预约。指定 dev `e0318289e65`（包含 `cf79d9b637e`）同样存在：本次核查的11个相关源文件与 master 逐文件 SHA256 完全一致。

**锁券没有自动超时释放。** 在没有后续有效取消或结算的情况下，预约持续占用可用券额度；等待15秒、20秒或15分钟、重登及活动到期均不会自动使这条预约退出预占计数。券道具本身尚未扣除；受影响的是可用券额度。

## 触发步骤
1. 使用真实可买的双倍券 SKU，持有1张券，金砖不足。账号已解锁 Web 支付、该价格有 Web 档位；选一个不会直接快捷跳 Web 的条件，例如 GP 包 `GpWebPayQuickOpen=0`。这是代码触发条件，本轮未查询线上该开关实际值。
2. 在双倍券专区点击购买，弹出金砖不足窗，选择现金直购。
3. 官方修复的 CustomCashConfirmAction 调用 PrepareGiftCouponPurchase(...forceCashMode:true)，取得服务器授权并预占这1张券。
4. Ack 到达时双倍券专区仍打开，canContinue=true；forceCashMode 分支调用 BuyGiftInCashMode，进而弹出 UITokenPayWebSelect。
5. **不确认任何支付方式，点遮罩/关闭支付方式窗。** UI.OnHidden 调用 OnCancel；这个回调只清客户端购买计数并回调 PayFailed，没有发 CancelGiftCouponReq。尚未进入 SDK，因此也不会产生 SDK 明确取消事件。
6. 返回专区尝试另一个 SKU：余额仍显示1张券，但服务器 reserved=1，返回专用占用错误1010064。同一期同SKU重试可以复用原预约继续付款；并非所有购买永久不可恢复。

## 4075 为什么没有覆盖
4075 `3f965794d72` / 合并 `42b4b146e69` 已包含在指定 master。它处理的是 **Prepare Ack 到达时，原购买界面已经关闭或活动已变**：OnPrepareGiftCouponAck 检查 request.canContinue=false，才发付款前取消。

本场景中 Ack 到达时原专区仍打开，该检查正常通过；之后才打开并关闭支付方式窗。此后的 OnCancel 不再走 Ack 中的 canContinue 检查。官方4078另外处理了“拿到授权后发现仍需回到金砖不足窗”的释放，但 forceCashMode 分支先 return，不进入该分支。两处都没有覆盖这里的二次选择窗取消。

## 证据行号
以下均来自固定 master `a5ebf674d3ea71243fbe36d8f704f8102cb7afac`，保存在 [master源码快照](4078_official_master_evidence/master/)。dev 对应文件字节相同，行号相同。

| 文件 | 行号 | 事实 |
|---|---:|---|
| client/Assets/Scripts/Entity/Player/Gift/GiftMeta.GiftCoupon.cs | 213 | 不足窗确认后以 forceCashMode=true 发 Prepare |
| 同上 | 281–284 | 4075释放只在 Ack 时 canContinue=false 触发 |
| 同上 | 286–297 | forceCashMode取得授权后调用 BuyGiftInCashMode 并return |
| 同上 | 207、299 | “回到不足窗前取消”在另一分支，未覆盖现金分支的支付方式窗 |
| client/Assets/Scripts/Entity/Player/Gift/GiftMeta.WebPay.cs | 43 | 现金入口调用 TryShowTokenPayWebSelect |
| 同上 | 162–174 | Web解锁且有映射即可弹支付方式窗 |
| 同上 | 195–199 | OnCancel仅 RemoveClientCount 和 PayFailed 回调，无取消预约请求 |
| client/Assets/Scripts/UI/UITokenPayWebSelect.cs | 107–114 | 未确认就关闭时实际调用 Data.OnCancel |
| client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs | 387–397 | 上层回调只提示/刷新卡片，无取消预约；canContinue判断的是专区自身 |
| server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs | 79–86 | reserved计数只排除cancelled/settled，不判断预约年龄或activityEndTime |
| 同上 | 104–108、330起 | 预约加入玩家数据后持久化，重登不消失 |
| 同上 | 144、151–158 | 有效Cancel协议才会将未结算预约标为cancelled并存盘 |
| client/Assets/Scripts/CSShared/Game/DataModel/GiftData.CouponPack.cs | 9–10 | couponPackPurchases是DB持久化字段 |
| server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Receipts.cs | 103 | 自动归档仅处理Revision>0的终态 |
| server/GameServer/Model/GiftCouponPackReceiptPolicy.cs | 16–17、22 | 未取消未结算预约Revision=0，不会被归档删除 |

## “会锁多久”的几个时间点
| 时间/事件 | 是否释放这条服务器预约 |
|---|---|
| 客户端等待Prepare的15秒计时 | 否。Ack到达时GiftCoupon.cs:264已删掉计时器；计时器本身也只删客户端请求并回调失败（:231–238）。 |
| 付款前取消凭证的20秒窗口 | 否。HotfixPolicy.cs:18、40–49是**接受取消请求的最大年龄**，不是自动到期释放；本路径没有发送取消请求。 |
| 客户端PendingPayLocks的15分钟 | 否。WebPay.cs:336是另一种平台待支付确认锁；此场景关闭选择窗时尚未调用DoPlatformPay。 |
| 活动结束 | 不自动释放。遍历可复用pending时跳过已过期记录（CouponPack.cs:70），但reserved计数（:80–81）仍包含它。 |
| 重登 | 不释放。记录已持久化，待支付预约不会被终态归档裁剪。 |
| 后续有效取消或同一预约成功结算 | 才会退出reserved；同SKU重试可取回原授权并继续购买。 |

## 本轮验证与范围
- 已将六个指定提交解析到完整SHA，并核实4075合并提交是master的祖先；master/dev上述11文件逐SHA一致：[版本及指纹清单](4078_official_master_evidence/manifest.json)。
- **重新使用官方master真实 TryShowTokenPayWebSelect 方法进行最小离线复核**，窗口/SDK使用边界替身。关闭回调观测：`payments=0, failure_callbacks=1, cancel_requests=0, removed_client_counts=1`；编译和执行exit0。日志：[probe/run.log](4078_official_master_evidence/probe/run.log)，[绑定官方源码SHA的证据](4078_official_master_evidence/probe/evidence.json)。该探针本轮实际运行，未复用!6088的运行结果充数。
- 同次编译执行官方master真实HotfixPolicy，20000ms取消年龄接受、20001ms拒绝，确认20秒是请求接受窗口。
- 仅审这一条风险；无项目修改、MR/提交评论、部署、购买或发奖。未做Unity实机、生产玩家复现或线上版本核对。本结论覆盖指定官方提交，不能据此断言某个线上玩家当前正在锁券。
