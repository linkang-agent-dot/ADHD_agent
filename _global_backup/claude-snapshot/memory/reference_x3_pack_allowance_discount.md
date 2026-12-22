---
name: reference_x3_pack_allowance_discount
description: X3 礼包折扣券（Pack.Allowance→PackAllowance）的硬约束：折后价必须是现有 PackPrice 档；持券会自动用在第一笔；连锁可用
metadata:
  node_type: memory
  type: reference
  originSessionId: d4fa0529-250b-4796-af36-a5a1e1935e24
  modified: 2026-11-16T13:21:37.029Z
---

X3 的「持券按折后价买礼包」= `Pack.Allowance` → `PackAllowance`（Item=券道具，Price=折后价位 ID）。先例：省省卡 130196~199（券 1277）、月卡 30001（券 999998）。11-13 摸底月卡折扣券时核实（df da6b7c62183）。

- ☠ **折后价只能是 `Pack__PackPrice` 里已有的档位**（对应商店 SKU）：0.99/1.99/2.99/3.99/4.99/7.99/9.99/12.99/14.99/17.99/19.99/29.99/39.99/49.99/59.99/99.99。$4.49、$8.49 这类价格不存在；要用得先在 Google 和 Apple 后台新建商品，再接 IAP，是外部依赖。定折扣阶梯前先查这张表。
- ✅ **11-16 核 df e0d171c3534：服务端已支持「不用券」**——自动用券只是客户端行为；服务端按客户端逐单传的 `BuyGiftExtraInfo.useDiscount`（gift.proto:160）判定：false 时 CheckCanBuyGift 不查券（GiftMeta.cs:1781）、期望价=原价（:2159 / GetExpectedPackPrice :2294）、发货不扣券（:2955，超限补发 :3130），DeliveryModule.cs:253 按原价绑定。⇒ 加「使用折扣券」复选框只改客户端（UIBtnPurchase:309-316 改成读勾选状态），服务端零改动。下面这条描述的是客户端现状：
- ☠ **持券会自动用在第一笔购买上**（客户端现状，见上条）：`UIBtnPurchase.Refresh` 只要 CheckCanUseDiscount 通过，就把 `useDiscount` 置成 true，没有「不用券」的选项。一张券会被玩家第一笔买的、能用券的礼包吃掉（连锁通常是最便宜的首档）。想引导玩家往高档用，要么加客户端选择，要么只给高档填 Allowance。
- 连锁礼包可用：客户端 `ShowChainPack` 按子档检查券；服务端 OnBuyGiftReq/ApplyBuyGift 用 subChainPackID 当 cfgID 校验券和取价（GiftMeta.cs `GetExpectedPackPrice`），链推进、免费档、限购与原价共用。线上还没真机跑过「连锁 + Allowance」。
- 自己拼购买请求、不带券标记、会按原价买的界面：UIMultiTierPack / UIMemoryCardTierPack / UIMemoryPhotoWallPack / UIActvPreorderPack / UIChoiceGiftPack，以及 UICombinationPack 的「一键全购」。
- 券没有绝对过期时间：照省省券，靠宿主活动的 ItemRecycle 在结束时回收，每个领券窗口要挂一个宿主活动、提 iGame 单。
- 发券载体：特权 type2 专属商店（先例 Privilege 102/107/120）；商店必须单独建组；入口在 UIPrivilege 和 UIShopBubble。
- 案例：KB `产出-数值设计\X3_月卡会员化_券载体_20261113\d1_第三周月卡折扣券_摸底_20261113.md`。

## 11-13 追加：「两个礼包 + 互斥」的落点
- 互斥三类按什么记账：
  - 连锁按子档（subChainPackID）记次数和链进度；
  - 许愿池按活动礼包实例记（giftId = 活动 ID，限购 3、wishCount，钩子 `WishingPoolBuyGiftForDraw`）；
  - 存钱罐按 PackID 匹配 ActvVoyage.PiggyBankPackID1/2/3，记 `piggyBankLastBuyTime`，这就是每日一次的限购；目前只在发货时写，下单不校验。
