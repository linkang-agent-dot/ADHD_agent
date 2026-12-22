# X3 节日折扣券（1278/1279）口径 + 线上数据体检 · 2026-11-24

受众关心：折扣券上线前，有没有双倍券那样的「统计漏计 / 积分口径错 / 扣券与成交对不上」坑；已经线上跑过的同机制有没有出过账务问题。

数据截至：北京时间 2026-11-24 20:00（`sql/q00_watermark.json`：ods_user_asset 19:59:59、ods_user_order 19:59:54）。代码与配置：`origin/master` 5268732f0b8（11-24 19:56）、`origin/dev_festival` df5ca9e5ede（11-24 20:07），只用 `git show`/`git grep` 只读。全程没有改代码、配置、玩家数据或工单。

**一句话结论：1278/1279 线上还没开过（0 条流水），所以本轮没有它们自己的线上账可对。** 同一套 Pack.Allowance 折扣路径已经在线上跑过两种券：1277 黑五省省券（11-18～23）和 999998 月卡半价券（11-16 起）。用这两种券做代理体检：1277 那期 289 次扣券对应 289 笔折后价成交，逐条对上，发货全量，回收配平；999998 有 **8 笔「付了折后价但没扣券」**，是 11-16 的已知 BUG，当晚 ae9bf21 已修复，之后 0 笔。口径方面，用券单的 BI 收入、日报和 900/902 都按**实付折后价**计，不会虚高；22 个可用券的礼包都在 100652 白名单和日报 BF_OVERRIDE 里，不会漏计。双倍券「SKU 不在白名单」那类坑，这次天然不会出现，因为折扣券沿用原礼包 ID。

## 问题表

