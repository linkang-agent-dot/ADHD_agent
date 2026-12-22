# 黑五省省卡 · 服务端实现设计

> 实证基准日 **2026-11-03**。方案总览与决策点见 [00-Overview.md](00-Overview.md)。本文按决策 **D1-A / D2-A**（推荐项）编写；选其他项时的差异在对应小节注明。
> 高频变动文件只写符号名，用 `grep -n "<符号>" <文件>` 定位。

## 1. 需要改的地方

### S1 新任务类型 904 计数（`TriggerMeta`）

**位置**：`server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs` 的 `TriggerRechargePointCount(string priceCfgId, int giftCfgId)`。

**为什么挂在这里**：服务端给 900 / 902 加充值积分的 `AddTriggerData` 只出现在这个方法里（`grep -rn "EventTaskType.RechargePointCount\|EventTaskType.ActvRechargePointCount" server/GameServer.Hotfix` 只命中 `TriggerMeta.cs`），而它的调用方如下（本会话 grep 亲核）：

| 调用方 | 场景 |
|---|---|
| `GiftMeta.HandleGiftReward`（普通礼包） | 现金 IAP 到账、金砖、Editor 模拟购买 |
| `GiftMeta.HandleGiftReward`（一键全购分支，传 `buyAllCfg.Price`） | 一键全购 |
| `GiftMeta.HandleGiftReward`（Ark 分支，`giftCfgId` 传 0） | iGame 推送礼包，与本功能无关，按 `giftCfgId<=0` 跳过 |
| `GiftMeta.DeliverPaidOrderOverLimit` | 已付款但超限购的订单补发 |

复核：`grep -rn "TriggerRechargePointCount" server/GameServer.Hotfix --include=*.cs`

**改法**：新增私有方法，在 `TriggerRechargePointCount` 里 `CConstCfg.Instance.DoNotRechargePoints` 提前返回**之前**调用（904 计的是购买次数，与是否给积分无关）。

```csharp
/// <summary>
/// TaskType 904：购买「被活动 ActivityBoundPacks 收录且配了 Allowance」的礼包，按活动 ContentID 计 1 次。
/// 计数对象用 Allowance>0 区分「可折扣礼包」与省省卡本身（卡不配 Allowance，不计数），见 AIDocs/Black-Friday-Saving-Card。
/// </summary>
private void TriggerActvBoundPackBuyCount(int giftCfgId)
{
    if (giftCfgId <= 0 || CPack.I(giftCfgId) is not { Allowance: > 0 })
    {
        return;
    }

    if (!CActvOnline.Instance.ActivityBoundPackToActvIds.TryGetValue(giftCfgId, out var actvIds) || actvIds?.Vals == null)
    {
        return;
    }

    // 多个 ActvOnline 行共用 ContentID 且都收录同一礼包时只计一次，否则同一组任务会被重复加
    using var _ = HashSetPool<int>.Get(out var contentIds);

    foreach (var actvCfgId in actvIds.Vals)
    {
        var contentId = CActvOnline.I(actvCfgId)?.ContentID ?? 0;

        if (contentId > 0 && contentIds.Add(contentId))
        {
            Handler.AddTriggerData(EventTaskType.ActvBoundPackBuyCount, contentId, 1);
        }
    }
}
```

- `ActivityBoundPackToActvIds`（礼包 → 活动 ID 列表）是导表时生成的反查索引（`gdconfig/Tools/table_exporter/def/actvonline_def.py`），与 902 用的 `RechargePointPackToContentIds` 同源，**不需要改表结构**。
- `HashSetPool<T>` 定义在 `client/Assets/TFWCore/Script/Common/Pool/ObjectPool.cs`（命名空间 `GameCommon.Pool`），服务端已有用法（`grep -rn "HashSetPool<" server/GameServer.Hotfix`）；`TriggerMeta.cs` 需补 `using GameCommon.Pool;`。
- `EventTaskType.ActvBoundPackBuyCount` 由导表生成（见 S2），不手写。
- 只在服务端计数：客户端 `ActivityTaskCondition` 的任务管理器包在 `#if !_CLIENTLOGIC_` 里，进度由服务端同步，客户端无需对应改动。

