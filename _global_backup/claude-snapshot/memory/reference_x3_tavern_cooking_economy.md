---
name: reference_x3_tavern_cooking_economy
description: "X3 酒馆做菜的经济链路：素材从哪来（不是金币）、做菜代码/表、金币从哪出；问\"X3做菜花什么/素材来源\"先读"
metadata:
  node_type: memory
  type: reference
  originSessionId: b46575b6-a69d-42ab-b941-0ccd520d2745
  modified: 2026-11-03T12:26:26.892Z
---

X3 酒馆做菜的链路是：**资源建筑产素材 → 蓝图制造出菜 → 交套餐订单换金币**。**金币是产出，不是做菜的消耗。**

- **做菜**：`Blueprints__Blueprints.tsv`（菜品就是蓝图 ID，如 10001 小麦啤酒）+ `server/GameServer.Hotfix/PlayerMeta/ManufactureMeta.cs`。消耗素材 `Item_3001~3010`（小麦/香草/肉/水果/坚果/香料/油/糖/精粹/秘药），代码里没有「缺素材用金币补」的逻辑。
- **素材来源**：每种素材对应一座资源建筑（`Building.资源ID`：麦田 3001 … 调和实验室 3010）。2026-10-26~11-01 一周实测：`res_auto_growth` 91%、宝箱 5.6%、`fast_buy` 2.6%（花钻石 Item_1002 = 代码里的 `ResID.GEM`，见 `StorageMeta.FastBuy.cs`）、`init_res` 0.7%。
- **金币出口**：`MealOrder/MealOrderMeta.cs` 套餐订单，金币 = Σ菜品单价 × 数量 × 餐盘倍率（`MealPlate.GoldCoeff`）+ `MealSet.RewardID`，打点 reason=`meal_order_sell`。表是 MealOrder/MealSet/MealPlate/MealCollect 四张。
- 数仓查法：v1090，asset_id 要带 `Item_` 前缀。
- 和 P2 节日宴会的对照见 `KB\产出-数据分析\P2_节日宴会_代码流程与数据_20261103\` §五。[[reference_p2_gs_repo]]
- 竞品做菜参考（WOS 感恩节 / 三周年 Dawn Feast、Kingshot 特选菜、SoS Chief Chef，含视频链接和能借鉴的点）= `KB\产出-数据分析\P2_节日宴会_代码流程与数据_20261103\竞品做菜玩法参考_20261103.md`。☠P2 联盟宴会就是照着 WOS 感恩节宴会做的
