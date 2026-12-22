---
name: reference-x3-iap-delivery-giftid-race
description: X3 真实 IAP 发货用「下单时的 giftId」——活动礼包 giftId 非确定性(IdGenerater)就会跨周期滚动丢单，钱收了活动不标已购
metadata:
  node_type: memory
  type: reference
---

# X3 真实 IAP 发货的 giftId 契约（活动礼包必读）

**结论（铁律）**：活动挂的礼包，**giftId 必须是 activityId 的确定性函数**（`giftId == activityId`，或 `activityId*100+槽位`）。
用 `IdGenerater.Instance.GenerateId()` 随机分配 = 只要活动实例重建（周期滚动/重开），旧 giftId 就死，**跨边界的真钱订单静默丢单**。

## 链路（为什么会丢）
1. 真实 IAP **不走** `OnBuyGiftReq`，走 `GiftMeta.NotifyDeliveryGift(ntf)`；`giftID = ntf.giftID` = **下单那一刻客户端带的 giftId**（支付平台回调带回来）。
2. 活动实例重建时 `OnRemoveActivity` → `RemoveGift(giftId, notify:false)` —— **不通知客户端**！客户端界面上还留着死 giftId，照样能下单。
3. 发货落在死 giftId 上：`GiftData.ChangeGiftBuyInfo` 查不到 gift 就**静默新建一个裸 GiftInfo**（`purchaseNum=1 / activityId=0 / endTime=-1`，GiftData.cs:447-458），既不挂活动也不报错。
4. 于是：`GetActivityIdByGiftId(死id)=0` → 活动侧 `OnBuyGiftForGiftId` 派发的处理函数全部静默 return → **活动 `isPurchased` 永不置位**；而 `MAIL_BUY_GIFT`「Pack Purchase Successful」邮件在这之前就发了（GiftMeta.cs:2448 早于 2460/2465）→ 玩家有邮件、没权益。
5. `个人活动(TimeController>0) activityId == cfgId`（ActivityMeta.cs:1398，永久稳定）→ 谁的 giftId == activityId 谁天然免疫；随机 giftId 的档位单独中弹。

## 判据 / 排查口径
- 症状三连：**购买邮件已收 + 界面还显示 Buy + 服务端提示"未购买"** → 先怀疑这条，不要先怀疑配置。
- 时间对账：看订单 `created_at`（北京时间）是否贴着**玩家自己的周期边界**。`TimeCycle` `Attribution=1 / StartTime=00:00:00` 的活动，边界永远落在 **00:00 UTC = 08:00 北京**；数仓 `ods_user_order` 一句话就能捞出「贴边界下单」的可疑订单集。
- 已有同类兜底 = 抄它们：`ActivityMeta.WorldCupGuess.cs:25`（遍历同类型活动按 packCfgId 反查）、`PACK_TYPE_BATTLE_PASS_SCORE`（`ActivityUtils.BattlePassScoreGiftActivityId` 从 giftId 反推）、`GiftMeta.cs:822`（BuildAddAttrHeroPack 发货落在已收回 giftId 上要**钉钉告警转人工**，别无声吞单）。三处都为同一个坑打过补丁。

## 写新功能时的自查
1. 活动礼包 giftId 怎么来的？随机 = 立刻改确定性，或至少写进活动 data（世界杯把 giftId 存在 `worldCupGuessData.packA.giftId` 里就是为了能兜底）。
2. 「已购」状态有没有第二条不依赖 giftId 索引的写入路径？（`AddGiftReward` 的 `PACK_TYPE_ACTIVITY` 分支只认 `giftId==activityId`）
3. 发货落空时有没有告警？静默 = 只能等玩家客诉。

案例见 [[project_x3_hero_handbook]]（X3NEW-3198，豪华档 Pack2 中弹，基础档同活动同玩家历次正常）。

## 写这类「兜底/自愈」代码的两条通用原则（2026-08-27 review 后定）
1. **严重级阶梯**：兜底**命中** = 已自愈、无需人工介入 → `Info`；兜底**失败**（钱收了没权益）→ `Error` + `ServerConst.DING_TALK_NOTIFY_FLAG`。
   别把已自愈的事件打成 Warn 混进待处理告警，也别让真失败只躺在 Info 里。