> **D1-B**：把 `CPack.I(giftCfgId).Allowance > 0` 换成「礼包在 ActvOnline 新列白名单中」，并在 `actvonline_def.py` 生成对应反查索引。
> **D1-C**：S1 / S2 都不做，阶段任务直接配 902。

### S2 导表脚本：904 的参数个数特例

**位置**：`gdconfig/Tools/table_exporter/def/tasktype_def.py` 的 `SPECIAL_PARAMS_COUNTS`。

**必须加 `904: 2`**。原因（亲核 `user_convert_func`）：`ParamCount` 按 `EventTxt` 里 `{n}` 占位符个数算。904 的文案只有一个 `{0}`（次数），会被算成 1 → 生成 `NoParameterKey` → **不按 ContentID 区分活动**，任何活动的可折扣礼包都会给所有 904 任务加数。902 与 6002 正是因为同样的原因被列进这张特例表（6002 的注释写明了这个坑）。

改完跑本地导表（`cd server && make cfg`），确认生成物 `client/Assets/Scripts/CSSharedHotfix/Common/Task/TaskType.cs` 里出现：

```csharp
public static readonly OneParameterKey<int> ActvBoundPackBuyCount = new (TaskType.ActvBoundPackBuyCount);
```

### S3 GM：查看省省卡状态（新功能必备验证物）

**位置**：新文件 `server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.SavingCard.Gm.cs`（放 `GiftMeta` 的 partial 里，才能调用私有的 `GetExpectedPackPrice`）。

```
[GMHandler("[活动_省省卡]查看状态(活动配置ID)", GMAuthorityType.GM_NORMAL)]
```

输出：该活动 `ActivityBoundPacks` 中每个礼包的 `cfgID / 是否有 gift 实例 / purchaseNum / BuyCount / Allowance / 当前应付价格档`（`GetExpectedPackPrice(cfg, new BuyGiftExtraInfo{ useDiscount = CheckCanUseDiscount(...)==Success })`）、券道具持有数、活动 ContentID 下 904 任务的进度。日志只用 Info（服务端禁打 Warn）。

### 编译注意

S2 导表会重新生成 `CSSharedHotfix/Common/Task/TaskType.cs`。按根 `CLAUDE.md`，改动波及 `CSSharedHotfix` 时**不要手敲 `dotnet build`**，一律走 `start-server` skill 的 `make start_*` / `make cgs`。

## 2. 零改动复用的链路（逐项证据）

下表各环节本方案**不改代码**，只靠配置驱动。证据均为本会话 Read 亲核。

