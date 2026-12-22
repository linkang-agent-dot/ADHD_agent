---
name: reference_x3_pack_privilege_perks
description: X3 礼包挂「权益」的纯配置做法（Pack.Privilege→Privilege 表），给 BP/月卡加权益前先查哪些类型代码真实现了
metadata:
  type: reference
---
- `Pack.Privilege`(第48列) 填 Privilege ID（多个用 `|`），买包即获得权益；先例 月卡 30001=`103|104|108|109`、19001=`105`。
- `Privilege` 表字段：ID / PrivilegeType / PrivilegeName2 / PrivilegeUnlockDesc / DK_DisplayKey / EffectParam / DurationType(1=设定 2=叠加) / Duration(如 7d/15d/30d)。
- 代码实现的类型（`client\...\Common\Const\PrivilegeConst.cs` + `server\GameServer.Hotfix\PlayerMeta\PrivilegeMeta.cs HandlePrivilegeInfo`）：1=buff(EffectParam=buffId|值) · **2=限时解锁专属商店(EffectParam=ShopId，`ShopMeta.UnlockShopByShopId`)** · 3 竞技场跳过 · 4 黑市自动鉴定 · 5 自动情报 · 7 深海贸易港第二船坞 · 8 套餐一键制作。
- ☠ **type 6「购买至尊BP可获得双倍免费奖励」(行106) 只有表行，代码没有常量也没有实现 → 不能用**；新增类型从 9 起（常量文件注释写「从 7 起」已过时，7/8 已占）。
- 常用纯配置组合：type2 解锁专属商店 + 商店里放 0 价、每日限购 1 的商品 = 「每日免费领 X」权益（集卡册 BP 10-27 方案用这套）。
相关 [[project_x3_festival_cardbook]]
- ☠ **商店里「单个商品按权益显示」没有现成条件**：ShopItemCfg.UnlockType=任务/旗舰等级/累充积分；ShowType=前置商品/任务/时间/远征赛季；RequirementPurchase 走 `ConditionEvaluator`，但 `ExpressTyp`(client\...\CSShared\Common\Const\ExpressTyp.cs) 没有 privilege 类型。零开发替代=type2 解锁一个独立小商店，界面上并成原商店的一个分区。

**☠ 权益专属商店必须单独一个 ShopGroupCfg（2026-10-28 节日集卡册实撞）**：`ShopGroupCfg.ShopType=1`（UIItemShop）只渲染 `Content` 的**第一个**货架、没有组内页签——把权益货架 `Content=1601|1602` 并进现有组，1602 永远显示不出来（有没有权益都一样，`SelectedShopTypeID` 也不起作用）。组内多货架页签只有 `ShopType=9`（UIActvShop，如弹弹乐 166）支持。正确做法照限时专属商店 140/141：新建一个组，`Content=<权益货架>`、`ShopType=1`，持权益时 `CheckShopGroupOpen` 为真才在 UIShop 底栏出页签；入口直接 `UIShopData{SelectedShopID=<该组>}`。例：鉴赏家专享 = 组 163 / 货架 1602 / Privilege 120。
- 2026-10-31 ☠把通行证/权益打包进别的礼包（例：黑金皮肤礼包送黑金鉴赏证 Privilege 120）前，先看 Privilege 表的 DurationType：1=SET（从购买时刻重新计时，不叠加），2=ADD（往后加时长）。120 是 SET 21d，已持有的人再拿到只是重新计时，等于白送，必须定「改送等值道具 / 文案写明延长 / 不处理」。另外礼包行必须填 Pack.Privilege 列（[48]），只在 Reward 里放道具不会开通权益。代码：`server/GameServer.Hotfix/PlayerMeta/PrivilegeMeta.cs` 70-75 行。
