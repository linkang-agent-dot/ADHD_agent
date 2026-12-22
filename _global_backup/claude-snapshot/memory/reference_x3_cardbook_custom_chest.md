---
name: reference_x3_cardbook_custom_chest
description: X3 集卡册「自选收藏品宝箱」(UICardOptional) 的选卡/兑换逻辑、配置和已知问题（11-13 线上客诉排查）
metadata:
  node_type: memory
  type: reference
  originSessionId: d4fa0529-250b-4796-af36-a5a1e1935e24
  modified: 2026-11-13T10:42:28.743Z
---

- 代码：`client/Assets/Scripts/UI/CardBook/CardOptional/`（UICardOptional / CardOptional_Item / CardOptional_CardItem / UICardOptionalPop）+ `CardBook/LCardOptionalMgr.cs`；常驻卡册和节日卡册用同一套代码。
- 配置：`CustomCard__CustomCard.tsv`。2330001 = 道具 230006 → 卡册 1081001（常驻）；2330002 = 道具 230014 → 卡册 1081002（节日「金秋黑金」），持续 24 小时。道具到手自动转成限时自选（ShopCardGalleryMeta.LimitTimeItems）。
- 规则：
  - Confirm 置灰只看「有没有选中任何卡」。
  - `SelectCard` 在「已选 + 本次 > GetLeftCardCount(当前宝箱配置)」时拒绝选中，并飘 `LC_EVENT_custom_card_not_enough`；剩余次数在卡册未激活（`CardMgr.GetCardBookActive` = Meta.CardBooks ∪ UnlockBooks 含该册）时为 0。
  - 客户端**不按卡组或稀有度排除**；「只显示未拥有」只控制显隐。
- ☠ 已知问题：`ReqUseLimitedTimeItem` 下单用的是 `m_Items[0].cfgID`（最早到期的那个宝箱），不是当前打开的宝箱。同时持有两本卡册的自选宝箱时会错配。
- 11-13 线上客诉（玩家 2439630@2550，截图里选择圈是空的、Confirm 灰）**结案 = 玩家没懂怎么选**（用户定）：每张卡只有左上角 55×55 的小圆圈能点，点卡图（`MiniGameCard/Card/TFWImage`）没有任何反应。客服口径：点小圆圈选中 → Confirm 变亮 → 兑换，24 小时内有效。可选改进（未排）：整张卡可点。
- 同一玩家「节日卡收集太快」查实是正常途径：黑五珍宝集市 101357 卖节日卡宝箱，蓝 230012（行 135714，5 勋章，限 30）、紫 230013（行 135715，20 勋章，限 10），他用福箱产出的勋章买满了 40 个。查玩家资产：`ods_user_asset` 里卡是 `Card_<id>`、道具是 `Item_<id>`；Trino 的 LIKE 不支持 `[0-9]` 字符类，要用 BETWEEN。
- 测试造数据：`x3_gm.py --sid 3080 "!gm @32660 additem 230014 1 0"`；打开窗口 `WndMgr.Show<UI.UICardOptional>(new UI.UICardOptionalPopData{CardOptionalID=2330002})`。
- **开卡机制**（11-13 核实，配置与数据吻合）：
  - 节日卡宝箱的奖励类型是 6 = `REWARD_ITEM_TYPE_CARD_BY_QUALITY`（ExtParams1 = 品质，ExtParams2 = 指定卡册）。蓝 230012（奖励组 826150）抽 1 张 3 星；紫 230013（826151）抽 1 张 4 星 + 随机槽 826147（80% 3 星 / 20% 4 星）。**5、6 星（9 张）宝箱开不出来**，只能走自选等其他途径。
  - 抽卡 `CardGallaryIndex.RandCardByQuality`：同品质洗牌不重复，耗尽重洗；☠ 牌堆是全服共用一份（`CardGallaryIndex.Instance`），不是每个玩家一份，个人连抽不重复只在没人同时开箱时才近似成立。
  - 节日卡册 1081002：54 张 = 3 星 32 / 4 星 13 / 5 星 6 / 6 星 3。