| 环节 | 现有实现（符号） | 行为 |
|---|---|---|
| 建礼包实例 | `ActivityMeta.AddNewActivityIds` → `GiftMeta.CreateActivityBoundGift` | `ActivityBoundPacks` 里 PackType 在 `ConstCfg.ActivityBoundGiftPackTypes`（当前 `1`）内的礼包，以 `giftId = cfgID` 建 gift；`endTime` 未变则直接返回（重登 / 热更不会清零已购次数） |
| 回收礼包实例 | `ActivityMeta.RealRemoveActivity` → `GiftMeta.RemoveActivityBoundGift` | 与建立对称 |
| 购买时间门控 | `GiftMeta.CheckCanBuyGift` → `RechargePointWhitelistUtils.IsPackOwnerActivityOpen` → `ActivityMeta.IsAnyActivityInstanceOpen` → `CheckIsActivityOpen` | 按活动 `endTime` 判断（不是 `actvEndShowTime`），活动结束即不可买 |
| PackType=1 实例窗口 | `CheckCanBuyGift` 的 `PACK_TYPE_RECOMMEND` 分支 | 没有 gift 实例或不在 `startTime~endTime` 内 → `ErrCodeGiftCfgNotOn` |
| 限购 | `CheckCanBuyGift` 的 `cfg.BuyCount` 判断 | `purchaseNum >= BuyCount` → `ErrCodeGiftBuyLimit`；原价、折扣共用同一 gift，天然互斥 |
| 券校验 | `CheckCanBuyGift` → `GiftMeta.CheckCanUseDiscount` | 赠送时禁用折扣（`ErrCodeGiftNotAllowDonateUseDiscount`）；无券 → `ErrCodeGiftDiscountNumIsNotEnough` |
| 价格校验 | `CheckCanBuyGift` → `GetExpectedPackPrice` | 优先级：周特惠 > 折扣券（`useDiscount` 且有 `PackAllowance` → `PackAllowance.Price`）> 原价；客户端传的 `realPackPrice` 不符 → `ErrCodeGiftPriceIsNotMatched` |
| 发货扣券 | `HandleGiftReward`、`DeliverPaidOrderOverLimit` | `useDiscount` 时 `ReduceItem(券, 1, ItemOPBuyGift)`；券不足 → 拒发（付款未发货，转人工） |
| 现金订单价格绑定 | `server/GameServer.Hotfix/Module/DeliveryModule.cs` 的 `OnNotifyDeliveryReq` | `priceId != Pack.Price` 时，`useDiscount==true` 豁免（目前该分支只打 Info，不拦截） |
| 金砖支付 | `GiftMeta.OnBuyGiftReq` | 按 `realPackPrice`（已经过价格校验）扣金砖 |
| 节日累充积分 | `TriggerRechargePointCount(priceId = realPackPrice)` | 902 按**实付**档位的 `PackPrice.Points` 加分 |
| 余券回收（D2-A） | `ActivityMeta.RemoveActivity` → `RecycleActivityItem` | 活动结束时按 `ItemRecycle` 回收；同配置还有其他实例在跑（合服）时不回收 |
| 余券过期（D2-B） | `StorageMeta.Expire.cs` 的 `OnHandlerItemExpire` | 到期删除并发邮件 `1000045` |
| 阶段奖励 | `ActivityTaskCondition`（`ActvType=5`） | 按 `ActvTask.ContentID` 建任务；未领奖励按 `ActvOnline.MailID` 补发 |

## 3. 风险

| # | 风险 | 触发条件 | 处置 |
|---|---|---|---|
| R1 | 活动结束瞬间的在途订单发货失败 | 玩家在 `endTime` 前下折扣单，到账时活动已结束、券已被 `ItemRecycle` 回收 → `HandleGiftReward` 返回 `ErrCodeGiftDiscountNumIsNotEnough`，付款未发货 | D2-A 下由运营按订单人工补发（窗口为支付到账延迟，通常很短）；不能接受就选 D2-B |
| R2 | 服务端不为未到账订单预占券 | `GiftData.clientGiftId2ItemID` 标了 `[BsonIgnore]`，且只有客户端写入（`grep -rn "clientGiftId2ItemID" server client/Assets/Scripts`），服务端 `GetUsedItemCount` 恒为 0 → 并发多笔折扣单都能通过下单校验 | 本方案券数 = 礼包数、每包限购 1，并发单不会超出券数；只要守住 [00 §2.1](00-Overview.md) 的等价约束就不触发 |
| R3 | 904 被生成成 `NoParameterKey` | 漏做 S2 | S2 + 导表后检查生成物 |
| R4 | 共用 ContentID 的活动重复计数 | 两个 ActvOnline 行 ContentID 相同且都收录同一礼包 | S1 代码里按 ContentID 去重 |
| R5 | 904 计数对象定义隐式 | 以后别的活动在 `ActivityBoundPacks` 里放了配 `Allowance` 的礼包，也会被 904 计数 | 只有配了 904 任务的活动会显示该进度；TaskType 表说明列写明计数口径 |