| 编号 | 风险 | 一句话 | 证据 | 建议 |
|---|---|---|---|---|
| D1 | P1（已修，需留痕） | 999998 月卡半价券：11-16 18:56～19:51 有 8 笔 30001 按 $4.99 成交但**没扣券**，其中 1 人（1838742/服2050）11-18 又用这张券买了一次半价；另 7 人的券当时没被扣。这 8 单的 900 积分按原价 $9.99 计（代码注释） | `sql/a01_pair_result.json` discount_price_orders_without_coupon=8；Loki 同 8 单 `NotifyDelivery underpaid … paidPriceId=105 expectedPriceId=107`（`sql/l01_loki_discount.json`）；修复提交 ae9bf21789c 11-16 20:05「弹支付方式窗时折扣券标记被按钮刷新改写，半价购买不扣券」 | 损失约 1 张半价券（≈$5），不建议追扣。1278/1279 同样走这条路径，上线后照 a01 逐单配对一次 |
| D2 | P2 | 旧客户端「支付方式窗改写 useDiscount」至今还在触发：服务端 `RestoreLostDiscountFlag` 补标记 45 次（北京时间 11-16 21:27～11-22 03:00，全部是 30001）。补救有前提：发货时玩家**还持有该券**。不持券的单不会被补标，只会报 underpaid 告警，按原价计积分、也不扣券 | Loki `restore lost discount flag` 45 条、`underpaid` 在 11-16 19:51 后 0 条；代码 GiftMeta.cs `RestoreLostDiscountFlag`（只在 `GetItemNum(券)≥1` 时补） | 1278/1279 上线后盯两个 Loki 关键词：`restore lost discount flag` 和 `NotifyDelivery underpaid`（PlayService）。underpaid >0 就逐单查 |
| D3 | P2 | 券没有「预占」：`GetUsedItemCount` 读的 `clientGiftId2ItemID` 在服务端 Hotfix 里**没有任何写入**，恒为 0。玩家只有 1 张券时并行下两笔用券现金单，两笔都能通过校验；先到账的那笔扣券，后到账的那笔在 `HandleGiftReward` 里会因 `discount item … is not enough` 被拒发，变成**付了钱没发货、只能转人工** | `git grep clientGiftId2ItemID origin/master -- server/GameServer.Hotfix` 只有 1 处读取；GiftMeta.cs 3027-3035 缺券直接 return；Loki 11-16～24 `discount item` 0 条，说明代理券期间没发生过 | 先不改。上线后 `discount item` 告警 >0 就查单补发。有返券（CouponRebate）以后，玩家持券更频繁，并行下单的概率比 1277 期高 |
| D4 | P2（口径/体验） | 每日豪礼和拼图、魔海任务里的「购买 1 个 $4.99 及以上礼包」（TaskType 901，参数=105）按实付价位判档。用初级券把 $4.99 包（207104/208503/3791101）买成 $3.99 后，**这类任务不计数**；903 单笔档也只落 $0.99 档（10 分） | TriggerMeta.cs `TriggerRechargePointCount`：901 按 PackPrice 逐档 `Dollar≤实付` 计数；901 任务全表参数都是 105（ActvKvkTask 10 行、ActvPuzzleTask 18 行）；ResolvePaidPriceId 由 8a0929ed70e（11-17 用户定「按实付」）引入 | 这符合用户 11-17 的定案，不是 BUG。但界面显示原价 $4.99 加划线，玩家容易以为能计任务，客诉风险高。建议给初级券说明或公告补一句「用券按折后价计入充值类任务」 |
| D5 | P3 | 1277 回收已执行：活动 11-23 08:00 结束，07:59:59～09:15:59 回收 52 人 119 张，**发放 408 = 使用 289 + 回收 119，配平**。补偿按 Reward 2100（1 钻/张）随合并回收邮件 101111 发放，34/52 人已领到含 1002 的回收邮件；但这封邮件合并了多种道具，单拆不出 1277 那一份 | `sql/q01`（发放、使用、回收按天）、`sql/q06_recycle_comp.json`；ActvOnline 100691 `ItemRecycle=1277,2100`，Reward RewardID=2100 → 钻石 ×1 | 1278/1279 也是 `ItemRecycle=1278,2100,1279,2100`，1 钻/张，补偿近似 0，属于设计取舍。上线后照 q01 复跑配平 |
| D6 | P3 | 返券（CouponRebate=1,10）线上 0 次，因为活动没开。代码上计数键是 ActvOnline.ID，**两种券合计**每人每期上限 10 次，先占次数再发，失败不回滚（宁少发）。返出来的券也在 ItemRecycle 里，期末一起回收 | GiftMeta.CouponRebate.cs；Loki `CouponRebate` 0 条；BI reason=`coupon_rebate`（SysOpReason.ItemOPCouponRebate） | 上线后核：每人 `coupon_rebate` 次数 ≤10（两种券合计）；`coupon_rebate` 次数 ≤ 用券 buy_gift 消耗次数；期末回收后余额为 0 |
| D7 | P3 | 文案和配置不一致：1279 道具描述写「标有 25% 折扣的节日礼包」，但 PackAllowance 108（$49.99→$34.99）的标签是「30% OFF」，Discount=700 | Item 1279 Desc；PackAllowance 108 Tag/Discount | 改描述，比如写成「标有 25%～30% 折扣」，或者不写具体比例 |
| D8 | P3 | 日报 `REV_EXPR` 判 `currency_type = 'usd'`（小写），但数仓里实际是 `USD`，所以 CASE 恒走 `pay_price`。结果不受影响：1224 笔 USD 单 actual_charge 和 pay_price 0 差异 | x3_blackfriday_daily.py:327；`sql/a01_pair_result.json` usd_actual_ne_pay=0 | 不急。下次改脚本时统一成 `sum(pay_price)`（memory 已定的统一写法） |
| D9 | 未核 | 1278/1279 相关的「配置/代码已进线上包」和「iGame 103745 11-26 排期已提」两件事都没核：CouponRebate（ae918b822a6）和 ResolvePaidPriceId（8a0929ed70e）11-17 已合 master，但生产 Hotfix 和 DLC 是否已经包含没查；ae9bf21 已上线，Loki 有 restore 日志可以证明 | 版本与 iGame 未读 | 开活动前按 x3-mr-effect-check 核生产 Hotfix 和 DLC，按 iGame 核 103745/103746 排期 |

## 1. 折扣券开没开过

- **1278/1279：没开过。** `ods_user_asset` 从 09-01 到 11-24 20:00，`Item_1278`/`Item_1279` 发放和消耗都是 **0 行**（`sql/q01_coupon_assets_daily.sql`，结果里只有 1277 和 999998）。dim_asset 里已经有这两个 ID（`sql/q00b_dim_asset.json`：初级折扣券、高级折扣券）。配置上 103745 第 1 期写的是 11-26～28，103746 第 2 期是 12-02～04（ActvOnline 列1 备注；master 和 df 一致）。因此「用了哪些 PackID、折后价」「返券次数」「回收」目前都没有线上数据。
- **可用券礼包和折后价**（Pack.Allowance → PackAllowance → PackPrice；master 和 df 的 Allowance 列完全一致）：