- 自选宝箱有效期：CustomCard.Duration = 86400000（24 小时），从拿到起算，常驻和节日相同（节日是照常驻抄的）；到期作废、Rewards=0 不补偿，只发 ExpireMailId 邮件。改时长 = 纯配置 + 服务端热加载，只影响之后新拿到的宝箱。
- **11-13 已提修复**（master !5571 / df !5572，待合）：①卡图也能点选（CardOptional_CardItem 给 TFWImage 挂 Click 切换 CheckBox）；②服务端 `ShopCardGalleryMeta.LimitTimeItem`：卡册截止时间（`Data.unlockBooks`）为正时，自选宝箱有效期 = 卡册截止时间（= OpenReq 活动实例的 EndTime，节日册 = 106911）。已持有的在登录时或原定时器到点时延长；常驻册 -1 仍按 24 小时。热更前已作废的找不回。
- ☠ 用 Git Bash 执行 `git sparse-checkout add /server/` 时，路径会被改写成 `C:/Program Files/Git/server/`，结果什么都没检出。要加 `MSYS_NO_PATHCONV=1`，或者用 sed 修 `info/sparse-checkout` 再 reapply。新 worktree 编服务端还要先 `dotnet build server/Tools/RoslynAnalyzer`，否则报 CS0006 找不到 RoslynAnalyzer.dll。
- X3 服务端玩家 Meta 落库不靠 MarkXxxDirty：`EntityMetaBase.Data` 的 getter 每次访问都会 mVersion++，存盘时比对序列化 hash，内容变了就写库。`MarkXxxDirty` 只是下行 Ntf 的开关。AI 审查报「改了 Data 没 Mark 不落库」多半是误报（!5572 note 894514 回过证据）。

- **11-16 黑五快速集齐实证（2234406 momo@2430）**：10:10:53首得、10:13:41集齐54件，蓝35/紫16/橙5/红3共59箱→91张；橙箱6张五星全不同、红箱3张六星全不同。不是旧包串池：现master普通230000～005显式指定1081001，自选230006也属旧册。59箱来源=普通钻石店5+权益钻石店8+权益每日全购46，实际同日双店可买；标价TOKEN $19.99证+$2.99全购，另19440钻。历史10-30模型用同品质IID，不能解释低并发连续开箱的共享洗牌袋；原模型同59箱期望44.15件，全齐概率4.2366e-7，仅模型值，不是线上发生率。逐事件、重复、来源、精确期望复算唯一入口=`C:\ADHD_agent\KB\产出-数据分析\X3_玩家2234406_集卡核查_20261116\README.md`。先查水位：本案数仓09:59未收10点行为；prod user_asset的Loki流没有serverid标签，要以原行`|2430|`与`|2234406|`过滤，UTC原时刻+8后与app事件ID对账。

- **11-16 11:18全服完成者核查（补充单例，禁止外推momo为全部玩家）**：1582获卡人中10人54/54（9领奖，1800625未领奖），61相关SKU买家10完成；695箱/1030卡/529重复，8人自选补新，4人0红箱毕业，30种人级六星有17张来自自选、13张随机。五星随机重复19/71、六星8/21，不能说全体高星零重复。5完成者买49.99皮肤2081007（5橙+1自选），两版旧模拟都没纳入。10-28 v4本就即时自选且重付费D1/D2/D3毕业1.5%/78.2%/98.05%；10-30验收版才留自选到D21，不能混称。两版IID、勋章40箱均摊7天、整期3红在每日循环仅买1，均会低估早期真实可得量/改变节奏。总体“超预期几人”需同投入人群模型，不能拿61乘98%。完整名单/来源/重复/原模型差异唯一入口=`C:\ADHD_agent\KB\产出-数据分析\X3_黑五集卡册_集齐玩家核查_20261116\README.md`。
- **11-16 修复**：节日册（unlockBooks 值>0）开卡改为同星独立抽（`DropCardByQuality`，df !5629 / master !5630），常驻册仍走洗牌袋；自选可选任何星级（服务端只校验卡册），影响量见 `KB\产出-数值设计\X3_节日集卡册搬运\集齐过快修复_20261116\README.md`。