- 双倍券 CouponPack（GiftMeta.CouponPack.cs）写死了券包 ID 3740001~019 和券 3740000，只支持活动窗口型礼包、奖励只能是道具，不能直接复用给连锁、许愿池、存钱罐。
- 「按 R 级显示」现成机制：PayMeta.GetGiftCouponRLevel（服务端从 BI 拉 R 级 0~4）+ ActvGiftCouponRDefault。
- 客户端 `client/Assets/Scripts`（含 CfgProtos）属于 HybridCLR 热更程序集 GameMainLogic → 新表或新配置字段客户端发 DLC 即可；服务端配置结构变了要部署重启。
- ☠「每日豪礼」901 任务按单笔 ≥$4.99（PackPrice 105）判定，$4.99 折到 $3.99 的单不算每日充值。
- 「月卡在期才能买」：30001 的权益 103/104/108/109 时长类型 2、30 天，跟卡走；`PrivilegeMeta.CheckPrivilege(groupId)` 判的是此刻在期（客户端同名）⇒ 门槛用 CheckPrivilege(103)，不用新建权益。Pack.Prepack 判的是「曾经买过」，不是在期。特权专属商店 ShopItemCfg 只有资源 / 道具扣费，接不了现金 IAP，卖不了真金礼包。
- 新建价位（如 $34.99）链路：客户端商品 ID 直接取 PackPrice.Key（安卓）/ IOSKey（iOS）（`M.Client.GetProductId`），所以商店必须有同名商品；回调走 TGS pay2 商品 / 商品组。金砖模式礼包价 = PackPrice.Dollar（1 美分 = 1 金砖），不用另建网页商品。流程：Google 建商品（当天）+ Apple 建 IAP 提审（1~3 天，节假日慢，12 月下旬停审）+ TGS 登记 + PackPrice 加行 + 三端真机付款 ≈ 1 周。Key 是占位风格 `com.gamename.…`，真实商品 ID 命名规则未核。