| 券 | Allowance | 原价 → 折后价（PackPrice） | 适用 Pack |
|---|---|---|---|
| 1278 初级 | 105 | $4.99(105) → $3.99(104) | 207104、208503、3791101 |
| 1278 初级 | 106 | $9.99(107) → $7.99(106) | 207106、208504、3791102 |
| 1279 高级 | 107 | $19.99(111) → $14.99(109) | 207108、208505、280002、3791103 |
| 1279 高级 | 108 | $49.99(116) → $34.99(117) | 207110、208506、280004、3791104 |
| 1279 高级 | 109 | $99.99(115) → $74.99(118) | 207112、208507、280005、3791105 |

- 发券：103745/103746 都是「登录领取」（TaskType 321），Reward 3745003 = 1278×1 + 1279×1。原来的「累充 $5 领券」任务 3745102 已按 11-17 用户口令摘掉（ContentID 改为 3745900）。

### 同机制已线上的代理券

| 券 | 首次出现 | 发放 | 使用（buy_gift） | 回收 |
|---|---|---|---|---|
| 1277 黑五省省券（100691，买省省卡 130195 送 4 张） | 11-18 08:14:51 | 102 次 / 408 张（每天的人数和服数见 q01：首日 34 人、28 服） | 289 张 | 11-23 07:59:59～09:15:59，52 人 119 张 |
| 999998 月卡半价券（iGame 发放，7 天） | 11-16 18:34:40 | 按天见 q01（11-16 690 人/106 服……） | 517 张 | 无回收（靠 ItemLife） |

## 2. 账务体检（代理券，照双倍券方法）

窗口：订单 11-16～11-24 20:00；扣券 = ods_user_asset change_type=2 reason=buy_gift；订单 = ods_user_order pay_status=1。配对规则：同服、同 UID、同券对应的 Pack、时间相差 ≤1 秒，一单只配一次。脚本 `sql/a01_pair.py`，结果 `sql/a01_pair_result.json`。

| 检查 | 1277（130196～99） | 999998（30001） |
|---|---|---|
| 扣券次数 vs 折后价成交 | 289 扣券，289 成交（130196 71 / 130197 57 / 130198 80 / 130199 81），**逐条配对，0 未配对，0 一扣多配** | 517 扣券，525 笔 $4.99 成交，517 笔配上 |
| 扣了券但按原价付 | 0 | 0 |
| 付了折后价但没扣券 | 0 | **8 笔（D1）**，全部在 11-16 18:56～19:51，修复后 0 笔 |
| 原价单里下单前还持券的 | 0（原价 19 单：130196 2 / 130198 5 / 130199 12，下单前券余额都是 0，正常原价购买） | 0 |
| 重复订单号 | 0 | 0 |
| 发货完整 | 发货时刻 74/57/85/93，与订单 73/57/85/93 基本一致；资产行 = 订单 × 品类（130196 292=73×4）。0 少发，0 重复（`sql/q07`） | 月卡奖励未逐项核 |
| 回收 | 发放 408 = 使用 289 + 回收 119，期末余额 0 | — |
| 返券 | 未配置（100691 无 CouponRebate） | — |

扣券 ±1 秒外未配上的 52 条全部是 `item_op_activity_close_item_recycle`（期末回收），不算异常。

## 3. 口径：折后价单怎么计

| 口径 | 怎么计 | 证据 |
|---|---|---|
| 通用积分 900 | **按实付价位**的 PackPrice.Points：$3.99=40、$7.99=80、$14.99=150、$34.99=350、$74.99=750 | GiftMeta.cs `ResolvePaidPriceId`（优先 realPackPrice，其次用券的折后价位，最后原价）→ TriggerMeta.cs `TriggerRechargePointCount` 的 `price.Points`；8a0929ed70e（11-17） |
| 节日累充 902 | 同样按实付 Points，并且只对白名单 ContentID 计。22 个可用券礼包**全部在** 100652 黑五累充、100657 黑五挚礼、103911/103912 每日豪礼、100653～100656 航海累充的白名单里 | ActvOnline.RechargePointPackWhitelist（master 实查）；RechargePointWhitelistUtils.ForeachWhitelistContentId |
| DoNotRechargePoints | 只有 10000\|10001，不含任何折扣礼包，**不会重蹈双倍券「通用积分被关」的坑** | ConstConfig__ConstCfg.tsv:342 |
| 901 单笔 ≥$4.99（每日豪礼/拼图/魔海） | 按实付价位逐档计。$3.99 **不计** 105 档；$7.99 及以上都计 | 见 D4；用户原话「$4.99 折到 $3.99 不算」与代码一致 |
| 903 单笔档 | 按实付落最高一档（$3.99→101，$34.99→111，$74.99→116） | TriggerMeta.cs `GetRechargeSingleTierPriceId` |
| 904 活动绑定包购买次数 | 只对 ActivityBoundPacks 收录且 Allowance>0 的包计数。103745/103746 的 ActivityBoundPacks 为空，**折扣券期间用券不额外计 904** | TriggerMeta.cs `TriggerActvBoundPackBuyCount`；ActvOnline 103745/6 |
| BI 收入（ods_user_order） | `pay_price` = **实付折后价**（USD/RUB 都是美元归一价）；TOKEN 的 actual_charge = 实扣金砖（$49.99 → 4999）；USD 的 actual_charge = pay_price | `sql/q02`、q04 实测：130196 用券单 pay_price 49.99（原价 99.99），30001 用券单 4.99；commit 8a0929ed70e 说明「TotalPayMoney/VIP/BI 本来就按实付价位」 |
| 节日日报付费 | 用 ods_user_order 的 pay_price（REV_EXPR）求和，所以**按实付**，不会虚高。礼包范围 = 100652 白名单 ∪ 双倍券 19 包，可用券的 22 包都在 BF_OVERRIDE 里（罗盘连锁 / 存钱罐 / 挖孔 / 老虎机连锁 / 省省卡），**不漏计** | skills/x3-festival-monitor/x3_blackfriday_daily.py:66-79（RECHARGE_ACTV_ID=100652、EXCLUDE_PACKS 不含它们）、88-140（BF_OVERRIDE） |
| 「券带来的增量」 | 日报没有单列，用券单和原价单混在模块里 | 如果要看券效果，可按 ods_user_asset Item_1278/1279 buy_gift 消耗 ±1 秒配对拆分（a01 方法） |

