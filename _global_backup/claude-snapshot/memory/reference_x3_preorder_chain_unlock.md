---
name: reference_x3_preorder_chain_unlock
description: "X3预购连锁礼包(ActvType88/ChainPack mode9)各档解锁时间=活动开始+N小时,挪开始日期时领取日跟着平移"
metadata:
  node_type: memory
  type: reference
  originSessionId: 76fa2989-3b29-4981-b45d-65ceeef57159
  modified: 2026-10-15T09:03:58.719Z
---

X3 预购连锁礼包（ActvOnline ActvType=88，挂 ChainPack，万圣=AO 106910 → 链 860）：
- 每档什么时候能领/能买 = **链实例开始时间（=活动开始时间）+ h_i 小时**。h 配在 `Pack__ChainPack.tsv` 的 CustomParameters：`9|h0|h1|...`（9=预购模式，h_i 对应 PackList 第 i 档；少填的档按 0 小时算）。
- 算法在 `GiftUtils.GetPreorderTierUnlockTime`（client/CSSharedHotfix/Game/Gift/GiftUtils.cs），服务端购买校验和客户端锁态用的是同一个函数。
- ☠ **改开始日期时**：只改 iGame 开始时间，各档领取日会跟着整体平移；想保留原来的日历日，或者把某档对齐到某个玩法段开始那天，就得改 h 值。
- 万圣现值 `9|0|72|168|336`=D0付费/D3钥匙/D7罗盘/D14弹珠。10-15 用户提过把开始日挪到 10-19、改领取时间，交给另一个 agent 处理，结果以 dev_festival 上 860 行为准。

## 2026-10-19 万圣预购 106910 漏提教训
- W1 批量提单时把 106910 写进脚本 `NEVER` 集合并备注「另一 agent 负责，下周一另上」⇒ 无人认领，开日当晚才发现，补提单 15239（开始时间保留已过的 10-19 00:00 UTC，保证 +72/168/288h 免费档日期不变）。
- ☠**批量提单里排除的条目必须落成带日期的待办**（写进排期文档「部署记录」+ MEMORY 待办），别只写「另一 agent 负责」。
- 累充核法：ChainPack 860 的付费档 19400 → 按表头名取 ActvOnline `RechargePointPackWhitelist`，对同节日全部累充行求并集判（见 [[reference_x3_recharge_isolation]]）。
- ⏳ 2640~2750 十二服 10-22 周年结束后随第二周补提 106910。

## 2026-10-22 数仓实测更正
- 现值是 `9|0|72|168|288`（!3741 把弹珠档 336→288，=D0/D3/D7/D12），上文「336」作废。
- 15239 实际 **10-19 21:15 北京放行**（实例 startTime 仍是 08:00）⇒ 免费档比放行时刻早 13h 解锁（D3 = 放行后 58.7h）。放行后跑在 82 服（W1 102 服中 20 服 10-19 中午合服）。
- 免费档也走 OnBuyGiftReq，有顺序门：必须先买 19400 才能领；数仓领取 = `ods_user_asset reason_id='buy_gift' reason_sub_id=19403/19401/19402`。
- 首期回归 = `KB\产出-数据分析\X3_万圣节_预购连锁_20261022\README.md`（21 买家 $2.1k，超R 12.5%，偏分流福箱，未验证）。

## 预购档发的活动道具过期了怎么办 = ActvOnline.ExpiredItemReplace（2026-10-26 黑五 106911，分支 feature/bf-preorder-expired-replace-20261026 @10daaed8720+c5e755aa470，未开 MR）
- 列：ActvOnline 表尾 `ExpiredItemReplace`（cs, int[]，`道具ID,除数,RewardID` 三元组可多组），挂在 ChainPackID 指向礼包链的活动行。106911=`1242,4,15921908`（Reward 组 15921908=行16121019 罗盘1057×1；4钥匙=1罗盘向下取整，125→31、60→15）。
- 服务端：`GiftMeta.AddGiftReward` 通用 Content 分支先调 `TryEndowPackContentWithExpiredItemReplace`（GiftMeta.ExpiredItemReplace.cs）；判过期=`ActivityMeta.HasRunningActivityRecyclingItem`（玩家身上无 `!actvFinish && endTime>now` 且 ItemRecycle 含该道具的实例）。命中才接管，结果写回 endowItemDatas ⇒ 弹窗/邮件/离线补弹都是替换后的；未命中走原路径。BuyAll 路径(2577行)未挂。
- ✅tag：GenProto.py 给 CActvOnlineCfg 钉序 ⇒ AffixInfos 仍=59，ExpiredItemReplace=60（proto 相对 df11 仅 +1 行，纯新增，新旧 bytes/代码交错安全：老代码跳过 60，新代码读老 bytes 新列为空=不替换）。CfgProtos 仍在服务端主程序 ⇒ 服务端要部署重启；客户端要 DLC（UI 代码）。MR !4406 @465dc4d23ef（10-26 两次合 df11，tsv3way+逐列核对）。
- 双端同口径：判定/替换纯函数在 `CSShared/Common/Utils/ActivityUtils.ExpiredItemReplace.cs`（不改原对象——客户端预览奖励是全局缓存）；服务端 GiftMeta 调它发奖，客户端 `UIActvPreorderPack` 未领档展示走它（已领档保持原配置）。其余入口(OpenChainPack/弹脸/UIBtnGift/获取途径)都只跳转该页，不渲染奖励。
- ☠离线编译基线是主仓工作区，主仓分支缺的文件（如钓鱼玩法）会让整文件替换报假新增 ⇒ 用「主仓版+我的增量」测试副本。

## ☠ 后补批次服 = 从头跑，不是中途接入（2026-10-26 万圣第二批 16 服，用户纠正）
- 新批服（周年刚结束的 / 刚满 D35 的）**整套节日平移、D0=批次开始日**，预购也从该批的「D3」起算；别拿主批窗口裁剪接进去（我 10-26 这么提了 18 张单，全部 recall）。先例=周年第二轮 S12 整套 W1~W4 平移。
- **压缩版排法（10-27 用户定案，万圣第二批 15359~15382 为范本）**：与主批同日结束 ⇒ 砍玩法段（不上猜酒杯）而不是砍天数；大富翁每期 ≥5 天（拼图登录 1~5 天），放不下就砍期数，被砍期的阶梯礼包照上；签到本身 7 天 ⇒ 只上一期开满 7 天；阶段长度写死在配置里的（最佳酒馆 7 阶段=10 天）放不下就不上；预购按 `结束 − max(h)` 反推开始日，回拨几天即可。
- 平移时仍要核：`开始 + max(h) ≤ 结束`；同一 cfg 在节日内用两次（如许愿池 105016 段1/段3）而中途改过奖池的，后批会吃到改后的版本。

## 2026-11-11 黑五预购 876 数值横比万圣 860
- D0/D3/D7 与万圣同构同量；第三档 D17(408h) 老虎机币 3791001×75≈$15（5个/$），万圣 D12 弹珠1214×60≈$30（2个/$）⇒ 黑五免费档合计约 $76 vs 万圣 $91。用户11-11定 75→150（奖励组 379803 行98503660）⇒ MR !5429 已合df（3c85f25acd8，AI审查无问题）。旧第三档组 15921906（钥匙×60）已无人引用。