2. **兜底遇歧义宁可不猜**：反查候选多于一个时，打 Error+钉钉并**放弃兜底**（退回原行为），
   不要按遍历顺序取第一个。这类歧义只可能来自配置错误（如同一 Pack cfgId 被两个同类活动引用），
   猜错=把订单记到错误的活动实例上，比不记更难查。同时把它依赖的**配置契约写进 doc 注释**，别留隐式假设。

## ★「周期/场次归零限购」不需要换 giftId —— 重置状态，别换身份（2026-08-27 与限时抢购会话对齐时定）
遇到「每场/每期限购 N 次，换场要归零」的需求，**别用「删掉 gift 再以新号重建」来实现归零**（那正是本文那条丢单坑的来源）。
仓里早有现成原语：**`GiftMeta.ResetGiftPurchaseNum(long giftID)`**（`GiftMeta.Activity.cs:100`，`giftInfo.purchaseNum = 0`），
已有两处先例在用：`ActivityWishingPoolCondition.cs:43`（许愿池）、`GiftMeta.Daily.cs:167`（每日特惠）。
✅ 正确形状 = **giftId 确定性**（`activityId*100+槽位`）+ 换场时 `ResetGiftPurchaseNum(giftId)`。限购语义完全等价，且跨期迟到发货不落死号。
✅ 若业务上确实要「每场一只 gift」（要留每场购买记录），就让 id **编码场次** `f(activityId, 场次序号)`，别用 IdGenerater ——
   随机号连「是哪一场」都丢了，迟到发货无从归属。
🔴**同族实锤**：限时抢购 `ActivityMeta.FlashSale.cs:287` 用 `IdGenerater.GenerateId()` + `:298` 换场重建
（代码注释自陈「以新 giftId 重建 ⇒ purchaseNum 归零 ⇒ 每场限购生效」），已由抢购会话记为「上线前必修」。

## ⚠️ 兜底「补记已购」的语义边界：限量/限购类活动不能照搬
`EnsureActivityGiftPurchased`（把已购补记到当期真实礼包）适用于**一次性购买解锁**语义（养成手册：买了就是买了）。
**限量/限购类（限时抢购这种带 personalBought / globalRemain 的）不能照搬** —— 把跨期迟到的订单补记到新一期，
等于让玩家用旧期的钱吃掉新期的额度/库存，把两边账都算错。
这类活动必须先定**产品策略**（① 认旧期、发货但不计新期限购 ② 拒绝并退款 ③ 计入新期），别让兜底代码默认替产品做决定。


## ☠钓鱼 BP 包内容为空 → 发货报错整单回滚 = 收钱不发货（11-25 P0，已查实）
- 4903130（高级 $9.99）和 4903131（至尊 $19.99）没配礼包内容，奖励全靠「解锁后 BP 补发」。服务端发货拿到空列表就报错，见 `Payment.cs:192-194`；`StorageMeta.Endow.cs:97` 返回 1004008，整笔回滚，**连解锁那一步都走不到，第一单就不发货**。现金单钱已扣、不计入限购、界面照样能买，所以玩家会买第二次；金砖单会退回金砖，但数仓里留下一条假的扣款记录。订单在写订单记录之前就失败了，**数仓和 iGame 订单页都看不到，只有 Loki 能查到**。
- 11-25 共 17 次失败，都在 09:05~11:14；11:19 起恢复正常（应该是修好上线了，上线记录未核）；全服只补 2410187 金砖 1999、1859440 金砖 999。原写 08:00~12:00 共 17 次失败，现金付款 6 人；2410187 两单至尊、1831239 两单高级（其中一单已被 Google 退款）。证据在 `KB\_自动流水\BUG排查61125_通行证重复购买_2410187_1831239\`。
- 教训：查「买了没到账」不能只看数仓或 iGame 订单，必须用 Loki 按 uid 搜支付报错；新开的 BP 包，内容为空就会触发这个 BUG。（更正：此前写的「重复付款原因是限购只在金砖路径检查」，这次查到的原因不是它。）
- 补偿口径（用户 11-25 定）：重复付款已人工解锁的，只退多付的份数；**已被 Google/商店退款的单子不再补**（「google退的不用加了」）。退款用金砖，$1 = 100 金砖。