## 4. 其他同类风险与上线后复核清单

- D2、D3、D6 是上线后最该盯的三项。复跑方式：把 `sql/q01`、`q03`～`q05` 里的 asset_id 换成 `Item_1278`、`Item_1279`，iap_id 换成上表 22 个包，窗口换成 11-26 起，再跑 `a01_pair.py`（ITEM2PACK、DISC、ORIG 三张表要换）。Loki 复用 `l01_loki_discount.py`（关键词已包含 CouponRebate、underpaid、restore、discount item）。
- 期中看折后价单是否被记成原价，判据：用券单 pay_price 是否等于折后价；同时看有没有原价单在下单前还持券。
- 1278/1279 是跨两期复用的同一个道具 ID，靠 ItemRecycle 在期末清零。玩家在 103745 结束后一直离线、直到 103746 开期才上线，回收和第 2 期发券的先后顺序本轮**未核**（只影响边缘个例）。
- 客诉：见下节。

## 5. 客诉

- Jira（AI/X3NEW，updated≥11-16，1005 单，`sql/j01_jira_hits.json`）关键词命中 23 单，与本券机制相关的只有 **AI-44573**（服2280/2085526「半价月卡券没到账」）。查流水：该玩家 11-19 15:42 收到 999998，11-23 08:45 用券按 $4.99（RUB）成交并扣券，属于发放时间问题，已到账。AI-44682「每日礼包折扣被遮挡」是每日礼包界面问题，不是这套券。其余命中都是双倍券（4075/4078 等）或误命中。
- AICS：见 `sql/c01_aics_hits.json`（结论补在下方）。

- AICS（11-16 以后创建或更新的 2353 单；只扫玩家与客服消息，多语种关键词；拉取失败 0；命中 21 单，`sql/c01_aics_hits.json`）。逐条归类如下：
  - 与折扣券机制相关的 **2 单，都是 999998「没收到半价券」**。一单是 ...c96ce086（即 AI-44573，后来已到账并已使用）；另一单是 ...c96ce583（俄语，「为什么没给我折扣券」）。两单都属于 iGame 定向发放范围的问题，不是购买或扣券故障。
  - 1277 省省券「买不了 / 没扣券 / 没打折」的客诉：**0 单**。
  - 其余 19 单是双倍券（d25eb09b、d2605f54、d25cbb35、d25cdd38 等，已在双倍券体检里归类）、合服公会股份/订阅代金券（voucher 误命中）、商店刷新、连锁礼包解锁，都与本机制无关。
  - 群聊舆情**未核**。
- 推断：1278/1279 改成「登录全员领」，比 999998 的定向 iGame 发放客诉面小。但 D4（$3.99 不计 $4.99 任务）没有先例，是新的客诉来源。

## 产物

`sql/`：q00～q07 的 SQL 和结果 JSON、`a01_pair.py`（配对脚本）、`l01_loki_discount.py`（Loki，原始 jsonl 在会话临时目录，只留汇总）、`j01_jira_scan.py`、`c01_aics_scan.py`、`common.py`（Datain 执行器，TRINO_HF）。所有数字都能从这些文件复算。