## 11-16 追加：折扣价在界面上长什么样（画效果图 / 做界面照这个）
- `UIBtnPurchase.prefab` 自带 `Allowance` 节点：按钮里上面是 originalprice（25 号字）+ 红色划线 line，下面是 Price（40 号字）；按钮上方一行 AllowanceTip（25 号字），文案 key `Text_Pack_Allowance_UI_Tips`=「拥有{券名},可{X}折购买{礼包名}」，三个参数都是黄色 #F6F155。券角标用 GiftCouponMark：按钮右下，anchor (1,0)，偏移 (-10,5)。
- 现役「xx% OFF」券图（秘宝拍卖行 icon_global_Voucher_gold/silver 1/2/3/5/7/9）把折扣印死在图上，对不上 25%/35% 档；月卡折扣券效果图先借黑五省省券图 `icon_global_bf_coupon`。效果图 v1：KB `产出-数值设计\X3_月卡会员化_券载体_20261113\效果图_v1_20261116\`。

## 11-17 实机补（!5700 节日折扣券）
- ☠ **连锁界面 UIChainPack.ChainItem 直接读 `packCfg.Tag`，不走 `UIHelper.SetPackBasic` 的 Allowance 角标替换** ⇒ 持券时罗盘连锁仍显示 700%，还压住按钮上方提示行；!5700 在 ChainItem 里补了替换（只对节日券 1278，售罄档不挂）。别的自绘礼包界面同理，挂 Allowance 前先看它读不读 SetPackBasic。
- 本地验连锁购买：先领前置免费档，否则点购买只弹「需要购买前置礼包」、不发请求（像购买坏了，其实是链顺序）。金砖模式 = `PayMeta.RequestSwitchShopMode(2)`，验完切回 1。
- 共享主仓 ProtoGen 有别人在途时按 ID 拼行：`KB\方法论\tools\x3_table_bytes_splice.py`。

## 11-17 领券页换皮补
- 领券类任务页的「进度/目标」数字隐藏在 `ActvTaskTemplate.ShowScore`：原来只写死 103740，!5727 改成 cfgID 列表 `sHideProgressActvCfgIds`，新领券页往列表加 ID（累计充值按 0.1 美元计，$5 显示 0/50 会误读）。
- 双倍券的入口和页签用的是 256 方形道具式图标 `GiftCoupon_x2_sq`，折扣券照做，用券图标 B（`DK_icon_global_festival_coupon`）。
- ☠ 并排对比时，标杆页截图要在文件名和图上标清楚「标杆 103740」。这次 leader 把双倍券标杆截图当成折扣券页转给了用户，用户以为整页没换皮。
- ☠ 分页图集工具在共享主仓（落后 df）跑出的分页结果不能整份搬：只取「新 sprite 进哪页」，照抄到 df 版本的页里，最终要在 df 状态下重跑定案。工具是异步的，菜单返回 True 后要等 `__AtlasPagingStaging_*` 目录消失，日志出现「[AtlasPaging] 已持久化并验证」才算跑完。
- 去掉 banner 里多余的小元素（11-17 实测）：GRFal `image_erase` 补出来的地方会留一块偏暗、没有光点的圆斑，原尺寸能看出来。改用本地克隆修补：从目标正上方或正下方的同一片背景取样，羽化 16px 贴过去。上下取样能让离主体的远近不变，光点疏密就和周围一致。
- 实机领券页背景的映射：540×500 的图按宽度放大约 2 倍，顶部约 20px 压在标题栏下面，任务列表从屏幕 y=708 开始盖住图，所以玩家只能看到图的上方约 70%。做合成示意前先用模板匹配量一下，别按 y=110 直接贴。


## 11-17 二期（两种券 + 活动期间用券返券，!5764）实机坑
- ☠ `TaskDataHandler.Get/Add/SetTriggerData(OneParameterKey<T>, param)` 内部会把 param 转成 Int32，所以活动实例 ID（雪花 long）不能当参数，会溢出抛异常。返券当时是在扣券之后抛的，整笔购买失败。修法：参数用活动 cfgID，值里另存实例 ID，换实例时清零；返券整段加 try/catch。
- 勾选框、OFF 角标、持券不用二次确认只认 `UIBtnPurchase.sCouponToggleItems`。新增券道具必须加进这个集合，不然会回落成老的 Allowance 提示（「拥有X,可7.5折购买」）加 ROI 角标。
- ActvOnline 加 ServerOnly 列：GenProto 的 CActvOnlineCfg 排序字典要追加新列名，保证 AffixInfos=59、ExpiredItemReplace=60 不挪号。CfgProto 编在 GameServer 主程序里，本地服要重编主程序和 Hotfix 再重启，热重载不够。运行时 Hotfix 从 `server/Resource/Hotfix/Debug` 加载。
- 本地实机买礼包：`GMAddInnerCurrency`（参数 ×100，负数无效、扣不回）加上 PayMeta.RequestSwitchShopMode(2) 切金砖模式，再点礼包按钮，走的就是真实的 BuyGiftReq → HandleGiftReward。金砖购买会顶累充，自动弹出「累计充值」面板，挡住连锁礼包窗口（窗口在但 Canvas 被禁用）。录屏和截图前要先关掉活动中心。
- 连锁礼包是严格逐档买的：免费档没领时，点付费档会提示「需要购买前置礼包」。
- 活动用 GM 开、按分钟时长，到期会自然结束，ItemRecycle 真正生效（reason `item_op_activity_close_item_recycle|<cfg>`，另发回收补偿邮件）。用 GMForceRemove 删实例不会走回收。

## 11-18 黑五包装（!5795）补
- ☠ 新价位 PackPrice / WebPrice 117（$34.99）、118（$74.99）**当时只合进了 dev（687ec167d34），df / qa / master 都没有**。节日分支要用就按行搬（row_sync），别以为「运营说已加」就是所有分支都有。
- iOS 规避：Apple 提审没过的价位，iOS 用券会付不了，界面却回落显示 PackPrice.Dollar。做法是 `GiftUtils.GetDiscountCfgId` 在 `UNITY_IPHONE && !UNITY_EDITOR` 下把 `IosPendingDiscountPriceIds`（117 / 118）当作没挂券。客户端所有 Allowance 读取都要走 GiftUtils，不能直接读 `CPack.Allowance`。Apple 审过后清空集合，发 DLC 即可。
- CouponRebate 的上限填 ≤ 0 或空 = 不返券（服务端和客户端都要求 > 0）。想「不限次」只能填大数。
- 返券加上每天刷新的连锁限购，敞口按「挂券档限购 × 天数」算；高级券挂到 $99.99（限购 5）后，上限 10 的最坏情况约 $277 / 人 / 期。

- ☠11-23 双倍券(券包 Prepare/预约)：服务端 reserved 预约**无 TTL、不归档**，只有结算或有效取消才释放；客户端任何「Prepare 成功后用户中途退出」的 UI 路径都必须发取消预约，否则锁券(其他券包报 1010064)。官方 4078 修复的支付方式浮窗关闭路径漏了(GPT 证据 CodexDispatch\reports\gpt_review\4078_official_master.md)。
- 11-23 双倍券「没翻倍」大R退款口径(用户拍板 AI-45301 / 2803199)：真钱退款是平台的事，游戏内「退」=邮件返还金砖+双倍券，并按**当前余额封顶**扣回该单奖励(不扣成欠账)，相当于撤销交易、不开「闹就白送」先例；执行前 dry-run 交 leader，回复客服时同时解释「显示数即翻倍后数」并为 SYSTEM 误答致歉。记录 `KB\_自动流水\客服单\双倍券数量争议_2803199_20261123\`。
- 更正(用户 11-23 21:3x)：双倍券争议退款的扣回要**全额扣、余额不够就扣成负数/挂欠账**(不按余额封顶)，覆盖 F:debt_recycle_cap_by_balance——那条只管事故多发回收，玩家主动要求撤销交易时全额撤。
- 撤销交易扣回的机制坑(11-23 查实)：现役 GM `reduceitems`(GMReduceItems) 每项 `Math.Min(num, 当前持有)`，**扣不成负数、不写 DebtRecycle 欠账**；Item_2022 VIP 点数道具发放瞬间就被自动 use_item 掉(库存 0，已转 VIP 积分)，道具层面扣不回。要真负数只能 DebtRecycle(无 Arg2 封顶)+热更，或另找扣 VIP 积分的 GM。prod 单人 GM 载荷样例见 `KB\_自动流水\客服单\双倍券数量争议_2803199_20261123\执行单\gm_payload.json`。
- ☠11-24 GPT 阻断(!6108/!6109)：客户端「Prepare 后退出就发取消预约」不能只凭本地状态——Prepare 后 20 秒内冷启动会丢静态锁，复用在途 token 再关窗会误取消，导致已付款晚到订单因券被他包占用而无法发货。⇒ 释放预约必须由**服务端**判定该预约无在途/已付款订单；客户端状态缺失时不发取消。超 20 秒未付关窗的残留锁券需服务端释放策略。

## 11-24 全面排查(对照双倍券事故)
- 入口=`KB\_自动流水\BUG排查\20261124_折扣券类双倍券BUG排查\README.md`。☠折扣券无券预占：已付款单到账时券没了(并发/金砖不足转现金先释放占用/期末回收后到账)→拒发货转人工、客户端仍报成功；团购计分期内该单每5秒重试无告警。☠现金到账不校验价位绑定(DeliveryModule 拒绝被注释)，累充取客户端 realPackPrice→可虚报刷积分(全礼包)。1278/1279 11-24 前线上未开。
- 11-24 P1 速修已做：!6177(master)/!6178(dev)/!6179(df) Draft 待用户定合并（Hotfix+DLC）；缺券已付款单改照发+告警、金砖不足弹窗按按钮当前用券状态下单。实机证据=`KB\产出-验证报告\X3_折扣券P1速修_20261124\README.md`。☠实机发现金砖不足弹窗里「使用折扣券」勾选行不显示（未修）。☠服务端 telnet 26080 加载后的 Hotfix MVID≠文件 MVID，验「跑的是不是新代码」用 IL ldstr 指纹(fpcheck.cs)。☠cp -p 还原源码后 dotnet build 会判 up-to-date，要 --no-incremental 重编把 bin 输出也还原。

## 11-26 线上实查：「黑五折扣 103745 领券页无可用礼包」= 客户端 BUG（非排期问题）
- ☠ `ActvCouponPacks.FindChainPack`（commit `4e6d24a46ad` 引入）在非平行链上碰到任何无券且未领/未买的档直接 `break` 返回 0。但大富翁 102817（链 463）和老虎机 103791（链 3791）首档都是每日重置的免费档（207101 / 3791100），挖孔 108502（链 859）前 5 档是免费+$0.99+$2.99；且 `UIChainPack.cs:126` 对免费档（`UseGem=true`）本就不截断后一档显示。结果每天 08:00 重置后，没先去大富翁领免费档、没买挖孔前两档、没攒满 10 步存钱罐的玩家打开 103745 看到 0 个可用券礼包（线上 103745/102817/108502 三者 82/82 服排期全重合，直接进大富翁/挖孔购买正常）。
- 修复已提 MR（方案 A，去掉 `FindChainPack` 提前 `break`，纯客户端 DLC）：`!6237`(master) / `!6238`(dev) / `!6239`(df)。

## 11-30 券挂载 SKU 选包规律（黑五两券逐包回归，`KB\产出-数据分析\X3_黑五_W2四项回归汇总_20261130\券SKU调整空间_20261130.md`）
- ☠领券页（`ActvCouponPacks.cs`）只列**链式礼包 + 大富翁存钱罐**：每日特惠/周卡/储蓄罐等非链包改 Pack.Allowance 也进不了领券页，要改客户端或走双倍券专区新包。
- 选包看「原包有被压着的需求」（原包平时卖得少、券期倍数高），不看销量：治疗$1.99卖650单但×1.4，传奇信物×12~18净增最高。单数少≠该撤（美酒高档/海妖净增为正，送的不计成本）；只撤净增≈0的（地牢药水）。
