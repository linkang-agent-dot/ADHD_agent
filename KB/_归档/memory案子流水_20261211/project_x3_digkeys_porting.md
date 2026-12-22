---
name: project-x3-digkeys-porting
description: P2 挖孔(DigKey)搬运到 X3——身份锚点/搬运源裁决/策划案入口/进行中状态，接手先读
metadata: 
  node_type: memory
  type: project
  originSessionId: 0213ed64-c73a-4cb3-b21e-bc2c661dfd3d
  modified: 2026-09-23T02:11:54.744Z
---

# P2 挖孔 → X3 搬运（2026-08-03 启动，进行中）

## ✅（已过时，2026-09-14 订正）原「dev_festival 编译不过：缺 ACHIEVE_PACK_UNLOCK_TYPE_DIG_KEYS_STAGE」
> 09-14 实查：服务端 `GiftMeta.AchievePack.cs` 已改为**复用 UnlockType=3（VOYAGE_LAP 槽位）按通关关卡判**，不再引用 DIG_KEYS_STAGE 常量，配置 AchievePack.UnlockTypeList 填 3 即可；下面这段留作历史，别再去补常量。

## （历史）待修：`dev_festival` 上挖孔分支编译不过（2026-09-10）

    GiftMeta.AchievePack.cs(460,45): error CS0117:
    "ActivityConst" 未包含 "ACHIEVE_PACK_UNLOCK_TYPE_DIG_KEYS_STAGE" 的定义

**根因**：合并提交 `704cfaf66a3「X3NEW-挖孔: 合并 dev_digkeys → dev_festival（agent 解决冲突 41 处，用户已审核）」**漏了这个常量定义**。
- 引用方两处：`server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.AchievePack.cs:460`（真引用）
  + `client/Assets/Scripts/UI/DigKeys/UIDigKeysAchieve.AchvRowItem.cs:45`（只是注释提到）
- 定义方 `client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs` **没有它**
  （`origin/qa` 与 `HEAD` 都没有；该文件只有 `ACHIEVE_PACK_UNLOCK_TYPE_VOYAGE_LAP = 3`）
- 不是 partial 分散：全仓只有一个 `class ActivityConst`

**⚠️ 我做的临时处置（本地、未提交，别当成修好了）**：
补了 `ACHIEVE_PACK_UNLOCK_TYPE_DIG_KEYS_STAGE = 4` 让本地能编译起服，注释里标了「勿提交」。
值 `4` **没有配置依据** —— `Pack__AchievePack.tsv` 的 `UnlockTypeList` 在 `dev_festival`/`qa` 上
只出现 `1|2|3`、**无 4，也没有挖孔相关行** ⇒ 那段 `if (ut == DIG_KEYS_STAGE)` 永不成立
⇒ 本地填几都不影响行为，但**真值必须挖孔那边定，并同步配置的 `UnlockTypeList`**。

**要做两件**：① `ActivityConst` 正式补常量（值由挖孔定）② 配置侧给挖孔的成就礼包组配上
`UnlockTypeList`。在这之前 `dev_festival` **任何人一编译就撞这个错**。

☠ 顺带一条通用教训：**「agent 解决 N 处冲突 + 用户已审核」的合并提交，合完必须真编译一次**
（41 处冲突里漏一个常量定义，diff 审核时很难看出来 —— 它表现为"少了一行 const"，不是冲突标记残留）。
同族见 [[workflow_x3_config_merge_truth]] / [[workflow_x3_client_merge_asset_loss]]。



## ✅ 分工与范围定案（2026-08-04 用户拍板，覆盖评审稿建议）
- **图鉴要搬、范围全量**（D1 推翻评审稿"砍图鉴"建议）。技术路线=**不搬 P2 Decorate 系统**，收集状态轻量自建进 ActivityDigKeysData（collectedTreasureIds+图鉴任务领奖状态），收集判定=宝石首次完整挖出登记。
- **分工**：linkang=全部活动开出来+**界面横转竖**+交互设计（先行）；力总(zhangli)=继续现有工作不新增；yaoxu=GUI 表现流程（**闸门=linkang 交互逻辑基本完成**）。
- **横转竖含义**：P2 prefab 布局不能直搬，主界面按 X3 竖屏骨架重拼；图素/特效/动画/宝石icon 仍照清单复用。客户端工作量要按重拼口径重估（评审稿 8d 是直搬口径）。
- **工具形态定案（08-04 用户拍）**：走 **v86 现行版=道具埋格即挖即触发**，不采用 X2 v81 老设计的「选中→范围框→确认」三段式。（两代设计差异详见 02_P2原流程分析\老交互文档摘录_图片版.md）
- **汇报节点（08-04 用户定案，只两个、全是 demo 不发文字简表）**：①**HTML 横屏转竖屏交互 demo**（=交互设计产物本身，可点原型）②**Unity 实机 demo**（看进度用）。用户明确不要简表类汇报物，汇报=拿得出手的东西。
- **执行流程（08-04 给用户的把控框架）**：阶段0摸底(我,P2界面清单+动线底稿)→阶段1交互设计(linkang,唯一闸门,验收=yaoxu拿稿能拼不用问)→阶段2 GUI表现(yaoxu)→阶段3服务端收尾联调；数值/i18n/美需并行。把控三点=①闸门拆小·先放行主界面+棋盘一屏(80%体验)弹窗逐屏放行 ②图鉴最大屏放最后设计不卡核心 ③改数据流趁早(协议已落,拼一半再改贵)。与限时抢购/扭蛋机同构,横转竖是本案独有关键路径。

## 身份锚点（别再重查）
- **挖孔 = P2 `DigKey` / `NewDigKey`**（新旧两代；配置类 `CEventHoleDigging` / `CEventHoleDiggingNew`）。即 9 月周年规划里的「P2 最强付费单品」（单节 $94.5万/渗透44%，见 `KB\产出-数值设计\X3_8-10月节日需求\_决策记录_按模块.md`）。
- ⚠️ 挖孔 ≠ 挖矿（挖矿=另一玩法 pioneer_mining/X2 metro minigame）。
- **X2 没有实现过挖孔**（x2client 协议层/GameScript 全查无 DigKeys，2026-08-03 实证）——策划案「X2-第一期开发内容」页签只是需求稿没落地。⇒ **搬运源=P2（E:\P2\client\client，bugfix 分支），不能走 X2→X3 同源 guid 快捷路**，prefab/美术断链量按 P2→X3 全断评估。

## 策划案入口（两个 GSheet，别搞混）
- **活文档（权威）**=`1wRnbpUytVpOUYjireni0FKrryefgYUrl26rphBIEeLw`：草案(gid=0)=第一期开发需求全文；关卡数值 82→90 七个版本页签（90=最新）；配置表/关卡设计/礼包设计/本地化/打点需求/数据回归都在。
- 镜像=`1w_u2vBkbOBVyUdokYFfsz3hQoq1I5maubTDnwJGeM8k`（workflow_x3_festival_design_doc 里登记的「单玩法·挖孔」范本，内容是活文档子集）。

## 玩法骨架（v1 范围=「X2-第一期开发内容」页签定义）
棋盘挖掘小游戏：5 种棋盘(3×3~7×7)、7 种宝石图形(1×1~3×3)、锄头=消耗货币、4 道具(炸弹3×3/鞭炮整行/火箭整列/透视镜偷看)、每5关惊喜关、30/31关起绿色方块+点击保底、挂机产道具(上限6h,按关卡段阶梯金币/道具)、兑换商店、储蓄罐/成就礼包子模块、终奖外显。第1关=引导关（不耗道具）。

## ✅ 配置数值总账已出（2026-09-16）
交付=周年庆数值总表新页签 **`X3-挖孔(异星探索)` gid=1340526752**（SID `15XQwoAnqPYONy13prs-aRRm09wtOcnhrIomsGMW-l7U`），源=`gdconfig origin/dev_festival @ed6578d6`。
摘要+重跑工具=`KB\产出-数值设计\X3_挖孔搬运\17_配置数值总账_20260916.md` + `tools/dig_extract_build.py`。
- **主线100关铲需求 7,969（只挖宝物格）~16,003（挖满全盘）**，中位≈12,000；单格消耗 L1=0→每10关+1→L91-100=12。
- **免费侧只有 ≤980 铲**（奖励关580 + 补给站上限400）⇒ 免费玩家卡在第 35~49 关。挖孔=硬付费驱动。
- 直售链859 单日全买 11,744铲/$2,043.67（5.7铲/$，**每日刷新**）；成就121 十五档 7,350铲/$1,036.85（7.1铲/$，甜1.2~1.7倍）。
- 🔴 三个真问题：①**循环关9999 CostNum=0**（通关后无限免费挖=付费终结）②**AchievePack121 PackList 与 UnlockParameterList 错位**（208516 $99.99/700铲 配到"通关1关"，$1.99档反在通关5关）③**Pack 208517 Price=116($49.99) 与注释"99.99"矛盾**且 Name/Priority 撞 208516。
- ☠ 口径坑：**奖励关(-1~-15) TreasurePool 权重>0 = 按权重随机1件**，主线关权重全0=全部放置；按"全放"算会把奖励关消耗算高2~3倍。
- **09-16 第二轮独立体检（subagent 扫 + 我逐条回表验证）把 12 条扩到 28 条**，🔴 从 3 条涨到 7 条。我第一轮漏的两类：①**只算「占格数 ≤ 可挖格」不够，要算形状外接框**——奖励关 3×3 池里有 850234(1×4)/850235(4×1)，抽到就放不下（33~49%概率）②**扫表别只按活动 ID 段扫**——漏了 Pack `2108501`（挖孔宝箱，PackType30/ContentID=108501，$4.99 只给20铲），它不在 13701/2085xx 号段里。另外我报的「RewardShow 全0」是错的，L42/61/64/100 是 1。
- 新增 🔴：**Item.8501002(核心电量).ObtainID=100522 指向马戏节扭蛋币赠礼包**（铲子 8501001→100572 修对了，电量漏了）· **RankCfg.2085 NeedSendMailReward=0**（全表241行唯一，但 RankRewardSlotCfg 已配8档真奖励⇒榜前100拿不到奖）· **Pack.13701 ContentID=8501 该填 108501**（全表130条 PackType=30 里唯一填4位的异类）· **8条最外显文案(活动名/描述/道具名/规则)只有 cn/en/zh**，而 UI 内层 TXT_ActvDigKeys_* 129个key 反而16语种齐。
- **消耗口径升级**：加随机挖期望 `E=K(N+1)/(K+1)`（N=可挖格,K=宝物占格）⇒ 主线100关 **期望 15,396 铲**（下界7,969/上界16,003，期望贴近上界）；免费侧只有 ≤1,000 铲 = 覆盖 6.5%。

## ✅ ROI 横比与数值定档方案（2026-09-16，入口=`KB\产出-数值设计\X3_挖孔搬运\18_ROI横比与AB方案_20260916.md`）
- ☠**口径坑（栽过一次）**：周年庆数值总表用 **1 USD = 1000 钻**，不是 memory 官方口径的 500——按 500 算把价值高估一倍。详见 [[reference_x3_roi_valuation]] §一·五。
- **横比口径由用户裁定**＝「花 $X 拿到的**全部内容**折钻石」，不是 ROI 倍数：礼包直给钻石/VIP + 入场物产出 + 阶段奖 + 券按最优兑换；外显单列。
- 结果（$99.99 顶档）：福箱 2.38x > 弹弹乐 1.22x > **挖孔 1.04x**。
- 🔴**根因不是关卡奖励差**（挖孔 104,363 钻 > 弹弹乐兑换产出 72,000），而是**挖孔礼包是纯铲包、零附带**；另两家标配「入场物 + 钻石(USD×500) + VIP点2022(USD×5)」。⇒ 换皮配礼包先对照同期活动结构，别只搬 P2 原值。
- ✅**方案 A 已落地（09-16）**：worktree `C:/x3/gdconfig-digsel` 分支 `feature/digkeys-selectbox-packs` commit `4b60a1dd`，本地 ExportTable 全绿，**已提 MR !772 → dev_festival**；⏳jolt 等合入后跑（对 feature 分支跑会把未过审 bytes 提前推进 client dev_festival）。含①新建 `Item 8501003`「深海自选箱」+`Reward 85360`（5选1价值拉齐，用户定：删保护液/加速x8/技能书x5）②挖孔 21 处 `4302→8501003`，**用户拍板不改全局 4302**（60 组共用，挖孔只占21）③23 档补钻石/VIP点 ④跳过 2108501（借用首关奖励 85011）。
- ✅**09-17 至尊轨已拉到 $80（用户选 A：全加铲子）**：650 铲×100钻 + 钻石15,000 = 80,000 钻。分配＝纯铲级14个×37 + 铲钻级6个×22；同时合并掉「铲×6+铲×2」同道具拆两行的冗余（删14行），全表 seq 连续 0 异常。通行证 ROI **2.12x → 3.80x**（福箱 2.85x，挖孔现在更高，是用户定的）。工具＝`tools/bp_retune_track_to_target.py`。
- ☠**坑深一分没动（$1,832.53）**：多送的 502 铲全变结余（375→877）。根因＝**整数边界效应**——连锁链整轮购买、一轮1,326铲，502铲省不掉一轮 ⇒ 详见 [[reference_x3_roi_valuation]] 一·十。**用户 09-17 明确：不填坑**。坑深定格 $1,802~$1,833（较改造前 $2,369 降 22.7%~23.9%）。
- ✅**09-17 头衔 3 档已交付**：`06_AI包装素材/海底探秘_20260916/_FINAL_头衔可落库/`（3张256×256 + 预览图 + 清单）。紫色海妖主题，构图对齐现役 `icon_global_anniversarytitle_frost_*`，分级只做在王冠/描边材质（彩宝冠>金冠>银冠）。质量链全过（抠图→透明验证→去绿溢107~120→-3→缩256→复验）。⏳**配置侧还缺**：头衔 Item 三个（照82012/82014/82015 的 Type=9/UseEffect=18）、头衔本体ID取号、DK注册+i18n。
- ⚠️**09-17 通行证 ROI 对比（发现换算口径错）**：福箱 **2.85x** vs 挖孔 **2.12x**，差距几乎全在至尊轨（福箱 $47.00 / 挖孔 $29.80）。根因＝把钥匙换铲子用了**售价口径×1.25**，但 ROI 要的是**钻石口径×2.50**（钥匙250钻 vs 铲100钻）⇒ 详见 [[reference_x3_roi_valuation]] 一·九。
  用户 09-17 定：**至尊轨拉到 $80**。两种补法待选：A 全加铲子(148→650，坑深再掉) / B 铲子→320 + 补养成品凑 $80(坑深影响小，倾向)。
  另：至尊轨每级「钥匙×5 + 钥匙×2」是福箱配表的**同道具拆两行**冗余写法，克隆时原样带过来，待合并。
  逐级三轨对照表＝KB 挖孔目录下 19_通行证三轨逐级对照_20260917.md。
- **09-17 头衔已出图**：3 档紫色海妖主题横幅名牌（radiant/gold/silver，构图对齐现役 icon_global_anniversarytitle_frost_*），落 06_AI包装素材/海底探秘_20260916/title_siren_*；待跑后处理链(抠图→透明验证→去绿溢→256)。
  ☠环境：x3-media 的 config.json 里 grfal_cookie **是空的**（worker 借 x2-media 的 cookie 才跑通）；x3-project 下的 vendor/grfal-api 是空目录、非有效 submodule，只能用全局 call_grfal.py。
- ✅**09-17 通行证已建**（照福箱 102259）：`ActvOnline 102270`「海底探秘通行证」/CID **2263**/ActvType=22；`BattlePassScore 2263`→组 **9203**；20级×1500积分，钻石买级1500；三轨 `Reward 63500-63559`（60组80行，**新建专属组避开跨节日共享坑**，钥匙1226→能量铲8501001 ×1.25 等价换算）；解锁包 `Pack 208561`$9.99/`208562`$19.99；积分沿用 `ActvScoreTask 501-505`（集结击杀海兽，通用任务无需程序改）。⚠️加了通行证后**坑深与ROI要再重算**。
- ⏳**待定位**：排行榜要投的**提亚马特皮肤**（Item 表该英雄名下只有碎片+10段记忆，无皮肤道具）；600刀要投的**集市返场英雄皮肤**具体是哪个。已确认：纪念卡=**海盗女王**(Item 180058/MemorialCard 58)；挖孔排 **W4**(海盗周)。
- **09-17 完整 ROI 账**：全程通关 **2.19x**（关卡奖励$3,039 + 礼包直给钻石$901，÷实际付费$1,802；改造前1.28x）；只算关卡奖励=1.69x。☠**口径纪律**：①累充返的铲子是消耗品**不单独计价**（价值已由通关奖励体现，再算=重复）②「全程ROI」≠「$99.99单档ROI」，横比只能用单档（挖孔1.69x vs 福箱2.38x vs 弹弹乐1.22x）③完整口径要含礼包直给钻石（占收益23%）。☠**累充第9档天然够不到**：付费$1,802→积分18,025，凑最后一档还需$197.50却只返$150，负收益；填坑后可自然触发。
- ⚠️**09-17 坑深复核（用户点破）**：返利模块加完，通关坑深 **$2,369→$1,802（-23.9%）**、综合效率 6.24→**8.21 铲/$**，同时 $100 口径 ROI 1.52x→**1.69x**。让利里**累充占三分之二**。填坑三路：A整体×1.30（伤前期体验）/ B只拉后段×1.36~1.50（压 ROI 甜点段）/ **C加内容或接通 9999 循环关（建议，需程序补 CycleRange）**。⏳待用户定方向。工具=`tools/dig_depth_analysis.py`。
- ✅**09-17 第二批落地**（commit `2fa661d0`，并入 MR !776）：①**专属累充** AO101040/CID8503，9档抄福箱，**$50档起每档累计ROI精确30%**，满额返3,000铲；白名单=**全节日包集合161个**（用户定，不是只挖孔自己的）；新建 RuleTips 40020（沿用40013会显示「弹弹乐累充」文案）②**每日豪礼** AO103906/ActvType=39，每天买1个≥$4.99包送**5铲=$1.00**（对齐大富翁/福箱）③**连锁链加8个免费档**，= 前一付费档的25%（大富翁463口径），链重排15档交替。
- **付费路径结论**：打通100关 **$2,369→$1,802（-23.9%）**，连锁链7轮→4轮。渠道性价比：储蓄罐$19.99档7.50铲/$ > 成就7.09 > 连锁链7.02。模拟器=`tools/dig_pay_path_sim.py`。
- ☠ 本批踩坑：①`ExportTable.py` 报 **MemoryError**＝本机内存不足（Unity+MuMu占7G），不是配置错，关掉即过 ②`Pack` 表备注列是 **[2]** 不是 [1]。
- **09-17 重算（A 合入 + 深海自选箱 6,400 定价后）**：全程 ROI **0.92x→0.99x**，无锚关 16→**5** 个，三活动横比挖孔从垫底升到中间（福箱 2.38x > **挖孔 1.52x** > 弹弹乐 1.22x）。☠**单关 ROI≠累计 ROI**：分段 1.07~2.27x 但累计始终 0.85~0.99x（前期便宜关奖励太薄）；**L71-85 是最低谷 1.46x**；前 10 关体感最差（累计 0.36→0.66x）。B 方案系数更新为 **×1.76**（对 2.30x）。逐关表在页签第八节，重跑=`tools/dig_level_roi.py`。
- ☠**MR 时序坑**：!772 合入时我后推的改名提交还没上去 ⇒ 漏合，补提 !776。`git log` 看着像合完了，`merge-base --is-ancestor` 才报未合入，**只能按内容验**（详见 [[workflow_x3_protected_branch_mr]] 新增段）。
- **09-17 改名**：专属自选箱 8501003 定名**深海自选箱 / Deep-Sea Choice Chest**（挖孔已转海底探秘主题，命名走海洋体系），commit `19836603` 已推，MR !772 含两个提交。⏳**遗留**：`ChainPack 859` 名字仍是「异星补给」（tsv 源文案 + `TXT_ChainPack_Name_859` 两处），属 15_ 清单第④步换皮范围、清单 7 条包装词里没列到它，待用户定是否一起换。
- 🔴**15_海洋主题换皮清单曾把道具 ID 写错（09-17 已订正）**：原写「`5304002` 能量铲 / `5304003` 核心电量」，实查那两个 ID 是**十字猎人·爱莉希雅 / 执教之礼·爱莉希雅两个皮肤道具**，照着改会把皮肤改名成「打捞铲/打捞币」。真值＝`8501001` 能量铲、`8501002` 核心电量。错源疑为沿用 08-06 早期占位记录。
- ☠**踩坑**：Reward 表 `reward_def.py:139` 要求**同组 col0(seq) 连续**，新行接表尾＝导表 Exception；正解=把原行 seq 一起挪进新连续段。该规则 memory 早有记载（[[reference_x3_reward_table_rules]] 规则2）我没先读⇒[[feedback_reuse_kb_tools_before_writing]] 已补同族条目。另：`ExportTable.py` 失败时**退出码仍是 0**，必须看输出尾部。
- **方案 A（原计划）**＝24 个付费档全补钻石+VIP点；**方案 B**＝关卡奖励 ×1.725 + 补 14 本技能书 → $100 口径精确 2.30x（全程 0.92x→1.56x）。
- ⏳**阻塞**：4302 养成材料自选宝箱无钻锚（全服无礼包在卖），曲线上 16 个里程碑关显示为 0；待用户定价（推算 15,000~20,000 钻）。
- **4302 养成材料自选宝箱已定价 = 6,000 钻**（不是我先前插值推的 15,000~20,000，☠高估2.5倍）。链路=`Item.4302.UseEffect=20` → `UseParameter[0]=1506` 就是 RewardID → Reward 1506 六选一，取最优。用户 09-16 指示改造：删保护液/加速4→8/技能书1→5 ⇒ 估值转 6,400。🔴**未决**：4302 是全局道具（60 个 Reward 组在发，挖孔只占21个），改它会抬高另外 39 个已定档渠道，等用户拍「全局改 vs 新建专属箱」。
- 曲线另两个发现：L71-85 段塌陷（调后 1.08x vs 邻段 1.64/1.82x，不在前29关内可单独修）；锯齿是原设计品类轮换非调整引入。

## P2 配置引用链（从活动配置清单实抄）
关卡表 `hole_digging` 21740001-64（表号 2174x）· 挂机 `digkeys_hang_up` 21219000 · 道具 `digkeys_items` 21219001 · 外显预览 `statue_preview` 21219002 · 礼包 package 21358000-017 · retake 21371338 · 任务 211584173-245 + 211586200-252。

## X3 号位裁决（2026-08-03 双分支实查，直接用别重查）
- **ActvType = 85**（C#双分支最大83；84 已被限时抢购在 gdconfig `actvonline_def.py` 双分支占号，虽然 C# 侧没有——撤除案只清了代码没清 def）。
- **ActivityItem proto tag = 73**（dev 用到71/festival 到70/72 被 feature/flash-sale-redo 在飞占用；34 是历史删字段空洞，不复用）。
- **ErrCode 段 = 1017240-1017249**（dev 最大 1017227；1017222-39 留给限时抢购重编号缓冲——它现与 dev 的 Memory 段撞号待解）。
- 模板 commit 修正：`3ca446c2270` 在 **x3-project**（导表产物回流,c6robot），gdconfig 配置底座是 **`2d3a46bf`**（def+tsv 5文件）。搬运顺序=gdconfig 建表 → 导表回流 → 代码骨架。
- 顺手发现两个既有问题：①flash-sale-redo ErrCode 与 dev Memory 段全段撞号；②gdconfig 双分支残留 3 个孤儿 def（actvflashsale*_def.py，tsv 已删 def 没删）。

## X3 落地路径（沿用既定手册）
- 新增 ActvType 走 [[reference_x3_new_actvtype_playbook]]（扭蛋机模板 commit b68261ca862 + 3ca446c2270）；号位需双分支查（进行中）。
- 挖孔=单人玩法 ⇒ 登记 SingleServerActivityTypes；挂机有时间边界 ⇒ 注意「登录填一次+边界推一次」双钩子坑。
- P2 服务端代码本机无仓 ⇒ 服务端逻辑按 客户端协议(req_9/ack_12/struct_19 的 DigKeys*/NewDigKeys*) + 策划案规则 在 X3 重写。
- UI/美术搬运走 [[workflow_p2_to_x3_asset_port]]（P2 资产原 GUID 整搬 + Layer19 刷0 + assetPath 动态加载盲区）。

## P2 资产扫描结论（2026-08-03 全量盘点完，细节在说明书）
- **只搬新版 NewDigKey**（新版≈独立重写非换皮：6613 行 vs 旧 2809 行）。主界面 prefab=`Res/UI/Prefab/Activity/Module/21201620.prefab`（模块ID=CActivityUiModule.NewDigKey=21201620），弹窗 23 个在 `DigKeyNew/`，Sprite 83 张在 `Digkey2/`，特效 54 件在 `Effect/Prefab/UINew/21201620/`。
- **核心协议**=`NewDigKeysDigReq/Ack`（连锁挖掘/工具触发/宝藏揭示一个Ack全带）；挂机协议新旧共用 `DigKeysHangUp*`；配置类 `CEventHoleDiggingNew`（关卡）+`CEventHoleType`（宝石形状40实例）；⚠️表里没有摆放数据——摆放是服务端生成，X3 要自写算法。
- **最大风险=图鉴 Atlas 依赖 P2 Decorate 装饰品系统（X3 没有）**，砍图鉴省 35-40%（2013行+7.5MB prefab+40DK图+80文案）。其余依赖（商店兑换/礼包/储蓄罐/HUD红点）X3 都有对应物但要重接。
- guid 盲区：11 个特效字符串名 + 15 个 Wwise event + 40 张按 DK 号命名 PNG。

## 🔴🔴 配置机制修正（08-04 拿到 P2 真配置表后，**推翻早前从生成代码扫的结论**）
真源=**`C:\Users\linkang\gdconfig\fo\config\`**（P2 配置仓！本机就有，早前误以为只能从客户端生成类反推）：`event_hole_digging_new.tsv` 119 行 + `event_hole_type.tsv` 46 行。**全文解剖=`02_P2原流程分析\P2真配置机制解剖_修正版.md`（配置/服务端权威源，优先于代码版拆解与说明书）**。三条硬修正：
1. **工具触发≠埋格子**：真机制=`tool_trigger` 按挖掘次数窗口概率投放（dig_min/dig_max/trigger_count/tool_pool带权重），与"挖到哪格"无关 ⇒ **我们服务端骨架的"treasureId 负值埋格"机制要改**（力总收尾头号改动项），配置 ToolIDs 列作废。
2. **奖励关≠每5关**：`reward_window`（window_end_level+候选权重）定义窗口内随机插入；奖励关是**独立负数 level 行**（lv -1~-15，id 21830101-115，3×3，pool 带 weight 随机出1个）。
3. **tip_num 就是福利关高亮格数量**（91关0/14关1/13关2/1关4）→ 客户端 TipsPoints → 格子 Special 态；X3 TipNum 列语义确认无误。
- **Level 编号约定**：1-100 主线 / **-1~-15 奖励关** / **9995-9998 特殊地形关** / **9999 循环关** ⇒ X3 Level 列必须允许负数与哨兵值（def 别加 >0 校验），建议改「LevelKind 枚举+序号」两列。
- **棋盘非正方形**（早前误判）：26 关是长方形，含 **4×8**；最大 8×8 ⇒ 竖屏要定"最小格边长"与超宽处理。
- **X3 表补列清单**（ActvDigKeysLevel）：ToolTrigger(JSON换掉ToolIDs) / 宝物池带 num+allow_rotate+weight / BlockedCells(49关在用) / RewardWindow / FreeRewardID / RewardShow / LevelKind。

## 文档修正传播已完成（08-04，5 份 HTML 全过一遍，校验 0 残留）
机制修正已铺到：**项目文档**（⑧新增「真配置机制修正」整节=三条修正+Level编号表+X3补列清单；④加 TODO#0 工具机制改造；②配置行改写+新增结论#9 棋盘非正方形）· **说明书**（顶部红框警示+§3改写）· **状态机页**（Special 态两个来源+工具机制修正段）· **一图流**（服务端线头号=工具机制改造）· **案子总览**（标降级快照+错误结论划线）。顺带清事实过期：分支名 feature/*→dev_digkeys、"未 push"→已 push、"Idle 可挖"→"Idle 待机"。
**去重裁决**：协议描述三处→②指路/④清单/⑥详述分层；断言项数三处→只留③（顺带治数字过期）；铁规则三处=引用式提示属好实践不动；号位/prefab账/guid盲区的「总账页给数字+执行页给细节」保留。

## demo v0.5/v0.6 现状（08-04 晚，✅ 已落地，我手改非 agent）
v0.5（agent 交付）=真配置数据驱动 119 关 + 二期五界面 + 限定装饰→限定纪念卡。**v0.6（我手改，用户逐条验收提的）**：
- **布局**：原右侧 dock 四项（存钱罐/纪念卡/奖励预览/礼包）→ **关卡文本上方 HUD 条**，图标 86→112px（用户对比实机说偏小）；**排行榜→探索目标左上方**，X3 样式卡+露出第 1 名奖励；**底部原排行位→通行证 HUD**（点了=`jump_link` 跳通行证活动，**挖孔内不做面板**=零开发）。
- **脚手架全移出手机屏**→左侧「demo 控制台」（插槽A/B切换/关卡跳转/真表读数），铁律见 [[feedback_prototype_ui_vs_scaffold]]（agent 曾把它们搬回屏内一次）。
- **修 4 个 bug**：①滚动滑不动=缩放舞台里滚动条被缩到 5px 看不见 → 加粗滚动条+拖拽滑动+滚轮按缩放补偿 ②成就礼包缺道具数量 ③探测仪二次确认被整屏面板压住（.overlay z=20 < .fullPage z=24）→ 提到 34 ④**挖掘组件**：宝物图键名错（找 `dk<号>.webp` 实际是 `<号>.png`）导致全用同一 fallback → 按 DK 号散列到真图池；多格宝物「缩成一块」→ 逐格铺占格底板 + 图 `object-fit:fill` 铺满 footprint（⚠️形变是 demo 限制，P2 正式版用 KeyIcon 预制体按形状画整块 art）。
- **美术资源包**=`03_横转竖demo\demo美术资源包\`（**08-18 已收齐 180 个**=demo v02 内嵌键 1:1：X3皮 78/P2玩法 97/主题包装 5，+`_清单.md` 逐文件来源）；**已入库 AIDocs**=`x3-project` **dev_festival** `AIDocs/dig-keys/interactive-demo/{assets,packaging-assets}`（commit `3d578da2e97`，与 dev_digkeys 同路径同 blob 可零冲突合并，仅 `assets/_清单.md`+`p2x_scan_tile.png` 两处我方为新版、合并时取 dev_festival 侧）。⚠️webp 是压过的，正式进包回源仓取原图。反导出工具已固化=`KB\方法论\tools\html_extract_assets.py`。
- 结构校验：div 420/420、括号平衡、script 7/7、零外链、3.6MB 单文件。

## demo v0.5 早期状态（已过期，留档）
真数据驱动 / 二期五界面（探索目标选择器·关卡奖励预览·总排名·直售礼包页·成就礼包）/ **限定装饰→限定纪念卡**（用户定案，X3 对位纪念卡系统）三件都**没做**；demo 文件仍是 v0.4 福利关校正版且结构完好可用（15:12 时间戳，标签/括号校验过）。重启时必须先喂机制解剖结论（否则会按旧的"工具埋格/每5关奖励关"做真数据）。

## ✅ 限定纪念卡设计定案（08-04 用户拍，已进 demo v0.9）
P2「限定装饰」对位 X3 **限定纪念卡，做 3 张**（复用 X3 现成纪念卡系统 MemorialCard.PropertyGroup→MemorialCardLevel，美术只出 3 张卡面 + 5 枚勋章图，不做 3D 展台）：
| 卡 | 等级上限 | 获取途径（关卡分布） |
|---|---|---|
| 卡1 | **Lv.3** | 主线第 **5 / 10 / 15** 关各得 1 张 |
| 卡2 | **Lv.6** | 主线第 **20 / 30 / 40 / 50 / 60 / 80** 关各得 1 张 |
| 卡3 | **Lv.20** | **排行榜前 20 名**结算发 ×1 ＋ **循环关每 10 关**得 1 张（靠 100 关后循环关持续升级） |
**名次勋章 5 档**（纯外显不带属性，额外发）：前 10 / 前 5 / 第 3 / 第 2 / 第 1 各一枚专属勋章。
**★披露规则（08-04 用户二次拍板）**：**序列解锁 + 完全不漏**——卡1 集满 Lv.3 后卡2 才开始掉落，卡2 集满 Lv.6 后卡3 才开始；**未开始的卡在界面上完全不显示**（不剪影不占位）。面板首屏只回答「我集到哪 + 下一张在第几关」，属性默认折叠点开才看；**名次勋章移出纪念卡面板→归排行榜界面**（相关内容靠近）。空态=「尚未获得限定纪念卡 / 推进到第 5 关即可获得第一张」。
**教训（用户点出）**：出界面前必须走 `L1_game_ux` skill 的 checklist，别直接画——首版把 3 卡×3属性+获取途径+进度+5勋章+决策注释全摊一屏，违反「信息层级≤3 层」「信息主次分明」两条硬指标。
⚠️ **卡3 依赖循环关（真表 level=9999）+ 排行榜** ⇒ **排行榜 v1 做不做从"悬置项"升级为卡3 的前置**，要跟力总确认（服务端骨架未接榜）。

## 实机对齐（08-04 下午在途）
用户补两段 P2 实机录屏（案子目录 `挖孔实机版.mp4` 43MB + `挖孔补充视频.mp4` 21MB），agent 在做：抽帧→缺口三表（A表现/B图素/**C=原扫描漏项**）→demo 向实机对齐升级（覆盖 v02 文件，<8MB，断言重跑）。

## ✅✅ 逐屏功能定案（08-05 用户一张张过，**以此为准，覆盖 v1/v2/v3 静态图里的相反设定**）
| 屏 | 裁决 |
|---|---|
| 挂机领奖 | ✅ **通过·保留界面**，**不算复用**（不弹 tips），按 v3 弹窗形态 |
| 玩法规则 | ✅ **通过·保留界面**，**但同时弹 tips 标注复用**（规则文案是挖孔专属交付物，不能只留 tips）。v3 已改判为弹窗（依据 `UIActvLuckyWheelProb`；`UiActivityCommonRules` 是全屏页别用） |
| **补给礼包/直售礼包** | **无限购**（我之前加的"每人限购1次"+已购置灰全删）；**直接复用老模块** `Recharge/UIMultiTierPack` |
| **排行榜（含名次奖励）** | **直接复用 X3 基本模块** `Activity/UIActvDailyRank`（同页竖滚，名次奖励是下滚段不是第二页签） |
| **成就礼包** | 左侧节点数字改成**通关数**(1/5/10/15/20/25…)不是档序号；**去掉折叠**改**纯滑动列表**全平铺 |
| **兑换商店** | 删掉「(活动结束后)将被回收」那段文案 |
| **通行证** | **只要 ICON 入口，不展示奖励**（去掉 Lv/进度/宝箱奖励展示），点击 jump_link 跳 X3 现成 BP 界面 |
| 存钱罐 | ⏸ **先不管，往后放** |
| 关卡奖励预览 | 待议（X3 无对应物，必须新做） |
| 主界面/图鉴/探索目标选择器/结算 | ✅ 已验收，保持全屏不动 |
**★★ demo 表现规则（08-05 用户定，最省工的一条）**：**凡"直接复用 X3 老模块"的屏，demo 里不再画界面——点击直接弹 tips「复用 `<prefab路径>`」**。demo 只保留「挖孔专属 / 需要改造 / 全新」的界面。这样 demo = 需求差异集，yaoxu 看 tips 就知道去克隆哪个 prefab。
**🔴 P2 真配置实证（推翻我之前的"限购1"假设）**：`gdconfig\fo\config\activity_package.tsv` 里挖孔礼包 **`cost_limit` 全为 0=不限购**——common tab(21358011-017 直售) 与 achievement tab(21358000-005 成就) 都是；成就礼包只有 `filters: dig_keys_is_over_level>=5/7/10/15/20/25` 的**关卡解锁门槛**。⚠️限购也可能走 IAP 侧 `group_limit`（表里看不到），成就礼包是否也无限购**待用户确认**。

## 🔴🔴 界面复用裁决（08-04 用户点破"老模块没跟 X3 现有保持一致"后重做，**这条最省工**）
产出=`KB\产出-数值设计\X3_挖孔搬运\05_界面重做静态图\`（v1 12张=新界面 + v2 9张=老模块对齐X3 + `_X3参照映射表.md` + `_全屏对照_v2.png`）。
**结论：9 个老模块屏里 6 屏可零布局工作直接克隆 X3 现成 prefab**（只改文案/道具id/数值）：
| 我们的屏 | X3 现成 prefab | 结论 |
|---|---|---|
| 直售礼包(7档) | **`Recharge/UIMultiTierPack`**(TierItem 1000×167) | ①直接克隆 |
| 兑换商店 | `Activity/UIActvExchange`(Grid 300×380/spacing 20,80) | ①直接克隆 |
| 排行榜 | `Activity/UIActvDailyRank` + `Public/UIRankTemplate 930×196` | ①直接克隆（⚠️**X3 原版没有双页签**，名次奖励在同页上方竖滚，MyRank 496×104 固定右下） |
| 存钱罐 | `ItemObtain/UIPiggyBankContent 920×520` + 壳 `Idle/UIIdleIncome` | ①直接克隆 |
| 玩法规则 | **`Activity/UiActivityCommonRules`**（全屏台账+4页签+4种正文行） | ①直接克隆只灌文案 |
| 挂机领奖 | `Idle/UIIdleIncome` | ①结构 1:1 |
| 成就礼包(15档) | 同 TierItem + `UIActvCumRecharge` 进度块 | ②克隆+加「解锁条件」文字节点 |
| 名次奖励(8段) | `UIActvDailyRank.StageReward` | ②克隆+加折叠行模板 |
| 通行证入口 | `Activity/ActvRank 380×120` → 跳 `UIActvBattlePassScore` | ②克隆卡，面板不做 |
| 关卡奖励预览(120关) | ❌`UIActvPreview` 是单页大图装不了长列表 | ③必须新做 |
**必须新做只剩 3 屏**：关卡奖励预览 / 异星图鉴 / 探索目标选择器（后两个是挖孔独有，v1 已验收）。⇒ **客户端 8d 估算（按每屏重拼算的）应大幅下修**。
**⚠️ 推翻 v1 的一个错误结论**：v1 说"X3 官方弹窗件中心 alpha 不满，必须垫不透明实色"——**根因是选错件**：`img_gift_bg_17` 才半透明，`img_cm_bg_tanchu`(1022×458, border 240/120/240/120) 是**全不透明浅米底**。⇒ X3 弹窗=浅米底+**深字**（`#3E2411`/`#7F5F38`），我们之前通篇"深底浅字"跟官方是反的。
**🛠 通用工具已固化**：`05_界面重做静态图\_src2\prefab_parse.py`+`digest.py` = X3 prefab 布局解析器（节点树+RT四要素+sprite guid 反查+spriteBorder→CSS切片），13 个参照 prefab 的解析存在 `dump\`/`dig\`，以后做 X3 界面别再手扒 YAML。

## ✅ 已进仓（08-04）：`AIDocs\dig-keys\`（x3-project dev_digkeys，commit `6e8400520a2` 已 push）
`README.md`（玩法一句话+**已定设计决策全清单**+待确认项）· `interactive-demo\digkeys_portrait_demo.html`（单文件原型）· `interactive-demo\assets\{X3_UI皮_官方件 35张(带 Spirits 源路径对照), P2_玩法图素 45张}`。**给 yaoxu/力总的入口从此改成仓内这个目录**（KB 那份是我的工作副本）。⚠️ 30 个 png 走 LFS 已推。
- 🆕 **同分支上有人在建 `.claude/skills/html-to-ugui/`**（3 个提交，含 measure_html.py / gen_batch.py / verify_prefab.py / siren-skin-example）——**HTML→UGUI prefab 转换管线**，正好接我们这份 HTML 原型给 yaoxu 拼界面，接手前必看。
- 导表机器人已回流我 4 张表的 `ActvDigKeys*.proto` + `ProtoGen/*.bytes`（client 侧），说明 gdconfig 那边导表链路通了。

## ✅ 配置首轮已配完（08-05 `07f1b39b` + 08-06 切生产姿势 `c2b605d1`，导表 #2502/#2527 双绿）
worktree=`C:\X3\gdconfig-digkeys`。**ActvOnline `108501`**（ActvType=85 / ContentID=8501 / IsOn=1 / **TimeController=0**（08-06 用户令切生产姿势，85 已进导表 SKIP_TIMECYCLE 集，开窗走 iGame / 测试用 `gm_combo.py open-activity`）/ MailID=101109 / PlayerLv=6,99 / ActvRule=40003 / 顶部资源条=5304002\|5304003 / GroupId 留空=普通活动列表）+ **TimeCycle `8501`**（保留未删，无人引用即失效；QA 要自开窗口把 col7 指回 8501）+ **RuleTips `40003`** + i18n 8 键。
- **08-06 全链复核结论**：四表手写生成类 proto tag 与真导表逐一吻合 / i18n 键全唯一 / 交叉引用全通 / 登录下发有货（OnAddActivity 建 levelId=1）。**遗留发现**：①ItemRecycle(col44) 空——文案说"活动结束回收"但没配，随数值定稿补（格式 `道具ID,目标|…`）②首挖必盲挖（棋盘懒生成=故意设计，但 TipNum 首挖前不存在，UI 要兜底）③LevelType 服务端没读（惊喜关无特殊逻辑）→ 转力总。评审文档=`KB\产出-数值设计\X3_挖孔搬运\挖孔配置表结构评审_20260805.html`（§4 共 9 条，⑨ 已闭环）。
- **🔴 命名真源 = gdconfig `0fbb4e08`「挖孔本地化配置」**（别人先录的 84 个 UI 文案键）：活动名 **异星探索 / Alien Expedition**、挖掘道具 **能量铲**、挂机货币 **核心电量**、商店 **无人机补给站**、图鉴 **异星图鉴**、宝物=星图终端/密封补给箱/棱镜钻核。我一度另起了个「挖宝寻踪」，已作废——**后续任何文案/策划案都用异星那套，别再造第二套名字**。
- 顺手修：Item `5304002/5304003` 从"挖宝锄头/挖宝金币"改名对齐；**这两个道具此前一个 i18n 行都没有**（缺 `TXT_Item_Name_/Desc_`）＝顶部资源条会空白，已补。
- 三个宝石名 `TXT_ActvDigKeys_Treasure_*` 由 0fbb4e08 已录，**别重复录**（i18n 重复 key 取首条）。
- 服务器活动的硬约束（TriggerType/RechargeAmount 必须 0 + TC 的 Attribution 不能是 1）与「上生产要从 TC 窗口切回 TimeController=0 + SKIP 集」都写进了 [[reference_x3_new_actvtype_playbook]]。
- **⚠️ 遗留（阻塞真机跑完）**：关卡表只有 1-3 关占位，服务端 `digData.levelId += 1` 且 `GetDigKeysLevelCfg` 未配返回 null ⇒ **过 L3 就卡住**，循环关(9999)要代码+配置一起补；数值（消耗/挂机产出/奖池/礼包 ROI）全为占位待定稿。

## ✅ prefab 已由力总搬完并对位科技皮（08-05，`67944c9be8e`）
14 个 `UIDigKeys*.prefab` 已在仓内 `client/Assets/Res/UI/Prefab/ActvDigKeys/`，且已从**第一批通用皮**（`x3_*`→CommonNew/Pack/Activity）**整体重指到 UX 现行科技皮**（`x3t_*`→MechaMain/ActvMecha/ActvKvk），共 87 处；另新增 6 个装饰节点让本轮包装件真正被引用（`Root/ScanTile` 平铺扫描线 / achv·idle·preview 的 `Card/Deco_Ring` 青环 / Atlas 的品质光与品质名条底）。UI 报告=`AIDocs/dig-keys/UI-Report.html`（14 屏截图+352 行节点树+69 个 i18n 键），对位记录与未做项=同目录 `_report-notes.html`。
- **落到我/UX 侧的未做项**（他已列优先级）：①三处进度条仍是黄绿（UX 改成青绿 CSS 渐变=去图上色，需 override 嵌套实例 fill 的 `m_Color`）②背景遮罩只能单色近似，要完全对位得**新出一张竖向渐变遮罩件**（现成 `img_mecha_window_bg_mask` 方向相反不能用）③主 CTA 绿钮保留原色（UGUI 无 hue filter）④一批纯 CSS 装饰（顶栏分界光带/棋盘辉光与星图格线/内容板下沉井/道具名条/tips 卡）无对位素材 ⑤状态态素材（未收集槽/选中角标/选中框/档位节点）等代码侧配合再建节点 ⑥`bg_special` 不挂节点，靠代码切 `Root/bg` 的 sprite；`pop_ring_gold` 仍无引用。
- **我被订正的地方（教训已沉淀 [[feedback_prototype_is_the_asset_mapping_source]]）**：我出的「包装素材_键位映射表」v1 是 phash 反查猜的、11 组错值——真源本来就在 demo 里（`X3_SKIN_SRC`，`const` + 两个 `Object.assign` 追加块共 78 条，我的正则只抓了第一块）。v2 已改成脚本从三块合并生成 + `git ls-tree` 核存在性（78/78 在仓、71 条在用），错值订正记录留在表内，commit `5d2280ad1e4`。方法论=[[workflow_html_prototype_to_prefab_skin]]。

## 产物（目录=`C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\`）
- **人看的唯一入口=`挖孔搬运_案子总览.html`**（决策记录6条/扫描结论/横转竖8条/老文档3发现/服务端进度/产物链接）。
- 说明书=`挖孔P2到X3搬运说明书_需求评审_20260804.html`（资产清单+坑位10条+分工）；拆解底稿两份在 `02_P2原流程分析\`；策划案摘录在 `01_参考资料_P2策划案摘录\`。
- **demo v0.1 已完成**（08-04）=`03_横转竖demo\挖孔竖屏交互demo_v01.html`+assets 30 张 P2 真图：三视图（可玩原型/横屏对照/15行改动说明）、插槽上下A/B开关、惊喜关链、headless 19 断言全绿；粗糙点 8 条在 agent 报告（背景横构图待美术/无粒子/假数据等）。待用户验收定插槽位置+功能栏排序+图鉴方案→交互稿主界面屏定稿=放行 yaoxu。
- 分工流程一图流=`挖孔搬运_分工流程一图流.html`（三泳道+闸门+里程碑，同步程序用）。
- **项目文档规范（08-04 用户定，本案起适用）**：项目文档=HTML 页签式（不走 GSheet），**一个页签=项目一步、按时间轴排**，9 步=立项评审/原型拆解/交互设计/服务端(仅入口索引·程序自行讨论)/**Prefab搬运清单/客户端逻辑/美术资源搬运**(GUI拆三)/配置数值(含i18n)/联调测试（无上线部署页；08-04 二次修订版），每页头四行=输入→产出→验收标准→状态+负责人。产出=`挖孔搬运_项目文档.html`（**已建成 08-04 11:15，9 页签新结构验证过，README 唯一入口已切**）。demo v0.3 终版已验收级交付（状态机右侧520px面板实时高亮/美需页13资源项卡片照大富翁范式/2.34MB全内嵌）：**headless 72 断言全绿**；项目文档冒烟 26/26 全绿；README 唯一入口已由 agent 更新成明细版。（早前"断言没跑"记录作废——agent 停止通知是中途快照，实际全部完成。）
- **裁图已完成**：`04_老交互界面图\` 48 张单界面图+_清单.md（v86_ 18 张现行版各状态 / v81_ 25 张老稿含道具三段式与惊喜关四态 / 单图 5 张；2 张屏内原生标注线洗不掉已在清单标注）。
- **demo v0.2 单文件版已完成**（08-04）=`03_横转竖demo\挖孔竖屏交互demo_v02_单文件版.html`（2.22MB 全内嵌可转发；第4页签=四状态机且主循环**实时高亮联动**+顶部常驻状态徽章；隔离目录 41 断言两轮全绿；v0.1 保留）。程序同步组合=一图流+demo v0.2+独立状态机页。
- **⚠️ 福利关机制校正（08-04 用户拍，勿再错读）**：录屏里的绿框高亮=**福利关（部分关卡）自带高亮地块，高亮格下面必有宝物**——不是「引导/可挖提示」，「可挖」状态不存在（Idle 下所有未挖非 Block 格都可点）。与 UIGuideMask 引导（拆解 C-10，遮罩式仅第 1 关）是两个机制，X3 侧别混做；高亮走 Cell 的 Special 态，配置上是关卡属性（X3 关卡表要留字段）。demo/状态机/改动说明已全部按此改。
- **demo v0.4 实机对齐版已完成**（08-04，覆盖 v02 同名文件，3.0MB，headless 107 断言全绿）：按两段 P2 实机录屏（挖孔实机版 333s+补充 154s）逐帧对齐——挖掘三段反馈（镐击/碎裂粒子/揭示白闪）、飞行拖尾+0.45s 停顿、结算=暗底金绶带「恭喜」+点击继续、**惊喜关=整套第二皮肤**（进入弹窗「奖励关卡」彩带+沙黄背景 DigKeyBg2+沙黄坑底+插槽变?文件夹 DigKeyItem+「特殊地形」标）、探测仪 3s 绿环扫描+「探测中…」入口态、存钱罐 n/50 双态（每 2 铲存 1）、成就礼包里程碑弹窗、图鉴收集进度奖励条、切关过场、挂机计时文本。新增 15 张 P2 图素 webp 内嵌（美需页 13→19 卡）。**两个实机新发现**：①主界面右上有「代币展示条」两行 8 图标带 tooltip——拆解 §A 分区表未登记（疑漏项，已记入 demo ③改动说明，待 yaoxu 拼 prefab 时确认节点）；②结算/惊喜关「恭喜」金绶带=P2 公共件不在 Digkey2 目录（原扫描未含，搬运需另行定位或用 X3 现成绶带）。demo 待办 7 条（探索目标选择器整屏/关卡奖励预览/总排名/限定装饰3D/直售礼包页等）在 ③改动说明「v0.4 待办」段。
- **demo 规格两条用户修正（08-04，v0.3 在改）**：①状态机不做独立页签→放视图1手机壳右侧常驻面板（主循环置顶实时高亮）；②**交互 demo 必含「美需」页签**（大富翁交互原型既定范式，范本=KB\产出-交互原型\X3_2026深海节\大富翁_珍珠贝*系列；资源项+主题+状态卡片颗粒度）——本案教训：出交互 demo 规格前先看 `KB\方法论\交互原型素材化_工作流.md` 和大富翁范本，别漏美需页。项目文档⑦美术页链接 demo 美需页替代文字美需段。
- **prefab 拼装账（v1 全量口径共 27 个）**：界面级 11（主界面+新版弹窗7+沿用旧版小弹窗3）+元件级 16（格子1+宝物icon15）。难度=重拼4（主界面/图鉴/商店/挂机领奖）/中改4（结算/探测器/规则/挂机预览）/轻改直搬19。储蓄罐弹窗=二期；**排行榜界面=v1 唯一悬置项**（服务端骨架没接榜，做不做待用户与力总确认）。

## ✅ demo 实际关卡已导入配置（2026-08-18）
- 真源=`03_横转竖demo\挖孔竖屏交互demo_v02_单文件版.html` 内嵌 `D5`；目标=`gdconfig/dev_digkeys`。导入规模：100 主线 + 15 奖励关 + 4 特殊地形 + 1 循环关，40 宝物，5 档挂机产出。
- `ActvDigKeysLevel` 新增完整机制字段：`TreasurePool / ToolTrigger / BlockedCells / RewardWindow / FreeRewardID / RewardShow`；旧 `TreasureIDs / ToolIDs` 只保留兼容投影。宝物表新增 `CollectionGroup`；def 对 JSON、棋盘坐标、类型范围、奖励关引用和全量关卡集合做硬校验。
- 可复用导入器=`gdconfig/scripts/import_digkeys_demo_config.py`，每次从 HTML 解析并校验 120/40 数量，不手抄长表。全量 `ExportTable.py` 已验证：120 关转换、依赖检查、protoc、localization bytes、MD5 全通过。
- **边界**：本次只落真实关卡结构，不臆造 X3 奖励经济和正式美术。`RewardID 85011~85013`、宝物 DK/通用名字仍是占位；P2 原奖励、免费奖励、名称、P2 DK 全保存在备注，待数值/美术映射。现服务端旧逻辑仍读兼容列；要真正运行奖励窗口、挖掘次数工具触发、阻挡格等新字段，需后续代码消费这些 canonical 字段。
- **2026-08-20 远端定稿证据**：`gdconfig/dev_digkeys` 最终 SHA=`e31a89b1d47b46cf5642d6622684cebd6d1bf82e`，Jenkins `X3导配置 #2910` SUCCESS。`ToolIDs` 已按 `ToolTrigger` 的效果池做稳定去重兼容投影（26/26 关一致），def 会拦截新旧字段漂移；独立复验确认 120 关、40 宝物、5 档挂机、135 个奖励引用无 blocker。奖励仍为 demo 测试映射，正式投放前另做 ROI。

## 🚀接管摘要（2026-08-03 收官：服务端阶段1已搬完，两道硬门独立复验通过）
- **代码**：x3-project `dev_digkeys`（worktree `C:\x3-wt-digkeys`）——`547c121fd4c` 基线修复（删 CActvTaskEx.Parameter2，船只4.0上游错，**合并时若上游已修则丢弃**）+ `02b8004176b` 骨架 22 文件 +3239 行。三工程 dotnet build 0 error（独立复验）。
- **配置**：gdconfig `dev_digkeys`（worktree `C:\X3\gdconfig-digkeys`）——`d48b0269` 11 文件 +210 行（4 新表+4 def+ActvType85 注册+Item 5304002/5304003+Reward 16010001-03）。ExportTable exit 0（独立复验）。
- **两分支已 push 远端**（08-04：x3-project + gdconfig 双 `dev_digkeys`，由 feature/* 换名后推，yaoxu/力总可直接拉取接活）；jolt 导表验证 **SUCCESS**（build #2453，design+code 双侧都解析到 dev_digkeys）。
- **实现约定**：boardMap 工具格=treasureId 负值（-1整行/-2整列/-3=3×3），宝石=Treasure.ID 正值；工具连锁不级联(v1)；发奖走 StorageMeta.EndowReward(RewardID)；CfgProtos 是 TableProtoGen 真生成物非手写。
- **遗留=明天分工的活**：客户端全未动（UIType 暂 null，TODO 指 UIActvDigKeys）/ i18n 全未配（含 5 个 Text_ErrCode key）/ ActvOnline 主行未加 / DK 扭蛋机图标占位 / 数值全占位。
- **说明书（评审唯一入口，含 4 决策点+分工 18.5 人天+10 坑位）**：`KB\产出-数值设计\X3_挖孔搬运\挖孔P2到X3搬运说明书_需求评审_20260804.html`。

## ✅ 3080 本地服已开活动（2026-09-10）
`GMAddServerActivityByCfgId 108501 10080` → `activityId=7683893396127088640, originSeaArea=4`，
窗口 09-11 00:12 ~ 09-18 00:12（服务器时间，passDay=2）。uid=**29002**（旧记的 28297 等已失效）。

**开之前踩的坑**：服务端两份 ProtoGen **整张 ActvDigKeys\* 表都没有**（只有 client 那份齐），
GM 报的却是 `activity config not found` 容易误导。同步 5 个 bytes + AllTableDataMd5 行后
`ReloadGameServer` 即可（**新表不用重启服**）。完整判据/动作 → [[reference_x3_local_server_truth]] 末节。

## ⚠️ 订正：「客户端全未动」已过时（2026-09-10 核实）
上面 08-03 接管摘要里「客户端全未动（UIType 暂 null）/ i18n 全未配」**已不成立**，别照着它派活。
实测 `C:\x3-project\client`（dev_festival）已有 **45 个 DigKeys C# 文件 + 14 个 prefab**：
`Assets/Scripts/UI/DigKeys/`（UIDigKeys / .Board / Achieve / Atlas / Confirm / Idle / MemCard 全套）、
`Entity/Player/Activity/ActivityMeta.DigKeys.cs`、`CSSharedHotfix/.../DigKeysAlgorithm.cs`、
`ActivityDigKeysCondition.cs`，外加 4 张 CfgProtos。
ActvOnline 108501 也已带 UI/图标/资源条（`DK_img_Activity_circus_*`、顶部资源条 `5304002|5304003`、
RuleTips 40006、MailID 101109、PlayerLv 6~99）。
⇒ **接手前先扫一遍实际文件再信摘要**；这类「阶段性接管摘要」过一个月就会和仓库脱节。

## 🧭 09-14 收口：主界面/预览屏 模块终态一览（接手先看这块，下面的 v4~v13 是过程）
| 模块 | 终态（prefab/代码/资源） | 为什么 | 未闭环 |
|---|---|---|---|
| 主界面顶栏 | 活动名(560 宽左)+倒计时(右锚)+规则钮 一行；Txt_Desc 隐藏；字体三组件克隆 UIActvScoreTemplate | 描述是一次性阅读内容进规则弹窗；挖孔右侧无立绘不必竖排 | — |
| 入口条 HudRow | 排名·存钱罐·礼包·成就礼包·图鉴 五项，1080 宽间距 10 | 奖励预览挪进关卡匾 | — |
| 目标区 SlotBar | 1060×350，横排标题「探索目标」；关卡匾 380×86 九宫(title_bg meta 补边距) 右上，匾内右侧嵌奖励预览图 img_bm_anniu_jiangli 92；插槽 180×110 | 用户要 2.5×、预览图要在匾框里 | 竖排标签不显示原因未深究（已绕开） 09-15 文本对位：「探索目标」(44,-59) 与匾同行；TerrainTag 挪到标题右侧同行 (-330,303) 左对齐（原在匾下压槽），93663e1bbc6 SlotCells 拉宽 (530,-22) 940×300、间距 30（原 520 宽右侧空一半），af3e6a43e67 09-15 v3：「探索目标」顶中居中 (0,-59)；TerrainTag 右端 (500,303) 右对齐；CostTip 重做=inner_bg2 暗色半透横带 760×56 (0,-116) 居中文案+数字 <color=#FFD75A> 高亮+右端铲 48；空格底纹 alpha 0.28；bg_normal 09-11 版用户确认已推 c5b9ae523f1 09-15 槽格 225×138（×1.25）间距 28，5a817da40c9 |
| 玩法区 BoardZone | 顶 -729 底贴页签栏 219，格边常量 92（撤回自适应）；工具竖栏 ToolCol 为其子节点贴右缘 120 宽 | UX 诊断：格边恒定=手感恒定，空白靠布局解决 | 小关上下留白 ~300 → 美需 M39 地表铺底图 09-15 P2 布局：LvBadge 挪到棋盘上方居中 (0,-48)、CostTip 启用 (0,-118)「每次挖掘消耗 N」(首关 0 隐藏)、SurpriseBanner 让位 Root(0,-910)、BOARD_PAD_TOP=PIT_PAD_T+180；奖励关(LevelType 2)也切沙金皮 eab67f4f5ea/987cb90f7bf CostTip v2=Hero/img_cm_lianmenggonggao_toumingwenzidi02（暗色半透左右羽化横带，P2 同款）820×60，文案居中 30 粗，铲图按 preferredWidth 贴文末 09-15 终版判定「格子对不上」真因=已挖空格无标记（桥读 pit 528×533=5×5 而剩 6 盖板）→ 每格 Pit 子节点在 isDug&&!isBlocked 时显示（sprite 随地形皮 mPitSkinSprite，Terrain.SwapPitAsync 同步）8250b448b9c |
| 工具竖栏 ToolCol | 铲(红点白数字计数；点击无铲→获取途径窗/有铲→道具详情；ObtainID 已改 100572→弹能量铲直售包 13701)→探测仪→挂机，槽高 160，图 100/80/76，底板 icon_frame 110，标签 30 粗米白描边 | 消耗品计数要挨着棋盘 | 探测仪计数无道具字段；炸弹/火箭/鞭炮槽无代码；M38 两张图 09-15 修「能量铲 ICON 错」：真因=Img_NumBg/Txt_Name/IconFrame 等 9 个手写 RT 块缺 `RectTransform:` 类名行→Unity 默认 100×100 居中（红点变大红盘盖图标），43cc70cadee 补齐；tool check() 已加校验 挂机「奖励已满」态：Img_RedDot(hongdian 30@(44,-16)) + Txt_Name 切 key TXT_ActvDigKeys_IdleFull（配置 MR feature/digkeys-idlefull-text，缺 key 退回「挂机」） |
| 首关引导 | UIDigKeys.Guide.cs 复用 Quarantine 引导件，PlayerPrefs 按活动记 | P2 首关免费+手指 | — |
| 特殊地形 | UIDigKeys.Terrain.cs 按路径换 bg_special(v2 新图)/pit_special(meta 补边距) | 图齐代码没切 | — 09-15：奖励关(LevelType 2)也切皮；**pit_special 实体边界比 pit_normal 顶低 9px/左右内缩 2px → 共用 PIT_PAD 后金色盖板显得上偏**，已把 special 实体区重采样贴到 normal 同像素范围 44292e8af55（原图备份 scratchpad/pit_special_before_refit.png）；判法=PIL alpha≥200 bbox 对比两张坑图 09-15 终版：pit_special = pit_normal 用 x3_sprite_recolor 色相 0.10 重着沙金（几何完全一致，盖板不再偏位），v1 重贴版留 scratchpad |
| 奖励关入场弹窗 | UIDigKeysSurprise 接上，切关后 levelType==REWARD 弹，铺 FreeRewardID | P2 有独立弹窗 | **服务端无 FreeRewardID 发放**（力总） 09-15 v2：补 Card=slotbar_frame 900×560 + bg 压暗 .72、Ribbon→anniu3_orange 560×96 顶边、Txt_Desc 28 米黄描边、RewardRow 不控尺寸 0.7、BtnNext 绿钮→CloseSelf；⚠️ 奖励关 FreeRewardID 全空+服务端无发放 → 奖励行必空，描述「赠送您以下奖励」暂对不上，待配置+力总 |
| 关卡奖励预览 | 单滑动列表：行 190、六行/屏，状态勾·关号·宝物图 140+名 38+规格 28·奖励 200×0.58 居中·右上 TagRow(特殊地形/当前 并排)·特殊地形整行橙底 row_bg_special·表头 32/28 描边·打开滚到当前关 | UX 诊断 7 问题 + 用户逐轮调 | — |
| 目标槽占格提示 | Board.cs ApplyShapeHint：底层填充格 ShapeHint(SiblingIndex 0) + **顶层 2px 空心边框 ShapeHintTop(LastSibling，只描占用格)**；格边按槽可用区 78% 自适应 12~60 | 用户实机「潜艇有格子罐子没」= 竖 2×1 两格藏在 110px 图后；顶层描边任何形状可读 | — 09-14 MCP 实机截图已验（KB 12_实机验证截图）；同帧发现「探索目标」标题不显=TFWText m_Enabled=0，448818db980 已修 09-15 v2：用户「叠一起看不出/1×1 像BUG」→ 可用区 92%、格边上限 80、**宝物图缩进包围盒 80%（FitIconToFootprint）**，cb11275de3d 已推（侧工作树推送，本地 80bd6fa 同内容待去重）；待实机复核 09-15 v3 修「图变小点」：**宝物 DK 是 200×200 正方画布、物件只占一条（Treasures/151105465 潜艇 93%×30%）**，按包围盒 preserveAspect 会缩到短边 → 改正方形边长=footprint 长边×0.9 + 随 rotate 转（与棋盘 DigIcon 同规则）c57de2e3f86 09-15 v4 用户定：**包围盒内不占用的格不画**（L 形缺角留空），只画占格+顶层描边 6e32646cb80 v5：描边层 SetSiblingIndex(1) 垫到 Icon 下，宝物图最前 v6：未获得 icon.color=(0.42,0.42,0.42)+灰材质、已获得白（用户：缺两态） |
| 挂机弹窗商店钮 | UIDigKeysIdle.prefab Root/Card/BtnShop：图=Activity/img_Activity_yjrq_shop（金色小摊）120 Simple 等比；Txt_Shop(key TXT_ActvDigKeys_ShopEntry) 白 26 粗描边挂钮下 BestFit 16~26；旧无人机 Icon 隐藏；点击仍 WndMgr.Show<UIDigKeysShop> | 用户指定「兑换」图并要文本；原深色字压深板隐形 | — ☠ 09-15 补：根 Image 原是 alpha 0 点击板，换图后必须把 m_Color a 置 1 才显示 f5dc983f9cf 挂机弹窗：进度满 Txt_Bar 显示 TXT_ActvDigKeys_IdleFull；Title 换 toumingwenzidi02 蓝色纯底带（用户：不要带线） |
| 礼包配置 | Pack 13701 锚点档(type30) / 链式 208501-07 + ChainPack 859 挂 108501 / 成就 208511-16 + AchievePack 121(UnlockType 3 槽位 5-25 关) IsOn 1、112 关；Reward 85306/85311-26；ItemObtain 100572；全新建不改老行；数值=P2 三表原值（KB 11_）；MR !731 已合 | 用户：按 P2 数值、先锚点后全建、成就开除涂饰 | 121 Icon/108501 ActvIcon·ActvImg 占位待美需；账号经验/自选宝箱未搬 |
| 通关结算弹窗 | UIDigKeysResult：WinBg=MechaMain/img_mecha_window_inner_bg2 九宫 900×800；标题牌#15 压顶边+42 粗米白描边；卡 280×293 内板，图 140，名 28/磨损值 32 粗描边(米白/米黄)，新纪录=anniu3_orange 橙牌；Divider=img_dungeon_list_bg_deco；BtnNext=anniu3_geen「点击继续」→CloseSelf；提示 24 收窗内 | 用户 09-15「没包装/字色不对/框体简陋」，L1_game_ux 诊断 7 问题见 KB 14_UX诊断_通关结算弹窗 | 磨损值无标签 key；无品质光；实机截图待通关补 磨损值标签 key TXT_ActvDigKeys_Fray「磨损值 {0}」16 语已提 gdconfig **MR !736**（worktree C:/X3/gdconfig-digfray, feature/digkeys-fray-text）；客户端缺 key 退回裸数字 09-15 v2：窗体=img_Activity_digkey_slotbar_frame 九宫 900×860、标题牌收进框内 (450,-96)、Divider 关、Txt_TapHint 关、BtnNext (450,-750) a843c5177de ☠「多了未知 ICON」= `mRewards.Add(templateGo)` 把带默认图的道具模板算成一格，改 templateGo.SetActive(false)；标题=anniu3_orange 实心橙 560×96；RewardRow ChildControl 关+0.7 缩；x3-media 任务 20260915-163501-0987 在出科幻窗框 → KB 06_AI包装素材/结算弹窗框_20260915 标题去橙板改用新窗框顶部承接板、Txt_Title 52 粗；奖励模板 mRewardTemplateGo 铺完再 SetActive(false)（容器克隆会重激活模板） |
| 探索目标选择弹窗 | UIDigKeysTargetSelect：弃 UIDigKeysTreasurePacking 装箱，等大卡 300×330 三列自适应居中（GRID_CARD_W/H/GAP）；卡=Img_Folder(slot_unknown 280×204)+Img_Icon 150+Txt_Nm 28 粗描边(名字恢复显示)+SelectedBg=Common/Bg_CM_Xuanzhong 九宫角框 304×228；BtnStart 680 宽+icon_radar 76 | 用户 09-15 给 P2「探索目标」参考图要求整体重做；原版 2 列大方块无名字 | 未实机验（用户退 Play 中）；Txt_Sz/ShapeMini/Tag_Must 仍隐 v2 1a570641675：卡片底板=inner_bg2 九宫（原白块=SelCard 根 Image 无 sprite 且 BindData 置白）；TopFrame=slotbar_frame 1040×250 收标题牌(chouka 蓝牌 600×130)+描述；标题 40/描述 26/探测仪计数 26 全改米白或米黄粗描边；SelList (540,-1090) 1008×1320 |
| 结算弹窗标题 | 「恭喜」=ActvDigKeys/img_Activity_digkey_title_orange（chouka_bg_title_1 用 x3_sprite_recolor 色相 0.075 重着橙）压窗顶边 (450,-14)、Title 末位子节点在框之上 | 用户：橙色横幅、底板顶在上面 | — |
| 图鉴 UIDigKeysAtlas | 09-15 按 P2 重排（同事 zhouyaoxu 09-11 版之上）：Tab0/1 (321/759,-235) → GridWrap (540,-700) 880×830 → Detail (540,-1335) 880×430（Img_Big 220 左@190、Txt_Nm 36 粗描边/Txt_Desc 26 米黄/Txt_Rec 28 粗描边 右@600）→ Mile 不动；AtlasItem 新增 Img_Sel=Bg_CM_Xuanzhong 九宫 stretch+16，CellItem.SetSelected/Cfg，OnCellClicked 逐格切换 | 用户给 P2 图鉴参考：板在前、详情在侧、选中有描边 | 全服记录无数据源未做；描述字段无数据源（Txt_Desc 置空） v2 45735fad0b6：GridWrap 换 slotbar_frame 蓝框（inner_bg2 发闷）、Txt_Rec (600,-205)、Txt_MileTitle 隐（压里程碑图标）、Img_Sel inset -6；用户仍评「坨屎」，待下一轮对照 P2 再改 |
| 弹窗窗框(结算/奖励关) | ActvDigKeys/img_Activity_digkey_popup_frame.png = x3-media 任务 20260915-163501-0987 alt1 裁 bbox 缩 800×884，九宫 L96/B97/R96/T194（顶部承接板不拉伸）；Result Card 900×880 Title(450,-96) 520×84 / Surprise Card 900×640 Ribbon(0,-70)；原图+raw 在 KB 06_AI包装素材/结算弹窗框_20260915 | 用户：恭喜框走 x3-media 重出、要 X3 包装+科技感，选 alt1 | — |
| 文本口径 | 全部 builtin 粗体米白深棕描边；计数=红点白数字 | 用户要复用 X3 | — |
| 提交状态 | **09-14 已推 client dev_festival 51ea09c7744**（rebase 过同事特效批次；prefab 冲突并集法）；礼包配置 MR !731 已合 gdconfig dev_festival；导表 #3478 绿 | — | bg_normal.jpg 09-11 来源不明未推；`.before_*`/两张未引用 icon png untracked；client `stash@{0}: autostash`=旧本地 bytes |

## 🔧 主界面结构体检（2026-09-14，dev_festival 实机截图 vs 标准活动页「最佳酒馆」UIActvScoreTemplate）
- **活动名掉了根因**：prefab `UIDigKeys.prefab` 的 `Root/TopBar/Title` 节点 `m_IsActive=0`，代码 `Auto_UIDigKeys` 绑 `Title/Txt_Title` 并由 `SetActivityBaseInfo` 填 `cfg.ActvName`（108501 已配「异星探索」）——数据都在，纯 prefab 节点关着。描述同理：prefab 没 `Txt_Desc` 节点、代码没传 desc，ActvDesc 已配。
- **标准顶栏契约**（UIActvScoreTemplate/Root/Animation/Top）：txt_title(23,-65,700×80) → Time(23,-105) → txt_desc(23,-165,700×206) 左对齐一列，右侧留立绘；挖孔现状 Countdown 在 (191,-135) 单独飘。
- **空白带根因**：`BoardZone` 固定 1080×980 锚左下 + 棋盘格 `CELL_SIZE=92f` 常量（Board.cs:84），4×2 小关只占 368×184，插槽条底到棋盘顶空 ~200px。
- 节点契约 8 条=`KB\产出-数值设计\X3_挖孔搬运\08_主界面结构体检_20260914.md`。**09-14 已落地 #1-#7（工作区未提交，dev_festival）**：prefab 顶栏三行(Title 开+匾图关/Countdown/新 Txt_Desc；字体样式=克隆 UIActvScoreTemplate/Top 的 txt_title 52粗+BetterOutline+金渐变、txt_desc 36 BestFit+描边、Time 32粗金)、HudRow→-396、SlotBar 1024×240、关卡匾+消耗匾并进插槽行右侧、BoardZone 上下拉伸锚(顶-720/底距底570)；代码 UIDigKeys.cs 传 desc、Board.cs 格边 mCellSize=clamp(min(可用宽/列,可用高/行),64,120) 替代 CELL_SIZE=92 常量。**#8 底栏改道具栏没做**：客户端无炸弹/鞭炮/火箭任何代码。
- 验证：Roslyn 单编 GameMainLogic 0 个 DigKeys 错误（工具 KB/方法论/tools/x3_client_csc_check.py）；Unity 有没有吃到外部改动看 Editor.log 的 Start importing + ScriptAssemblies dll mtime。⚠️同 prefab 有别人在途改动（IconFrame/BtnAchieve/BtnBattlePass 隐藏），提交前对一下。
- **用户实机反馈两轮（09-14）**：①初版「还没之前那个好」②具体=蓝色探索目标框太小(140→放回240)、活动名字体格式对不上标准页(→克隆标准页三组件)。教训：**对齐标准页不只对位置，字体/描边/渐变组件要整块克隆**；**竖屏小棋盘的空白是结构性的（8×8 预算 vs 4×2 实占），挪布局挪不掉**，8×8 在 1920 高下现只剩约 65px 格边，与「蓝框要大」直接冲突，待用户拍。
- 09-14 第三轮（用户建议）：底栏 BottomBar 240→180 高、中心 450→340（距底 250..430），5 个按钮 LayoutElement PreferredHeight 240→180、Icon 96→80、标签上提；BoardZone 底沿跟到距底 430，8×8 在 1920 高下格边约 84px。⚠️「卡编译」实为别人 14:15 新建的未跟踪文件 Assets/Scripts/Entity/Player/Activity/ActivityMeta.FlashSaleBubble.cs 缺 `using cspb;`（ActivityItem 在 cspb），非挖孔文件，未替人改。
- 09-14 走 L1_game_ux 诊断现版 v3 → 产物 KB/产出-数值设计/X3_挖孔搬运/09_UX诊断_主界面现版vs建议版_20260914.html（现版 7 问题 + 建议版五区结构 A头/B入口/C目标/D玩法/E工具 + 分区像素预算 + prefab 节点对应）。核心结论：**空白问题的根因是把文字区和系统入口塞在玩法区上方，而不是格子大小**；建议格边回常量 92、描述进规则弹窗、铲/探测仪计数下沉到棋盘下工具区、图鉴上移入口条。用户 09-14 追加方向：**工具区改竖排贴右缘（宽 120，与棋盘区同顶），底部功能栏取消，省下的 120 高全给玩法区**（D 区 1171 高，8×8 格边 92 不缩；**用户二次纠正：玩法区不切宽、保持 1080，工具栏是 BoardZone 的子节点浮在右缘 960–1080，棋盘仍按中线居中，8×8 右缘 945 与栏留 15px**）。HTML 已按此更新为建议版 v2，含 prefab 节点对应（BottomBar→ToolCol 竖布局，ResShovel/ResRadar 挪入激活，BtnAtlas 上移 HudRow）。待用户拍板后按此动 prefab。
- 09-14 工具栏 ICON 标定已并入 09_UX诊断 HTML 末段（真图 base64 内嵌）：底板 icon_frame 180→110、铲 icon_shovel 98→80（⚠️现 prefab ResShovel/Icon 错指 icon_pack）、探测仪 icon_radar 134→80、挂机 icon_idle 134→76 + Main/img_Main_progressbar_1 172→124 环；计数胶囊 72×30 用 cnt_shovel/cnt_radar；槽高 154、栏宽 120。**炸弹/火箭/鞭炮 X3 仓内无图**：P2 IconUsedilei 可直搬当炸弹，IconUseRocket 是横向 512 图需重出，鞭炮需新出美需。
- **09-14 建议版 v4 已落地工作区（未提交）**：prefab=A 头部(活动名 560 宽左/倒计时右锚 -271/规则钮同一行 y=-144，Txt_Desc 隐藏) · B 入口条 HudRow y=-270 宽 1080 间距 6，排名卡 380，BtnAtlas 从底栏挪入末位 · C 目标区 SlotBar y=-457 高 180，LvBadge/TerrainTag 探到右侧，CostTip 隐藏 · D BoardZone 顶 -559 底贴页签栏 219 · E BottomBar→改名 ToolCol 挂 BoardZone 子节点、锚右上 120 宽、Horizontal→VerticalLayoutGroup(guid 59f81469…)，顺序 BtnShovel(原 TopBar/ResShovel 重组：icon_frame 底板+icon_shovel 80+计数胶囊 cnt_shovel+Txt_Num+右上 Txt_Plus+标签 key TXT_Item_Name_8501001)→BtnRadar(ResRadar/Txt_Num 挪入先隐藏，探测仪无道具字段)→BtnIdle→BP/Achv 隐藏。代码=Auto 路径改 HudRow/BtnAtlas 与 BoardZone/ToolCol/*；Board.cs 格边回常量 92（保留按 zone rect 居中）；UIDigKeys.cs 去 desc、BindToolCol/RefreshToolCounts(CostItem→StorageMeta.GetItemNum)+OnStorageChanged/OnEndowReward 双路径。Roslyn 单编 DigKeys 0 错。
- **文本口径（用户要求复用 X3）**：扫 Activity+Public prefab 统计得 X3 标签=内置字体 粗体 米白(1,0.96,0.91) BetterOutline 2~3；数量=36 粗 (0.976,0.933,0.843) 描边(0.27,0.157,0.075) 3（UIItemTemplate/txt_count）。已套：图标标签 30 粗、槽内计数 26 粗、关卡号 40 粗白+标题描边、探索目标竖标 28。P2 带来的 25~28 号浅蓝无描边全清。
- 美需台账追加 M38（火箭/鞭炮工具图标）M39（小关地表铺底图）；M37 被主城特效二期占用别撞号。
- 09-14 15:30 Unity 真编译报 `UIDigKeys.cs:103 CS0104 EventTriggerType 二义（TFW vs UnityEngine.EventSystems）`，Roslyn 单编没拦到 → **x3_client_csc_check 只能兜「缺符号/语法」，命名空间二义要以 Unity 为准**；修法照仓内 Board.cs 用全名 `TFW.EventTriggerType`。已修，Unity 15:40 重编通过（无 error CS，GameMainLogic.dll 15:40:09）。
- 09-14 v5（用户看实机后）：目标区 SlotBar 放大 2.5×（1060×350，顶沿仍 -367，中心 -542），插槽格 105×70→180×110，竖标 36 粗，关卡匾 260×86 字 48；**奖励预览从入口条挪到关卡匾右侧做纯图标**（BtnPreview reparent 到 BoardZone，(477,187) 96 图标，标签/底板隐藏；Auto 路径改 Root/BoardZone/BtnPreview）；入口条剩 5 项恢复排名卡 414/间距 10；BoardZone 顶 -729、fallback 高 972（8×8 仍放得下）。prefab 改造改用 KB 工具 x3_prefab_yaml_edit.py（修了 self.path 撞方法名的 bug）。
- 09-14 v6：关卡匾挪到目标框右上角 (384,303)，地形标签在其下 (384,225)；奖励预览换 X3 标准礼盒图 `Activity/img_turntable_icon4.png`（即公共按钮 `Button/UIBtnGift` 的图，168 圆盘金礼盒，无文字）150 尺寸收进框内右下 (439,118)；插槽区 520 宽。⚠️v6 认错图：UIBtnGift/img_turntable_icon4 是金礼盒「礼包」入口，**不是**奖励预览。
- 09-14 v7（用户指正）：**X3 标准「奖励预览」按钮 = `BlackMarket/img_bm_anniu_jiangli.png`（124×124 深棕圆盘+浅棕礼盒，UnityEngine.UI.Image）+ 下方 Text key `Text_Explore_Troop_Reward_Show` 28 粗描边**（范本 `Activity/UIActvExercise.prefab` Root/Animation/Top/Reward，UIActvIdle/BtnReward 同图）。挖孔里只用图不用字，110 尺寸，紧跟关卡匾右侧同一行：匾 (262,303)、图 (459,303)、地形标签 (262,225)。查「XX 活动那个按钮是什么图」的正路：ActvOnline 名→ActvType→ActivityConst 常量名→grep UI 脚本→prefab→dump 节点 sprite。
- 09-14 v8：奖励预览图标**进关卡匾框内**（BtnPreview reparent 到 LvBadge，锚右中 (-58,0) 92；Auto 路径 Root/BoardZone/LvBadge/BtnPreview）。匾 `img_Activity_digkey_title_bg.png`（336×120 无九宫）→ meta 加 spriteBorder 40/20/40/20、Image 改 Sliced，匾拉到 380×86 (324,303)，Txt_LvNum 收到左 270 宽。改 .png.meta 的 spriteBorder 要 Unity 重导入才生效。
- 09-14 v9（看 P2 录屏 MuMu VideoRecords/Age of Apes(4).mp4 后）：P2 第 1 关=免费引导关（手指指格、消耗 0），通关「恭喜」结算送 20 铲，第 2 关起消耗 1。X3 对照：**配置已对齐**（850101 CostNum=0；Reward 85011=能量铲 8501001×20，结算弹窗 UIDigKeysResult 会铺出来），**缺的是引导** → 新增 `UIDigKeys.Guide.cs`（partial）：复用检疫件 `Quarantine/UIQuarantineGameGuide.prefab`（遮罩挖洞+手指，UIMechaSpecialInspect 同法复用），Level==1 且未挖且 PlayerPrefs `DigKeysFirstDigGuide_<activityId>` 未记 → ShowForcedClickGuide 指有效区中心格；首个 DigAck 收起并记；OnHidden 销毁。钩子在 Board.cs RefreshBoard 尾 / OnDigKeysDigAck 头。
- 「探索目标」标签：key `TXT_ActvDigKeys_SlotLabel` cn.bytes 里有值，竖排 72×240 实机就是不显示（原因未深究）→ 改成框内左上横排标题 (36,-40) 300×44 32 粗、Overflow 全开，插槽下移 22。
- 未加「一开始就送铲」：开活动即发铲要改服务端 ActivityMeta.DigKeys（现无初始发放逻辑），首关免费+通关送 20 已够用，待用户拍。
- 09-14 v10（用户指 P2 特殊地形有整套皮）：X3 图齐（`ActvDigKeys/img_Activity_digkey_bg_special.jpg` 沙金全屏 1080×1920、`pit_special.png` 沙坑）但代码只切了标签 → 新增 `UIDigKeys.Terrain.cs`（partial）：`ApplyTerrainSkin(levelType==LEVEL_TYPE_SPECIAL)` 在 RefreshBoard 的 EnsurePit 之后调用，用 `ResourceMgr.LoadSpriteAsync(this,path,GetCancellationTokenOnHide())` 按路径换 Root/bg 与坑底 Image（bg/pit 没登记 DK，纯代码 DK 进不了白名单所以走路径）；状态缓存+序号防旧加载覆盖；OnHidden `ResetTerrainSkin()`。pit_special.meta spriteBorder 0→28/37/40/36 与 normal 对齐（PIT_PAD 常量依赖）。
- 09-14 特殊地形背景重出：x3-media task 20260914-163741-7b6a（gpt，ref=现役 bg_normal 画风锚 + 旧 bg_special + P2 截图氛围）→ 两张候选 `KB/产出-数值设计/X3_挖孔搬运/06_AI包装素材/特殊地形背景_20260914/img_Activity_digkey_bg_special_v2[_alt1]_1080x1920.jpg`（v2=顶部暗岩壁收口/更「坑」；alt1=更亮更开阔）。**未替换仓内图**，等用户挑；替换=覆盖 `ActvDigKeys/img_Activity_digkey_bg_special.jpg` 即可（代码按路径加载）。流程验证：worker 提交后交还 grfal id → 主 agent `poll_grfal.py` 后台轮询 → 主 agent 收尾 crop/终态/history（15l 路径跑通）。
- 09-14 关卡奖励预览屏 UX 诊断 → `KB/产出-数值设计/X3_挖孔搬运/10_UX诊断_关卡奖励预览_20260914.html`：现版 7 问题（表头孤数字/行只画规格+通用图标/无三态/当前标位置差/无里程碑/无特殊地形预告/无空态），建议版=进度条+已通关折叠+三态行「宝物(DK+TxtName+Shape 点阵)→通关奖励」+里程碑行(AchievePack 门槛)+特殊地形角标(RewardWindow)，**不需要新配置字段**，需 3 个新文案 key；节点契约表在 HTML 末段。待用户拍板后动 UIDigKeysPreview prefab/代码。
- 09-14 v11 落地：①特殊地形背景已用 v2 替换 `ActvDigKeys/img_Activity_digkey_bg_special.jpg`（旧图留 `.before_20260914-1710.jpg`）。②关卡奖励预览按「一个滑动列表」重做：PvRow 86→120，行=Img_State 勾(已通关)·Txt_Lv 36粗·Img_Treasure(TreasurePool 首条→Treasure.DK)+Txt_Treasure(TxtName，多条加 ×n)·Txt_Meta(TXT_ActvDigKeys_LevelMeta 规格+消耗)·RwRow·Tag 当前(右上)+Img_CurFrame(Bg_CM_Xuanzhong 四角框)·Tag_Special(克隆 Tag，key TXT_ActvDigKeys_TerrainTag，RewardWindow 非空)·已通关 CanvasGroup alpha .55；表头 Txt_Count=「关卡 N / 总数」；打开 ScrollToCurrent 按 表头+行高+间距 算偏移（LoopScrollRect 只当普通 ScrollRect）。零新增文案 key。③奖励关入场弹窗接上：`UIDigKeysSurprise` 从空壳改成 UIBase<UIDigKeysSurpriseData>，铺 Level.FreeRewardID 预览（同 Result 的 UIItemTemplate 运行时加载法）；触发=Board.OnStageResultDismissed 切关后 levelType==REWARD，同 levelId 只弹一次。**⚠️服务端无 FreeRewardID 发放逻辑，弹窗现在是预告不是到账，要力总补**。
- 09-14 v12（实机反馈「一屏 10 条太多，6 条」）：PvRow 120→190（PvBody 1330 高 ≈ 表头+6 行），元素 ×1.6：勾 60@52、关号 52 粗 110×70@135、宝物图 156@280（v12b 再放大）、名 38 粗 330×52@(540,32)、规格 28@(540,-34)、RwRow 200×80@740 且 localScale 1.7（v12b）（UIItemTemplate 自身尺寸固定，靪缩放放大）、两角标 170×44 字 26 @(-92,±66)。弹窗尺寸不动。ScrollToCurrent 读模板 rect 高，自动适配。
- 09-14 v12c（实机：奖励图标压到宝物名）：行 867 宽横向分区定稿 = 勾@52 | 关号 90×70@135 | 宝物图 140@270 | 文字 240 宽@480(名 y32 / 规格 y-34，名 BestFit 24~38) | RwRow 170×80@750 scale 1.4、HLayout ChildAlignment=MiddleRight（多件向左溢出不越行右缘）。教训：嵌套模板放大要连着算它撑出去的实际宽度，1.7 倍把 200 宽撑到 340 直接吃掉文字区。
- 09-14 v12d：表头 Txt_Group→32 粗米白描边3（X3 列表分组标题口径，范本 UIActvHeroSecretList/title）、Txt_Count→28 米黄(0.96,0.92,0.81) 描边3，GroupHeader 40→56；Tag_Special 换橙色底板 CommonNew/img_cm_anniu3_orange（296×100，meta 补 spriteBorder 30/22 走 Sliced）挪右上 (-100,66) 180×48 白字，Tag 当前让到右下 (-100,-66)。
- 09-14 v12e（用户：奖励 ICON 再 1.5 倍+居中）：根因=RwRow HLayout ChildControlWidth/Height=1 把 UIItemTemplate（原生 200×200）压到 ~55；改 ChildControl 关、ChildAlignment MiddleCenter、RwRow 200×200@760、localScale 0.58 → 约 116px。☠教训：嵌套公共模板显示偏小先查父布局的 ChildControl，别一味加 scale。
- 09-14 v12f（用户纠正：是特殊地形整行底板变橙，角标不变色；当前/特殊地形都挂行右上并排）：新增 sprite ActvDigKeys/img_Activity_digkey_row_bg_special.png（由行底板 MechaMain/img_task_ card_siren_bg_content 600×147 色相定橙 0.075、S .78、V×1.75 生成，meta 克隆改 guid、spriteBorder 24 同源）；PvRow 首子 Img_RowSpecial 铺满九宫默认隐藏，代码按 RewardWindow 非空显示；Tag_Special 底板恢复 button4 蓝绿；新增 TagRow（右上 (-14,66) 420×48，HLayout MiddleRight 间距 10、ChildControl 关）挂 Tag_Special+Tag 各 180×48，代码路径改 TagRow/Tag、TagRow/Tag_Special。奖励 ICON 用户已认可。
- 09-14 v13（主界面两处实机反馈）：①铲子槽=计数胶囊(-103)与标签(-88..-124)重叠、铲图 80 偏小 → 三个工具槽 LayoutElement 138→160，标签 y 18(-124..-160)，计数/小铲图 y -94 进底板下缘，铲图 100，Txt_Plus (46,-10)。②目标插槽右下「两个小红点」=ApplyShapeHint 的宝物形状点阵按老 105×70 槽写死 TILE 10/STEP 12，槽放大后缩成点 → 改按父 GridLayoutGroup.cellSize.y 自适应（TILE=槽高 14% 夹 [10,18]，STEP=+20%，MARGIN=6%）。
- 09-14 v13b（用户给红点数字参考）：铲子计数改 X3 标准红点样式 = CommonNew/img_cm_hongdian(40×40) 46 尺寸贴底板右上 (42,-14) + Txt_Num 白 24 粗居中叠其上（描边关）；Img_CntIcon 隐藏；Txt_Plus 让到右下 (44,-96)；代码去掉 0 变红逻辑。**X3 计数角标口径 = 红点+白粗数字，别自造胶囊**。
- 09-14 v13c（用户：去掉「+」，没铲子点击弹获取途径）：Txt_Plus 隐藏；OnBtnShovelTrigger 改为 num<=0 → UIHelper.ShowItemObtain(ItemUtils.NewItemID(CostItem,White),1)（X3 标准获取途径窗，优先活动窗内礼包 PackType=30，其次 Item.ObtainID，都没配则 PopItemObtainTips），num>0 → ShowItemDetailInfoByCfgID。⚠️能量铲 8501001 的 Item.ObtainID 有没有配要查，没配则弹的是「暂无途径」tips。
- ⚠️ 09-14 配置坑：Item 8501001 能量铲 ObtainID=100522 是「节日扭蛋币-赠礼包」(13031|13032|13033，图标扭蛋币) 的占位抄行 → 点空铲子槽弹出的获取途径内容错。**待用户定途径后在 gdconfig dev_festival 的 ItemObtain__ItemObtain.tsv 新开一行并把 Item.ObtainID 指过去**（候选：活动窗内礼包/挂机/通关送 20）。通用教训：接「获取途径」入口前必查该道具 ObtainID 指向的行备注是不是自己的。
- 09-14 v14（用户三条）：①目标插槽宝物下铺**占格底纹**（P2 同款）：ApplyShapeHint 从右下小点阵改为居中铺满槽内可用区(78%)、按形状行列自适应格边(12~60)、垫在 Icon 下(SiblingIndex 0)、占格蓝 (0.36,0.64,1,.55)/空格白 .10、单格也画。②礼包入口 HudRow/BtnPack/Icon → Activity/img_turntable_icon4（金礼盒，用户指定）。③开局剧情黄条：prefab 新增 Root/IntroGuide（全屏黑 .72 吃射线 + Ribbon=CommonNew/img_hs_bg_8 900×132 + Txt_Intro 32 粗深棕 BestFit + Txt_Tap key TXT_ActvDigKeys_TapContinue），Guide.cs 首关首次先弹黄条（文案=ActvOnline.ActvDesc，零新 key），点任意处关→再手指指格。
- **P2 配置仓在本机 = C:/Users/linkang/gdconfig（remote p2/gdconfig，master）**，fo/config/activity_package.tsv / event_hole_digging*.tsv 都在；之前 memory 只写相对路径找不到。
- 09-14 v15 礼包锚点档已落配置（**worktree C:/X3/gdconfig-digpack，分支 feature/digpack-anchor，本地 commit 未 push**）：Pack 13701（PackType 30 活动窗内礼包，ContentID 8501，Price 105=$4.99，Content 85306，BuyCount 1，Icon DK_img_Activity_digkey_icon_shovel，Name 能量铲补给，GuildGift 202 对位 P2 联盟礼物2）；Reward 41003742 组 85306=能量铲×30；ItemObtain 100572 type10 Value 13701；Item 8501001.ObtainID 100522→100572。数值依据 KB 11_挖孔礼包数值（P2 直售 7 档/成就 6 档全表）；备份 KB 礼包锚点_备份。**下一步=push feature 分支 + jolt_verify --code-branch dev_festival + MR 到 dev_festival**（配置仓 df 走 MR）。⚠️ActvOnline 108501.ChainPackID=463 是「航海之路 活动豪礼」占位抄行，礼包入口点开是航海之路的链包，待换。
- 09-14 v16 占位全新建（用户：别改老行）：worktree feature/digpack-anchor 第 2 个 commit——链式直售 7 档 208501-07（P2 数值，GuildGift 按价位 201/202/203/204/205，49.99 与 99.99 同 205，表无 206）+ ChainPack **859 异星补给** 挂 108501.ChainPackID（463→859）；成就 6 档 208511-16 + AchievePack **121 staged IsOn=0**（UnlockType 4 常量客户端未补、老行 112 仍开）；Reward 85311-85326。**配置改不了的占位**：108501 ActvIcon/ActvImg 借马戏图、AchievePack Icon 借大富翁 → 美需。备份 KB 礼包锚点_备份/功能2 + 脚本 build_digpacks.py。下一步：push + jolt_verify --code-branch dev_festival + MR。
- 09-14 v17（用户：成就要开，按 P2 数值除涂饰）：**服务端挖孔成就解锁复用 UnlockType=3 槽位**（CheckAchievementPackUnlockByDigKeys 按 stageReached 判，注释明写），客户端只显示参数 → 不用补 DIG_KEYS_STAGE 常量（memory 旧结论作废）。121 UnlockTypeList 4→3、IsOn 1；老 112 IsOn 0（唯一动的老行字段）；成就档 GuildGift 201-205。**未搬**：P2 成就档的账号经验、2026情人节自选宝箱（X3 无同款；候选 4302 养成材料自选宝箱待拍）；涂饰按用户口径不搬。第 3 个 commit 在 feature/digpack-anchor。
- 09-14 v18 收口（用户：发铲子 + 全推节日分支）：①本地服 3080 `x3_gm.py "!gm @29002 additem 8501001 200 0"` → curCount 200。②配置：feature/digpack-anchor 4 提交（含 09-11 遗留未提 MR 的 080d498a「接入大富翁标准礼包模块」）→ **MR !731 已合入 gdconfig dev_festival（0eec1272）**，jolt #3478 SUCCESS 且按流水线把 bytes 推到 client dev_festival 2651c0498e8。③客户端：我的 19 个文件一条提交 **51ea09c7744 已推 client dev_festival**（rebase 过同事 296eb198c1e 特效批次 + 11506ef6af3 铲子动效；`UIDigKeys.prefab` 冲突用并集法解，见 `KB\方法论\tools\x3_prefab_conflict_union.py`；Board.cs 文本自动合并、Roslyn 校验 DigKeys 0 错、同事特效路径 Root/BoardZone/{DigAnim,ToolFx}、Root/FxRadar 在合并树里齐）。④本轮新增：目标槽占格底纹加**顶层 2px 细边框层 ShapeHintTop**（用户实机「潜艇有格子罐子没格子」= 2×1 竖形两格全藏在 110px 宝物图后面，填充格只在 footprint 比图宽时可见）；挂机弹窗 `UIDigKeysIdle` 的 BtnShop 换 `Activity/img_Activity_yjrq_shop.png`（金色小摊，用户指的「兑换」图）120 尺寸 + `Txt_Shop`（key `TXT_ActvDigKeys_ShopEntry`「无人机补给站（商店）」已在 i18n）改白 26 粗描边挂按钮下方（原来深色 30 字压在深板上等于隐形）。
- ⚠️ v18 遗留（工作区未推、没动）：`ActvDigKeys/img_Activity_digkey_bg_normal.jpg` 09-11 被人换过（`.before_20260911-1625.jpg` 备份在旁，非本会话、来源没查到）→ 未纳入提交；两张 `.before_*.jpg(+meta)` 备份 + `img_Activity_digkey_icon_pack.png` / `icon_achievement_pack.png`（09-14 11:16 生成、无任何 prefab/代码引用）仍 untracked，删不删待用户；client 仓 `stash@{0}: autostash` 是 rebase 时同事/在途本地脏 ProtoGen bytes（与导表新 bytes 冲突，已按导表产物为准、旧的留 stash）。Unity 需回焦重编译（20:31 那批 CS0117 是 stash 期间 BubbleTipsConst 被暂存造成，已还原）。

- 09-15 ✅ 黄绶带去 P2 感：结算 Root/Card/Title、奖励关 UIDigKeysSurprise Root/Ribbon、开局 Root/IntroGuide/Ribbon 三处 `img_hs_bg_8` → **`Gacha/img_chouka_bg_title_1`（用户从 36 张候选对照图选 #15）**，Simple+等比，高=宽×208/964，文本收进牌面中段（inset 34%/58%）；2b74ef2a3d7。候选/效果图在 KB `13_横幅候选_20260915/`。同批修 `Assets/Editor/UITools/SaveData/UIDigKeys.asset` 6 条旧 Path（612ccfb1dba）。

- ⚠️ 09-15 发现 worktree `C:/X3/gdconfig-digpack`（feature/digpack-anchor）被别的会话拿去用了（HEAD 变成 "Merge branch dev_festival into dev"，ahead 355），**别再往它上面提挖孔配置**；新配置一律新开 worktree（本次 gdconfig-digfray）。

- ⚠️ 09-15 宝藏图标全是文件夹占位：别的会话把 ActvDigKeysTreasure 换成 P2 40 件（DK_151106579~618），**client 没有这 40 个 DK 注册也没有 Treasures/1511065xx.png**，目标槽/结算卡/图鉴都会显示 slot_unknown 占位，不是我的改动；需该会话补 40 张图 + DK 注册（workflow_x3_dk_registration）。

- 09-15 用户给了 P2「恭喜」结算弹窗参考图（黄绶带+文件夹卡+NEW 角标+下方通关奖励+点击继续），归档 `KB/.../06_AI包装素材/P2参考_结算弹窗_20260915/`，说「等会参考」——下轮结算弹窗再调时对照。


## 09-15 晚批（用户实机四条 → 全推 dev_festival，最新 91f903c6c28）
- **目标槽"框只有一种"**：P2 每形状一个 `NewKeyIcon{n}` 预制（n=Treasure.UnityKey，1~15），Bg=BkgrideSlot 文件夹框随占格包围盒撑：格 100 → 框 +48/+66、上抬 5。X3 原来是 GridLayout 225×138 一张 `slot_unknown` 统一拉伸。改法：槽根 Image alpha 0，新增子节点 `SlotCell/ShapeFrame`（九宫 `img_Activity_digkey_slot_frame.png`=slot_unknown 缩 75%，边距 L72/B15/R16/T28），Board.cs `ApplyShapeHint` 里 TILE 连留白一起算（FRAME_PAD_X .48/Y .66），框 = hintSize+pad，最小 88×46，上抬 TILE×0.05，层序 ShapeFrame(0)<ShapeHint(1)<ShapeHintTop(2)<Icon。
- **磨损值标签**：P2 结算卡只有裸数 `0.6773`，「磨损值 {0}」是我加的 → ResultCardItem 回裸数；文案 `TXT_ActvDigKeys_Fray` 在 **MR !738 的分支上追加一笔删除**（5e900958，同 MR 里现在=加 IdleFull + 删 Fray）。⚠️ jolt 对该分支导表编译过，但流水线把 bytes 推 client dev_festival 时 rebase 撞车 FAILURE（#3504）；已重跑一次。
- **奖励行"珊瑚格"**：默认珊瑚=`UIItemTemplate` 模板本体图 `Components/icon_material_1`。模板留在 HorizontalLayout 行内被反复激活；`templateGo.SetActive(false)` 两版都没压住。终版：模板 `SetParent(行的父节点)` 挪出行外 + 铺完遍历行子节点非本轮 mRewards 的一律关 + 克隆逐格补 `localScale 0.7`（Utils.SetParent 会把克隆 scale 重置为 1，模板上的 0.7 从来没生效过）。Result/Surprise 两处同改。
- **图鉴 v3**：x3-media 三图落库 `ActvDigKeys/img_Activity_digkey_atlas_{page,board,sel}.png`（页框 1080×1440 九宫 L140/B150/R140/T250 顶部自带标题带正好压住 X3 顶栏+页签；面板 775×454 九宫 70 棋盘/详情共用；描边 320×314 九宫 70 → `AtlasItem/Img_Sel` stretch +24）。棋盘弃同事的 dim×dim 装箱（竖屏 4 列摆得稀稀拉拉），`Placement.cs` 改 4 列等大方格顺序铺，宝物图边=格×0.82×clamp(长边/3, .6, 1)。GridWrap 900×800@-750 / Detail 900×400@-1385 / Mile@-1705。**未实机验**（Editor 未进 Play）。
- P2 图鉴真源图 = `KB\...\04_老交互界面图\v86_图鉴界面.png`（横屏：左页签+棋盘剪影，右详情 名/描述/个人纪录/全服纪录/纪录人，底 收集进度）；P2 插槽/格图一览 = `06_AI包装素材/P2插槽图一览_20260915.png`（WYS_key*=老宝物图不是框；框=BkgrideSlot 138×83，格=Gride1 58）。

- 09-15 深夜批（→ dev_festival 205b809b02a）：①奖励关入场送 FreeRewardID（服务端 Resolver.EnterDigKeysLevel isReward 分支，cbd164b9302；本地 3080 已重编 Hotfix 并重启，cwd=GameServer/bin/Debug/net8.0，hotfix 真路径=该 cwd 下 Hotfix/Debug，build 产物在 Resource/Hotfix/Debug 要手拷）②图鉴：标题居中 X3 标准 52 粗白描边(匾图 TFWImage 关，有意)、页签白粗描边+未选浅青蓝、底栏抄福箱 OtherReward(等距 130/项、分段填充、道具格 y88/底板 y76)、格子=slot_frame 文件夹框+图 0.68、四周 24 内边距防描边被遮罩吃 ③成就礼包窗(UIMonopolyAchievementPkg 共用)挖孔分支：进度=已达普通关、标题/标签/横幅换挖孔 key（新 key TXT_ActvDigKeys_AchieveProgress 在 MR !738）、横幅 BestFit、横幅底图运行时换 img_Activity_digkey_achv_banner(x3-media 20260915-204923-7d0c) ④P2 新版图鉴左侧火箭/音乐徽章=宝物主题套切换，本地 P2 快照(bugfix 07-09)无此资源，X3 只有音乐套 40 件 → 内容量问题非 UI ⑤未解：奖励关棋盘截图#93「步枪压在盖板上」未复现，等全屏图。

- 09-16：①拉 df 最新 + 程序老哥(zhouyaoxu)数值版（100 普通关+15 奖励关+5 循环、成就礼包 15 档、里程碑 5 档、跨服榜 8 档），本地 3080 热更 6 表；⚠️成就礼包组 121 PackList 首项 208516($99.99) 对阈值 1 关，疑似顺序错位待确认 ②成就礼包窗(复用 UIMonopolyAchievementPkg)挖孔分支：标题=「再前进 N 关，可解锁成就礼包！」(阈值先取实例组、算不出按 Target==ContentID 生效组兜底；玩家实例仍绑老 6 档组)、横幅=活动名、进度=已达普通关、科技风横幅 img_Activity_digkey_achv_banner ③存钱罐窗(复用 UIMonopolyPigBanck)挖孔分支：文案 TXT_ActvDigKeys_PiggyDesc + 三张科幻皮运行时替换（img_Activity_digkey_piggy_{pig,base,hammer}，x3-media 存钱罐_20260916）；⚠️存钱罐数值链仍占位：服务端每通关入罐 100、客户端读大富翁 voyage 进度 0/10，待策划 ④图鉴：格=slot_frame 文件夹框+图 0.68、Content 宽钉视口、四周 pad 24、标题居中 X3 标准 ⑤P2 新版图鉴左侧火箭/音乐徽章=宝物主题套，本地 P2 无 ⑥GRFal 09-16 端点迁 /api/tasks，grfal-api 脚本已更新。

## 🎨 主题换皮耦合面清单（2026-09-16 实查 dev_festival，换任何主题都照这张表走）
**用户意向（09-16）**：把"异星科技"整套换成 **海底探秘（深海/航海海盗/海妖）**，背景改海洋、宝物全换海洋元素。**不做周年庆包装**（初问是周年，当场改口径）。

**结论：玩法逻辑与主题零耦合，换皮=换图+换文案，代码/关卡表一行不动。**
- **格子逻辑主题无关**：`ActvDigKeysLevel` 120 关只存 行/列/单格消耗/`TreasurePool`JSON/`ToolTrigger`/`BlockedCells`/奖励；棋盘上宝物只是 `Treasure.ID`(正值)+`Shape`(格偏移集)，工具是负值。`DigKeysAlgorithm.cs` 刻意零配置零 Meta 依赖（纯计算，server/client 共用）。⇒ **宝物 ID 与 Shape 不变，关卡表 100% 不改**。
- **图鉴逻辑主题无关**：`UIDigKeysAtlas` 遍历 `CActvDigKeysTreasure` 全表 → 按 `CollectionGroup` 分两页签(1=主线关掉落 28 个 / 2=奖励关·特殊地形·循环关掉落 12 个) → `Placement.cs` 4 列等大方格按 ID 升序铺，图按 footprint 长边缩放。收集态 = 服务端 `digKeysData.collectedTreasureIds`，**按 DK 聚合**（同 DK 变体算一个）。里程碑=ActvTask 阈值按全图鉴收集数（跨册统计）。⇒ **只换 Treasure 行的 DK + TxtName，图鉴自动跟着变**。

**耦合面只有三块：**
1. **背景/坑图 4 张**（`UIDigKeys.Terrain.cs` 硬编码路径，`Assets/Res/UI/Spirits/ActvDigKeys/`）：`img_Activity_digkey_bg_normal.jpg` / `bg_special.jpg`（全屏底图，normal=普通关、special=奖励关+特殊地形）+ `pit_normal.png` / `pit_special.png`（坑图）。**同名覆盖=零代码**。
   - ☠ 两张坑图 spriteBorder 必须一致(28/37/40/36=Board 的 PIT_PAD)，且**实体 alpha bbox 必须逐像素对齐**（09-15 踩过：special 顶低 9px/左右内缩 2px → 金色盖板显得上偏；终解=用 `x3_sprite_recolor` 对 normal 改色相出 special，几何完全一致）。
2. **宝物 40 个**：`ActvDigKeys__ActvDigKeysTreasure.tsv` 46 行(6 行表头+40 数据)，40 行 = 40 个唯一 DK，无变体行。每行要改 `DK` + `TxtName`；`ID/Shape/MinLevel/CollectionGroup` 全保持 ⇒ 关卡表不动。
   - 配套：40 张 **350×350** PNG 进 `Spirits/ActvDigKeys/Treasures/`（现有 57 张 P2 直搬图，在用 40 张=`151106579~618`）+ DK 注册（`Assets/Editor/Config/DisplayKey/Display_Other.asset` + `Res/Config/DisplayKey/Path_Other.asset`，数字 key=全局max+1，见 [[workflow_x3_dk_registration]]）+ 40 条 i18n × 16 语。
   - ☠ DK 图是 **350×350 正方画布（▲2026-09-16 实测订正，早前记的 200×200 是错值）、物件按自己 shape 的长宽比铺满**，代码按 footprint 长边铺正方形（`FitIconToFootprint`），出图要沿用这个画布规格否则棋盘上大小全乱。
3. **命名与 UI 皮**：i18n 共 **129 个 `TXT_ActvDigKeys_*` key，其中 ~19 个带科技主题词**（Title=异星探索 / PiggyDesc+ObtainID 的「能量铲」/ ShopTitle+ShopEntry=无人机补给站 / ShopTip=核心电量 / AtlasTitle=异星图鉴 / AchieveTitle / PackTitle / SelSub / BtnStartScanCost / ScanTip 等）+ Item `5304002`(能量铲)/`5304003`(核心电量) 名字与图标 + ActvOnline `108501` 的 ActvIcon/ActvImg。UI 皮=`x3t_*` 科技皮(MechaMain/ActvMecha/ActvKvk) 87 处 + `Spirits/ActvDigKeys/` 60+ 张专属包装件（雷达表盘/扫描线/无人机/青环/结算窗框）。

**⚠️ 认知纠偏**：dev_festival 上挖的东西**早就不是科技物件**，是 P2「新挖孔二期 4 周年」**音乐/摇滚主题**（重低音音箱/摇滚军鼓/霓虹键盘/演唱会门票/周年蛋糕/彩带礼炮/四周年纪念币）。"科技感"来自外层包装（活动名异星探索+科技 UI 皮+早期 10 个 demo 宝物 850201-231 天巡侦察蜂/等离子短剑，仍留在 gdconfig `dev` 分支的旧版表里）。⇒ 讨论换皮要分清"宝物内容层"和"包装命名层"。

**海洋主题可复用的 X3 现役资产**：`Spirits/ActvVoyage/img_Activity_Monopoly_deepsea_bg.png`(深海节大富翁底图)、`img_Activity_anniv_voyage_puzzle_bg_pirate.png`(海盗拼图底)、`Spirits/SirenTracking/`(海妖)、`Fish/ FishIcon/ StarFish/`(鱼类图标)。宝物 40 件建议走 x3-media 出图（规格见下条订正）。

### ✅ 海底探秘换皮·命名已拍板（2026-09-16）
**换皮清单唯一真源＝`KB\产出-数值设计\X3_挖孔搬运\15_海洋主题换皮清单_20260916.md`**（已挂 README 入口）。40 件宝物中英名一一对应 + 包装词终稿都在里面，跑图/改表/翻译全照它，别再另起一套名字。
- **用户逐条过完的「不用改」清单（别自作主张动）**：惊喜关卡 / 特殊地形 / 探测仪（4 处）/ 普通地形探索·宝藏地形探索两个页签名 —— 全留原文案。
- 包装词只改 7 条：Title=**海底探秘**、AtlasTitle=**海底图鉴**、ShopTitle+ShopEntry=**海港补给站**、ShopTip 核心电量→**打捞币**、PiggyDesc 能量铲→**打捞铲**、AchieveTitle/PackTitle=海底探秘…；另 Item `5304002`→打捞铲、`5304003`→打捞币。
- **省工点**：宝物图直接覆盖现有 `Treasures/151106579~618.png`（DK 号不变）⇒ 连 Treasure 表的 DK 列都不用改、省 40 个 DK 重注册，只改名字 key 的中文源。

### ☠ 实测订正：宝物图是 350×350 不是 200×200（2026-09-16）
`Treasures/*.png` 实测全部 **350×350 RGBA 透明底**，物件 bbox 严格按 shape 长宽比铺满画布：
`151106579`(3×3 音箱) bbox 331×241 / `151106603`(1×1 金币) 251×251 居中 / `151106611`(1×4 麦克风线) **339×36 极扁** / `151106613`(4×1 麦架) **52×334 极瘦**。
画风＝半写实 3D 渲染、低饱和、金属/磨损质感、柔和顶光＋青蓝发光点缀、厚涂、纯透明底、单体居中。
⚠️ 别再信早前 09-15 记录里的 200×200（那个值很可能是把 `UIItemTemplate` 原生 200×200 认成了宝物图）。

### 换皮类出图的两条通则（2026-09-16 归纳）
1. **换皮出图的画风锚＝被换掉的那张现役件本身**，不用另找锚。把原件当 `reference_images` 喂进去＋prompt 写明「只换题材配色、不换渲染语言」，比任何文字描述都准（同源 x3-media Gotcha 15z：不锚就跑成高饱和塑料色）。
2. **批量前先跑「极端规格」试点**：本批 40 件里最易翻车的是 1×4（339×36 极扁）和 4×1（52×334 极瘦）——模型会画成正常比例，然后被代码拉变形。试点挑覆盖最极端形状的 3-4 件，过了再批量，最多浪费 4 次而不是 40 次。

### ☠☠ 换皮出图第 3 条通则：风格锚会把「原件题材」一起抄过来（2026-09-16 试点实证）
上面第 1 条说「换皮出图的画风锚＝被换掉的现役原件本身」——但**锚的作用域必须显式限定在渲染语言**，否则模型连题材一起抄。
- **实证**：`850225 海盗金币`（原件=四周年纪念币，币面电吉他浮雕＋齿轮边＋顶部锁孔）→ gpt 主图**币面中央还是一把电吉他**，只加了船帆；alt1 才画对（锚＋双帆）。且**两张都抄来了原件的顶部锁孔**。
- **修法**：prompt 必加 `The reference image is for RENDERING STYLE ONLY - lighting, material, saturation, line weight. Do NOT copy its subject matter, emblem or any of its parts. Do NOT include any guitar / musical instrument / gear-teeth rim / keyhole / tech-glow from the reference.`，并逐件补一句「本件禁止出现的原件元素」。
- **验收**：换皮件必须**逐张与原件并排比对**，专门找「原件才有、新题材用不上的部件」（金币那个锁孔不盯着比根本看不出）。只看"画得好不好看"会漏掉。
- 与 [[feedback_reskin_no_invented_elements]] 互为镜像：那条禁「自创原品没有的元素」，这条禁「继承原品特有的元素」。

### ☠☠ 换皮出图第 4、5 条通则：叠加式抄袭 + 换锚（2026-09-16 金币两连废实证）
接第 3 条（风格锚会把原件题材一起抄）——实战发现光加否定词挡不住，还有两条：
4. **「叠加式抄袭」比整体照抄隐蔽**：`850225 海盗金币` alt1 远看是锚，**放大才看见锚是叠在原件吉他轮廓上的**（琴颈当锚杆、杆上带品丝横纹、琴头留在顶端）。我在 420px 缩略图上判了"合格"，被 worker 目检挡下并纠正。⇒ **验收换皮件必须裁局部放大到 ≥560px（`scripts/crop_inspect.py`），禁止只看缩略图**；重灾区＝「有图案的平面」（币面/盾面/旗面/书页），模型最爱在这类平面上把新图案叠在旧图案上。
5. **原件识别符太强时，风格锚改用「同批已通过的新件」**：原件的强识别符（吉他浮雕占满币面）作为参考图的视觉权重压倒一切否定词。改用同批已过的 `850201 沉船宝箱` 当锚 ⇒ 渲染语言一致 + 题材关联从源头切断。**批量正确顺序＝先出识别符弱的纯物件（宝箱/铁链/三叉戟）→ 用它们当后续所有件的锚**。
- 本批高危件（禁用原件当锚）：850225 金币(纪念币吉他面·已两连废)/850231(电吉他)/850212(麦克风)/850202(军鼓)/850227(音符徽章)/850240(吉他斧)/850203(键盘)。
- 逐件禁止元素清单＝`KB\产出-数值设计\X3_挖孔搬运\16_批量出图_逐件禁止元素清单_20260916.md`。
- 🪡 连带：**worker 拒绝接受主 agent 给的错误前提、坚持自己 view_image 目检，是正确行为**，别因为"我是主 agent"就压它改判。

### 换皮出图第 6 条通则：**禁色要禁「色相+明度的具体区间」，别禁大类**（2026-09-16 红珊瑚枝实证）
口径里为了统一配色写了 `NO PINK, NO MAGENTA, NO HOT-RED`，而本批恰好有一件叫 **红珊瑚枝** ——
看似自相矛盾，实际**一次就画对了**：出来是暗红锈调＋铜绿斑＋黄褐附着，正是要的效果。
- 成立的原因：正面描述写的是 `deep-red / dark crimson to rust tones`，与禁令的 `PINK / MAGENTA / HOT-RED`
  **色相明度区间不重叠**，模型分得清。
- ☠ 反面：当初若图省事写成 `no red`，这件就画不出来了，还得单独给它开例外、破坏批次口径统一。
- ⇒ **写否定项时，粒度要细到"哪一段色相/明度"**，不要用颜色大类。同理适用于"不要太亮/不要太花"这类——
  都要落到可核对的区间。与 [[15p-bis 抽象形容词落到可核对清单]] 同源：那条管正面描述，这条管**否定项的粒度**。

### ☠☠ 第 7 条：media-worker 只管「生成+提交」，**后处理没人做**——批量出图必须自己脚本化收尾（2026-09-16 实证）
盘点时发现「原图 31/40，成品只有 8/40」——20 多件下载完的原图躺着没人处理。
**根因是协作模式的结构性缺口**：worker 按 Step 4.5 交还轮询后**那一轮就结束了**，
`poll_all.py` 只负责**下载**；下载之后的透明链要等主 agent 逐个 SendMessage 唤醒 worker 才会做。
派 12 个 worker 就是 12 次唤醒，极易漏（我就漏了两整批）。
- **判据**：批量出图收工前**必须对账「原图数 vs 成品数」**，只看「worker 报了 success」会漏——
  那只代表它那一轮结束了，不代表产物完成。
- **解法**：后处理链（抠图→验证→去绿溢→复验→缩放）**步骤完全固定、不需要任何 agent 判断 ⇒ 脚本化**，
  比唤醒 N 个 worker 可靠得多。已固化 `KB\...\海底探秘_20260916\_tools\finish_all.py`（幂等、并发、自动识别绿幕/原生透明）。
- 连带修的调用坑：`call_grfal.py` 的 remove_background **不是** `--image/--out`，
  而是 `--tool remove_background --file image_paths=<path>`，**同步返回**嵌套结构 `{"result":[[url],null]}`，
  要递归取 URL 再用 bearer token 下载（token 在 `~/.config/grfal-api/token_store.json`）。

### 🔄 第 8 条：透明件改用 **gpt 原生透明**，不再绿幕抠图（2026-09-16 用户拍板）
用户原话「现在不用抠绿幕了，GPT 可以直接做原生透明，prompt 里面说就行」。
**这条覆盖 x3-media SKILL.md 的「★透明化硬规则」（2026-07-01 那版"统一走绿幕+remove_background"）。**
- 新链路＝prompt 里要求原生透明 → **跳过 remove_background 和 despill_alpha**（没绿幕就没绿溢）→ 只留验证＋缩放。
- ☠ **`verify_transparency` 闸门保留**：gpt 历史上会把棋盘格/浅底**烤进 RGB**、只四角留 alpha=0 的假透明，
  `mode==RGBA` 会误判通过；马戏节 44 张里混进过 2 张白底方块，最后靠肉眼在游戏里发现。验证只要一条命令，留着。
- 生效时序：本案 42 件已用绿幕 prompt 提交完 ⇒ 继续走老链路不返工；**下次生图起用新口径**。

### 第 7 条补充：`--watch` 会静默失效，**完成信号只认产物对账**（2026-09-16 收尾实证）
给 `poll_all.py` 加的 watch 模式（循环扫到收完）在第 3 批**静默失效**：进程退出码 0、
日志 0 字节、一张图没收；而那 8 张图在服务端早就生成好了，手动跑一次普通轮询全部拿到。
⇒ **watch 省的是往返，不是"完成"的证明。** 任何自动化收尾（watch / worker 报 success）
都不能替代**自己数一遍产物**。同批还有一条：`finish_all.py` 并发跑时报的
remove_background FAIL，手动单跑同一张图一次就过 ⇒ 并发瞬时抖动，重跑即可，**别去重新生成**。
三条判据同源：**报失败 / 没动静时，先看产物在不在，再决定重收还是重生成**——重生成=白烧一次 gpt。

### ☠☠ 错值订正：挖孔道具是 8501001/8501002，**不是 5304002/5304003**（2026-09-16 实查）
本文件上方多处、以及 KB 的说明书/项目文档/配置表评审里写的
「Item `5304002` 能量铲 / `5304003` 核心电量」**全是错的**。实查 dev_festival：
- `5304002` = **十字猎人·爱莉希雅**（英雄皮肤道具）；`5304003` = **执教之礼·爱莉希雅**
- 挖孔真正用的是 **`8501001` 能量铲→打捞铲** / **`8501002` 核心电量→打捞币**
- **真源＝`tsv/ActvDigKeys__ActvDigKeys.tsv` 的 `CostItem` / `HangUpCoinItem` 两列**，认这两列别信二手记录

**差点的后果**：照错 ID 改文案，会把两个在线服役的爱莉希雅皮肤道具名字改成「打捞铲/打捞币」。
靠 [[feedback_config_finding_check_referrers_first]] 那条「先扫谁引用它、ID 撞车是误报头号来源」拦下——
我是先查 Item 表核身份才发现对不上。
⇒ **通则：任何「某功能用的是 ID xxx」的二手记录，动手前回原表核一次；ID 段位不同也不代表安全，名字对得上才算数。**

### ☠☠ 第 9 条：异形件只卡长宽比不够，**必须卡「缺角方位」**（2026-09-16 用户实机抓出）
用户实机：「有一个锚应该是 2x3 实际好像只占用了 4 格」。
- `850232 铁船锚` shape=`0,0;0,1;1,0;1,1;2,0;3,0` 是 **L形/靴形**（上半 2 格宽、下半只占左列、右下角空），
  而 prompt 写的是通用锚造型（ring/stock bar/two flukes）⇒ 必然**左右对称**，下半两格填不满，一眼穿帮。
- **根因＝验收标准本身漏了一条**：此前只卡包围盒长宽比，对矩形件够用；
  **异形件（格数 ≠ 行×列）还要求图的缺角与 shape 的缺角同侧**。
- 全量复核 5 件异形：真错 1（铁船锚，已重出）/ 轻微偏移 1（深海探灯，可接受）/ 对 3（两把枪+战斧）。
  **对的那 3 件是因为 prompt 里明写了「下钩在哪一端」——写对是因为写了，不是模型会。**
- **工具已固化**（☠ 已被 `KB\方法论\tools\x3_digkeys_shape_art_audit.py` 取代，见第 13 条）：`<案子>\_tools\shape_overlay.py`，把成品按 `FitIconToFootprint` 同规则叠在真实格子分布上，
  逐件目检「空格区是不是真的空」。异形件收工前必跑。
- **写异形 prompt 的姿势**：把缺角方位写成画面语言 + 显式否定对称。
  例：`the TOP is WIDE, the LOWER portion is NARROW and sits on the LEFT side only,
  the lower-RIGHT area must be EMPTY` + `Do NOT make a symmetrical anchor with two flukes spreading equally`。
- 🪤 连带：**这类错审计脚本和缩略图都抓不到，只有真机/叠图能抓**。和第 4 条（叠加式抄袭要裁放大看）同族——
  **换皮验收有两类洞只能靠"换个视角看"发现：题材残留靠裁放大，占格错位靠叠格子。**

### 🐞 图鉴收集里程碑「显示得出领不了」（2026-09-16 用户实机，根因已定位·未修）
**症状**：海底图鉴显示「收集进度 17/40」，档位 5/15/25/35/40，**已跨过的 5 和 15 领不了**。
**根因**：`CActvTaskEx.PreTrace` 硬编码 `AFRESH` ⇒ 任务建立时进度**清零**；
而挖孔活动 09-10 就开了、CActvTask 里程碑配置 09-16 才加（程序老哥数值版），
配置补上后热更才建 TaskManager → 进度归零 → 此前收集的累计作废。
客户端那个 17/40 读的是 `collectedTreasureIds` 按 DK 聚合，**和任务进度是两套数据**，所以照常显示。
- 完整链路与判据 → [[reference_x3_subactivity_tier_claim]] 坑3（已写进那篇，那是本主题归口）
- **不是换皮引入的**，是功能自身机制；正常上线（配置先于活动）不踩，中途加档 / 本地测试必现
- **修法**：用框架预留的 `ITaskUpdater.SetInitProgressOffset(offset)`，在
  `ActivityDigKeysCondition.RefreshActivities` 里把已收集数作为 offset 传入；
  别去改 `CActvTaskEx.PreTrace`（通用表，会波及所有用 CActvTask 的活动）
- **测试救急**：GM `[挖孔]一键收集全部宝石(测图鉴)` 重跑一次让计数累加（会改测试现场，先问用户）
- 状态：**已定位未修**，等用户拍板走 A(只解测试阻塞) 还是 B(改代码根治)

### ✅ 订正 + 已修：图鉴里程碑领不了＝**配置 PreTrace 填错**，不是代码问题（2026-09-16）
上一条我写的「CActvTaskEx 硬编码 AFRESH」**是错的**（看串类名，那个硬编码在 `CActvScoreTaskCfg`）。
`CActvTaskCfg` 读配置表。真因＝挖孔 5 行里程碑（850210/850220/850221/850222/850223）的
**`PreTrace` 填了 1（AFRESH，进度归零）**，应填 **0（USE_CURRENT，读历史累计）**。
- **已改**：gdconfig worktree `C:\X3\gdconfig-digocean` 分支 `feature/digkeys-ocean-text`，5 行 1→0，零代码改动
- 全表 396 行填 0 / 373 行填 1，是正常可配字段
- 排查第一落点：**直接查 ActvTask 该活动行的 PreTrace 列**（一秒判），别先翻代码
- 详细订正见 [[reference_x3_subactivity_tier_claim]] 末段

### 🔴 图鉴里程碑 BUG 最终状态（2026-09-16 收尾，**未修完，需程序介入**）
PreTrace 1→0 已改并合进 MR !762（配置本身该这么填），但**不解释症状**——改完实测仍领不了。
取证结论：**服务端没给挖孔活动建 TaskManager**，该活动零 `UpdateSubActivityProgressNtf`，
而同期其它活动进度通知正常、日志无 `Unsupported Task Type` 告警 ⇒ `RefreshActivities` 提前 continue 了。
- 完整证据链与方法论 → [[reference_x3_subactivity_tier_claim]] 末两段
- **下一步**：在 `ActivityDigKeysCondition.RefreshActivities` 三个 continue 点加日志重编译 Hotfix 定位，
  或直接交服务端程序（力总/zhouyaoxu）
- ⚠️ **测试现场已被我改动**：活动删重开（新 ID `7686129214367465472`）、GM 一键收集了全部 40 宝物

### ☠☠ 第 10 条：换皮件的比例验收有**三条**标准，必须同时卡（2026-09-17 用户实机第三次打回）
用户原话「这个两格的有点胖，左右有点超框了」→ `850212 黄铜潜水盔`。
量化体检后是 **3 件**都超框（潜水盔 42% / 铁船锚 95% / 登船战斧 48%），肉眼只看出一件。

| 标准 | 卡什么 | 工具 | 被打回的件 |
|---|---|---|---|
| 一 | 长边方向（极扁/极瘦别画成正常比例） | 目检 | — |
| 二 | 异形件**缺角方位**与 shape 同侧 | `x3_digkeys_shape_art_audit.py` | 铁船锚 v1 |
| 三 | **短边溢出**（图比格子"方"就会撑出邻格） | `aspect_audit.py` | 潜水盔/铁船锚 v2/战斧 |

⚠️ **铁船锚被打回两次**：v1 缺角方位错、v2 缺角对了但比例崩（0.98 vs 该 0.50）。
⇒ **三条标准要同时卡，不能一轮修一条**，否则修完一条崩另一条。

**判据（第一版我写反了，误报 11 件）**：不是比「图比 vs 格比」谁大——那会把极扁件
（铁链图比 14.7 vs 格比 4.0）误报。正确是比**方度** `squareness=max(r,1/r)`：
`squareness(格) / squareness(图) > 1.15` ⇒ 图更方 ⇒ 短边撑出 ⇒ 必修。
修正后收敛到 3 件，潜水盔算出的 42% 与实机观感吻合。

**根因＝物件本体形状与格子比例天然冲突**（圆盔/锚/斧头天生接近正方形，格子却细长）。
prompt 只写物件名必然得到方图，要主动给**拉长做法** + 显式 `Do NOT draw it roughly square.`
例：潜水盔＝盔+颈圈+一截潜水服颈部竖向堆叠并收窄两侧；铁船锚＝锚杆拉长、横杆收短；战斧＝柄拉长横过去。

详见 KB `16_批量出图_逐件禁止元素清单_20260916.md` 末段（含全量体检表与判据代码）。

### 💡 第 11 条：AI 出图方向反了、物件又对称时，**翻转比重出可靠**（2026-09-17 铁船锚）
铁船锚连打回三次（缺角方位错 → 比例崩 → 比例对了但左右镜像）。第三次直接
`Image.transpose(FLIP_LEFT_RIGHT)` 解决：锚左右对称，翻完几何自然、**比例不变**，
数字也可验（下半左右不透明占比正好对调）。
⇒ **重出要同时赌中「比例」和「方位」两件事；翻转只动方位，风险小一个量级。**
判据：物件对称 + 只有方位错 ⇒ 翻转；形状本身画错 ⇒ 才重出。
🪤 连带：`poll_all.py` 的幂等判据（目标文件已存在就跳过）会让**同件重出的新图收不下来**
（目录里还留着上一版 `_raw`），必须换文件名或用 `poll_grfal.py` 点对点收。

### ☠ 第 12 条：「美术被冲了」先比 MD5，头号真因是 **Unity 缓存不是被冲**（2026-09-17）
用户「好像被冲了美术，看看」→ 逐件比对 `_FINAL_可落库_全量` × 客户端仓：**40 件 MD5 全一致、背景也在**，
仓里就是最新海洋版。真因＝**落库后只 reimport 了改动的 3 张，其余 37 张从没重新导入**，
Unity 认 Library 缓存 ⇒ 界面显示旧图，看着像被冲。
- **排查顺序（先便宜后贵）**：① `_tools\verify_deployed.py` 比 MD5（一致就不是被冲）
  ② 不一致才查 git log 谁动过 ③ 一致但界面旧 ⇒ **整目录逐文件强制重导**
- ☠ **目录级 `AssetDatabase.ImportAsset` 是空转**（实测 8ms，单文件要 581ms），
  `AssetDatabase.Refresh()` 同样不可靠（38ms）。**必须逐文件导**，第二参数传 1（ForceUpdate）。
- ⇒ **落库后要全量 reimport，不能只导改过的那几张**——这是我这次的疏漏，害用户误以为资源丢了。

## 2026-09-17 排行榜 + 深潮头衔 + 外显投放位（已落配置，待落美术）

入口文档：`KB\产出-数值设计\X3_挖孔搬运\20_排行榜与头衔投放_20260917.md`
分支：`feature/digkeys-selectbox-packs`（worktree `C:\x3\gdconfig-digsel`）→ MR 进 dev_festival

- **榜 2085**（单跨服榜，对齐福箱 2010 也是单榜）：档位改 1/2/3/4-5/6-10/11-20/21-50/51-100；
  前 20 名给海妖皮肤 `54001`；头衔按 3/2/2/2/1/1 分布；养成照抄福箱三小时加速 30/25/20/15/11/7/5/3。
  补了 `NeedSendMailReward=1 / MailID=1000018 / MailMaxRankNum=3`（原来全空 ⇒ 到点不发奖，见
  [[reference_x3_rank_config_chain]] 新增段）。
- **深潮头衔**：`PlayerTitle 205/206/207` + `Item 82021/82022/82023`（`UseEffect=18`），克隆福箱 108/110/111。
  i18n 15 key × 16 语已直写 Text 表。
- **外显投放位换人**（54001 被榜占走）：L61(85071) → `180058 海盗女王纪念卡`（400 刀档）；
  L100(85110) → `5301702 永恒誓约·赛米拉`（600 刀档终奖）。
  ☠ 返场皮肤取 5301702 不是 5301703 —— **判据是「谁真在集市里」**（`ActvExchange 1335`），
  5301703 海盗船长·赛米拉只在史诗皮肤礼包卖。
- **Reward 组重建**：8 组整组挪进 `41004054-41004094`（组内 seq 必须连续，见 [[reference_x3_reward_table_rules]]）。
- **美术**：256 图标 3 张在 `06_AI包装素材\海底探秘_20260916\_FINAL_头衔可落库\`；
  752×192 大图 3 张 `titlewide_siren_*.png` 同级目录。
  ⏳ **未落库**：要拷进 client 仓 `ItemIcons/` 与 `ActivityImg_Download/` 并跑
  `x3_dk_register.py --ns Item` / `--ns Activity` 两处注册（见 [[workflow_x3_dk_registration]]）。

## 09-17 晚：HUD 独立组 + 连锁限购对齐福箱
- **海底探秘独立 HUD 组 = `ActvGroup 151`**（MR !793→0de370e7）：框体/退出键/页签整套克隆周年狂欢 148（用户拍板「周年主题+铲子元素」）；
  `MainEntranceIcon=DK_img_Activity_digkey_hud_icon`（124×136，与 anniv_hud_icon 同规格，ns Activity 两处注册）；
  归组的 4 个 AO：108501 主活动 / 102270 通行证 / 101040 累充 / 103906 每日豪礼；名字 key `TXT_ActvGroup_MainEntranceName_151`（与 `TXT_ActvDigKeys_Title` 同文）。
- **直售链 859 限购口径 = 福箱连锁**（MR !795→e7bab065）：付费档全部 BuyCount 1、末档 5（福箱 678/703/711 的模式）；P2 原值 3/2/1/1/1/10/15 作废。
  链本身已由另一 session 改成 15 档免费/付费交替（免费档=前一付费档 25%，MR !776）。
- ☠「截图还是旧样子」头号原因是 **导表产物滞后**：配置合了 ≠ 客户端 bytes 有；判据看 client `origin/dev_festival` 最近 c6robot 提交时间 vs 配置 MR 合入时间，落后就再跑 `jolt_verify.py dev_festival`。
- 经典连锁窗 `UIChainPack` 只显示「已买完的 + 当前档」，后面档位不显示是设计不是 BUG（福箱同款）。

### 本地验证入口（3080）
`20_排行榜与头衔投放_20260917.md` 第十节有完整跑法（同步三份 ProtoGen → 起 Center 65 + Game/Map → 逐个开活动）。
三条必知：① 本地 Center 是 **65**（不是 61）② 挖孔挂了跨服榜后 **`GMDeployServerActivity` 开不了它**，必须
`x3_gm.py --center "!gm GMAddCrossServerActivityByCfgId 108501 20160 3080"` ③ 累充/通行证没有 ActvGroupSchedule
绑定行是**对的**（福箱同构，线上走 iGame 部署单），别当漏配去补。坑的全文在 [[reference_x3_local_server_truth]] 末段。

## 09-18：ROI 全账重算（数据源 origin/dev_festival @e7bab065）
唯一入口 = `KB\产出-数值设计\X3_挖孔搬运\tools\dig_roi_recheck.py`（单一口径 1 USD=1000 钻，铲 $0.20=200 钻）；
原地 `python dig_roi_recheck.py` 即重出全账到同目录 `roi_recheck.txt`（四节：铲子成本/逐关+分段/付费路径/横比）。配套 tsv 快照已随工具归档在 `tools\snap\`（@e7bab065），换分支重拉见脚本头部注释。
- **关卡奖励**：100 关共 3,036,598 钻 = **$3,036.60**；消耗 15,396 铲 = $3,079.20 ⇒ **全程 ROI 0.99x**。
  6 关含无锚道具未计价（L1/49/61/79/84/100），ROI 偏保守。
- **铲子成本**：基准锚 **$0.20/铲**（直售 $9.99/$19.99/$49.99 三档一致 5.00 铲/$）；
  连锁链 859 单轮 $188.93→1,326 铲+94,500 钻（7.02 铲/$，扣钻 $0.0712）；
  成就 121 全 15 档 $1,036.85→7,350 铲+518,500 钻（7.09 铲/$，扣钻 $0.0705）；累充 101040 九档 $2,000→3,000 铲 = **30% 返利**。
- **实际付费路径**：打通 100 关花 **$1,792.57** → 关卡奖励 $3,036.60 + 礼包附带钻 $896.50 = $3,933.10 ⇒ **完整 ROI 2.19x**（只算关卡奖励 1.69x）；
  **实际铲价 $0.1164/个**，比锚便宜 42%。累充第 9 档（$2,000）在这条路径上仍吃不到。
- **$99.99 顶档 208507 横比**：只算包内 600 铲 → 第 29 关，1.50x；带上免费侧 600 铲共 1,200 铲 → 第 38 关，**2.78x**。对照福箱 2.38x / 弹弹乐 1.22x。
- 🔴 **顺手修的缺陷**：`tools/dig_level_roi.py` 混了 500/1000 两套钻价 ⇒ 已发布的**分段 ROI 全部虚高一倍**（L86-100 报 2.27x 真值 1.14x）。
  工具已修、`18_ROI横比与AB方案` 已加订正段、教训回写 [[reference_x3_roi_valuation]] §一·五（**同一陷阱两天内第二次复发**）。
  ⚠️ **B 方案系数要重算**：旧的 ×1.76 是基于虚高分段推的，方向仍成立但倍率需按订正值重出。


## 09-18 17:08 活动已重开（3080）
旧实例 `7686477217597227008`（09-17 12:17 → 10-01 12:17）已下，**新实例 `7686799554892791808`，窗口 09-18 09:08 → 10-02 09:08（服务器时间，14 天）**。
进度和榜随旧实例全清，30978 / 29002 两号都是从零开始。
☆ 四步顺序（少一步就卡 errCode=10，已回写 [[reference_x3_local_server_truth]] 坎5）：
```
python ~/x3_gm.py          "!gm @30978 GMRemoveServerActivityByCfgId 108501"      # GameServer 实体
python ~/x3_gm.py --center "!gm GMRemoveCrossServerActivityByCfgId 108501"        # Center 台账 ← 最易漏
python ~/x3_gm.py --center "!gm GMAddCrossServerActivityByCfgId 108501 20160 3080"
python ~/x3_gm.py          "!gm @30978 GMPrintServerActivityByCfgId 108501"       # 看 id 变了没
```
⚠️ **重开后局内看到的仍是 09-17 16:28 那份 bytes**：本地服 ProtoGen 软链到
`client/Assets/Res/Config/ProtoGen`，当前 `ActvDigKeysLevel.bytes` 是 `5e2818b0346`（09-17）的产物，
**不含 63fcb81f 的 71-80 抬量**（它还在 MR !806 未合）。要在本地看新数值得先合 MR → jolt → 拉 client bytes → ReloadGameServer。

## 09-18 本地服测试态摸底（付费体验轮，接手直接用）
- **3080 上只有主活动 108501 开着**：实例 `7686477217597227008`，窗口 09-17 12:17 → 10-01 12:17（14天），
  新号能看见、无需重开（同 cfgID 已存在 GMAdd 会被拒；Remove 重开会清进度和榜）。
- **测试号**：付费体验用新号 **30978**(lv10, seaArea=4)；29002 是老号带进度。同海域所以两号都能看见活动。
- 🔴**累充 101040 / 通行证 102270 / 每日豪礼 103906 三个模块在 `gdconfig` 的 `dev` 分支上不存在**
  （ActvOnline 无此三行，GM Print 返回空 = 配置未加载而非未开）。它们在 commit `2fa661d0` / **MR !776**，
  即仍在 dev_festival 侧未合 dev。本地服软链吃 `client/Assets/Res/Config/ProtoGen`（09-17 17:18 的 dev 产物）。
  ⇒ 要在本地测这三个必须：切含 !776 的分支 → 本地 `ExportTable.py` → 拷 bytes + 同步 manifest MD5
  → `ReloadGameServer` → 再 GM 开（链路见 [[reference_x3_local_server_truth]]）。**只跑主线付费体验则不必**。

## 🔴 09-18 用户点破：连锁礼包限购偏离福箱口径（待改）
挖孔连锁 `Pack__Pack.tsv` 的 `BuyCount`（**第20列**）现状 vs 参照的福箱连锁 711：

| | 福箱 711（13档） | 挖孔 208501-208507 |
|---|---|---|
| BuyCount | **几乎全 =1**，仅 211118=5 | 3 / 2 / 1 / 1 / 1 / **10** / **15** |

福箱口径 = 「每档限购1、靠推进链条解锁下一档」；挖孔头两档可重复买、尾两档放到 10/15 次
⇒ **不再是连锁链形状，尾档变成可刷的散卖包**。
☠ 与既有数值结论互相印证：连锁 208504/05/06 纯铲 ROI=1.00 死压直售锚、链中段无爬坡动力
（见本文 09-18 双口径 ROI 段）——尾档限购再放开，玩家会直接在尾档反复买，前档更没人碰。
**改法**=208501-208507 全部 BuyCount=1；若要留复购档，照 211118 单独给一档 5 次。
⏳待用户定：①全压1 还是留哪档复购 ②改哪个分支（挖孔配置主要在 dev_festival 侧）。

## 🔴 09-18 晚：MR !806 还没合，捣捞币替换 + 71-80 抬档**两件都没进 dev_festival**

用户问「纪念币替换是不是还没进节日分支」，实查结论：**没进**。

| 分支 | 那 12 关奖励内容 |
|---|---|
| `origin/dev_festival`（正式真源） | 还是**捣捞币 8501002** 170/170/80/170/250/420/1250/2080/80/120/830/960 |
| `origin/feature/digkeys-coin-reward-swap` @ `63fcb81f` | 已换成养成材料（1142 驯养经验 / 1008 冒险阅历 / 技能书） |
| `origin/dev` | 捣捞币但是搬运原始态小值（5/5/2/4/6/10…），与本事无关 |

MR !806：`state=opened` / `merge_status=can_be_merged` / `has_conflicts=false`，head `63fcb81f`，最后更新 09-18 16:41。⇒ **不是冲突挡着，是没人点合并**。

☆ **同一个 MR 装着两件事**：捣捞币投放替换（`24_`）+ 71-80 段 ROI 抬到 1.40x（`25_`）。没合 = 两件都没进；本地服 3080 跑的也是 09-17 那份 bytes，两件都看不到。
☆ 下次还问「进了没」，判据只认目标分支表里的值，不认归档文档的 FINAL（已回写 [[feedback_verification_end_to_end]]）：
```
cd /c/x3/gdconfig && git fetch origin dev_festival --quiet
git show origin/dev_festival:tsv/Reward__Reward.tsv | awk -F'	' 'NR>17 && $2==85012 {print $2,$4,$6}'
# item=8501002 ⇒ 没进；item=1142 ⇒ 已进
```
⏳ 待办：合 !806 → `jolt_verify.py dev_festival` 确认 SUCCESS →（要本地验就）拉 client bytes + ReloadGameServer。

## ⚠️ 已知残留（跑体验会看到错文案）
解锁包 `208561`/`208562` 的 `Name` 仍是克隆源文案「周年福箱高级/至尊通行证-W1-W2 凌霜」（源包 130061/130062），未改成挖孔的名字。

## 09-18：BP + 累充渠道补齐 / 「$1000 能买多少铲」
入口 = `KB\产出-数值设计\X3_挖孔搬运\21_全渠道铲子成本与1000刀预算_20260918.md`；
重跑 = `tools\dig_budget_1000.py [预算USD ...]`（默认 1000；顺序门禁/解锁反馈/白名单都在代码注释里带出处）。
- **答案：$1000 → 8,430 铲**（付费 7,550 + 免费 880），7.55 铲/$，单铲 $0.1324，推到**第 83 关**，ROI 2.13x。
  满 100 关（15,396 铲）实际要 ≈$2,050。预算曲线：$100=2,080铲(47关) / $300=3,580(58) / $500=4,930(65) / $2000=14,378(98)。
  **效率递减**：12.01 → 6.75 铲/$，ROI 5.43x → 2.04x（关卡本身 0.99x 不赚，赚的全是礼包附带钻）。
- **BP 2263（AO 102270）= 全场最便宜的铲**：至尊 208562 $19.99 → **664 铲 = 33.22 铲/$**（第二名才 10.05）。
  ☠ 只买至尊别买高级：高级轨 4.90 铲/$ 比直售锚 5.00 还差。至尊含**免费轨翻倍**(650+7×2)，
  高级位(2)/至尊位(4)是**独立 bitmask**，买至尊不含高级 —— 三轨逐级见 `19_通行证三轨逐级对照`。
- 🔴 **累充 8503 九档等于不存在**：TaskType 902=`ActvRechargePointCount` 按 contentId 计数，
  `TriggerMeta.cs:899` 只对 `ActvOnline.RechargePointPackWhitelist` 收录的 Pack 加点数。
  101040 白名单 31 个**全是周年/航海系**（航海罗盘/周年每日/周年寻宝/扭蛋券/130057通行证/两个$99.99英雄包），
  **挖孔 208501-208525、208561-208562 一个都不在**⇒ 花在挖孔上的钱不涨累充点数，那 3,000 铲拿不到。
  待拍板补白名单：补了 $1000 从 8,430 → 9,180 铲（83→85 关）。
  另注 `850211-850219` 是同门槛另一套（ContentID 8502）发**庆典弹珠 1214**，那是弹弹乐的，别混。
- **两条渠道规则（写模拟器/估量必用）**：连锁 859 **顺序门禁**（`GiftMeta.cs:1610` 非船只链前档 purchaseNum==0 即
  `ErrCodeUnlockedGiftNeedBuyPreGift`，不能跳档挑便宜的）+ **每日刷新**（`PackDailyRefresh=1` → `ResetDayChainGift` 清零）；
  成就 121 **只按自己通关门槛解锁**（`IsAchievePackTierUnlocked`，无顺序要求）⇒ 与关卡进度**互为反馈**，只能逐步模拟不能线性求解。
- 🟡 两处待修：① BP 2263 积分任务是集结击杀海兽/采集/情报（501-506/601/602），**与挖孔无关**，不碰挖孔也能满级拿 664 铲；
  ② 解锁包 208561/208562 的 `Name` 仍是克隆残留「周年福箱高级/至尊通行证-W1-W2 凌霜」（源包 130061/130062）。


### 2026-09-18 双口径 ROI（礼包搭售钻 + VIP 不计入）

**前提事实**：挖孔全部礼包（208501-208525 / 208561-208562）除铲子外**只含两样**：钻石(1002) 与 100VIP点数(2022)，无第三种。
**VIP 点数从未定价**（估值字典里没 2022 这个 key）⇒「VIP 不计入」对任何数字**零影响**，只是把这件事说明。

跑法：`python tools/dig_budget_1000.py 1000 --no-pack-gem`（开关 `COUNT_PACK_GEM`）

**铲子数量、最优买法、到第几关三项两口径完全一致**（贪心按 铲/$ 排序，从不看钻），**只有 ROI 变**：

| 预算 | 铲子 | 到第N关 | ROI 含钻 | ROI 纯铲 |
|---|---|---|---|---|
| $100 | 2,080 | 47 | 5.43x | **4.71x** |
| $300 | 3,580 | 58 | 3.21x | **2.64x** |
| $500 | 4,930 | 65 | 2.52x | **1.98x** |
| **$1,000** | **8,430** | **83** | **2.13x** | **1.61x** |
| $2,000 | 14,378 | 98 | 2.04x | **1.53x** |

**1.61x 怎么来的**（已逐项验算，别当成「关卡奖励丰厚」）：
- 前 83 关耗铲 8,396 把（锚 $0.20 计 = $1,679.20），奖励只回 $1,541.71 ⇒ **关卡段自身 ROI 0.92x（亏的）**。
- 杆杆只有两个：**铲子买便宜 1.51x**（实付单铲 $0.1324 vs 锚 $0.20）+ **免费侧 880 把零成本**。
- ⇒ 剔掉搭售钻后，这个模块卖的不是关卡产出，是铲子打折。把铲价提回锚价就跌到 1x 以下。

**两个纯铲口径才暴露的配置问题**：
- ☠ **连锁 208504/208505/208506 纯铲 ROI = 1.00**，死压直售锚——剔掉搭售钻后这三档一分钱便宜都没有，买它等于按 $0.20/铲直接买。链中段（$9.99→$49.99）靠钻撑着，作为「链」缺爬坡动力。
- ☠ **BP 高级轨 208561 纯铲 ROI = 0.98 < 1**，价值全靠 37,850 钻撑（钻占产出 80%）——名为「挖孔通行证」实为钻石包，给铲比直售还贵。
- ★ BP 至尊 208562 纯铲仍 6.64x / 33.22 铲到手，**两口径都是全场唯一真便宜的铲子来源**，结论不变。

完整逐档双口径表：`KB\产出-数值设计\X3_挖孔搬运\21_全渠道铲子成本与1000刀预算_20260918.md` §七


## 2026-09-18 通行证 banner 换皮已落地（AI 自出，非美术排单）

用户否掉「这是美术的活」，要求直接用 x3-media 出图。四候选选定**深海版**
（星空底→光柱/气泡/沉船剪影；中央铲子=暖旧黄铜+琥珀核心+一道细青轮廓光，
材质锚用已验收的黄铜潜水盔，不用现役冷钢铲）。

- 客户端 x3-project `dev_festival` **af588f97e56**：图落 `Res/UI/Spirits/ActivityImg_Download/`（LFS），
  `Display_Activity` + `Path_Activity` 两处注册 `img_Activity_anniv_fund_bg_undersea`
  （锚=`DK_img_Activity_anniv_fund_bg_marble`，keys/values 并行 1632/1682），远端复核 guid✓/path✓。
- 配置 gdconfig **MR !807**：AO `102270` 只改 `[22]ActvImg` 一格，schema gate PASS。
- 产物+落选备选：`KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材\通行证banner_20260918\`

🔴 **两个还没做的（要 Unity/人）**：DisplayKey 面板 `LoadFromDisk → Save And Generate Code`
（顺序反了会用旧内存清掉新 DK）+ jolt 导表让 DK 进 `tableResInfo.txt`。
没这两步的症状是**显示成上一个活动的图，不是白图**——容易误判成 DK 索引错。

☠ **`DK_img_Activity_digkey_hud_icon` 实查 Display/Path 两处都没注册**（9-17 那张 124×136 图出了但没落库），
所以 `[21]ActvIcon` 本次**故意没动**，还是周年 BP 的图。要换入口图标得先补注册。
⇒ 教训：换皮时「这张图之前出过」≠「能直接指」，指之前一律先 `x3_dk_registry_check.py --ref origin/<branch>` 验一次。

MR !805（免费轨铲子 x1→x3）已合入 dev_festival = `71cb7312`。


---

## 索引钩子迁入的明细（2026-09-18，原本挤在 MEMORY.md 里超限）

> MEMORY.md 只留一行短钩子，下面这段是被移过来的全量结论。分号分段照原样保留。

- 3080已开108501(uid29002)
- 09-14客户端已推df 51ea09c/礼包配置MR!731已合
- ⚠️「客户端全未动」是旧结论已订正
- 挖孔=DigKey≠挖矿
- 09-16转**海底探秘换皮**(非周年),命名已拍板→`KB\产出-数值设计\X3_挖孔搬运_海洋主题换皮清单_20260916.md`
- 骨=ID/Shape/MinLevel/CollectionGroup不动⇒关卡表零改
- 09-16**数值总账**已出→周年表页签`X3-挖孔(异星探索)`gid=1340526752,🔴循环关9999消耗=0/成就121档位错位/208517价格矛盾
- **09-18晚全部数字按`63fcb81f`重算,此前所有版本作废**(MR!806已解冲突并回流dev_festival)
- 09-18**BP+累充全渠道**→`21_`:$1000=**8080铲/第81关**(满100关≈$2180),单铲有效价**$0.1388**
- ☠**BP至尊轨被f6a944b0削37→22**(至尊轨650→440·至尊位含免费轨翻倍692→**482**),曾写死664既过时又本来就错,现`dig_budget_1000.py::_bp_tracks()`**读表现算**
- BP至尊24.11铲/$仍最甜,高级位看**边际4.20**比直售锚差(总量6.31是免费轨混进来的假象)
- 🔴累充九档实际拿不到=挖孔礼包全不在101040白名单
- 09-18**双口径ROI**:$1000含搭售钻**2.07x**→剔钻+VIP**1.55x**
- ☠关卡段自身只0.94x亏的,水全靠铲子折1.44x+免费880把
- ☠连锁208504/05/06纯铲ROI=1.00死压直售锚
- 09-18**逐关明细**`23_`第四版(工具`tools\dig_level_table.py`):满100关15396铲,@直售**1.03x**/@有效**1.48x**,到第81关0.94x/1.36x
- ☠**开局1-10关0.72x是全程最差段**(3/4关0.22x/0.27x劝退风险全在这)
- ☠尾段91-100甜区1.24x但吃28%铲量
- 71-80段**两轮抬到0.97x@直售/1.40x@有效**(入口`25_`
- 只抬数量不换道具:阅历177k→**900k**·200k→**1.3M**/金属11→32/驯养300k→**900k**/深海箱3→6,+104490钻·铲成本不变
- 79关纯无锚缚饰匣不动)⇒最差段变81-90的0.89x
- ☠1.4只可能是@有效价口径(@直售全程最好段才1.24x)
- ☠**有效价会被上游渠道改动静默作废**(行级零重叠也失效,变的是分母)见ROI口径§二十
- ☠单价**0.4钻/币**(兑换店500币=1铲=200钻自证)不是0.2,旧脚本全踩500钻/USD老坑
- ☠否决「按P2源件数1:1映射」=64x~192x(P2自选宝箱远比X3深海自选箱便宜,当初正因此才折算)
- 🔴剩余真问题=兑换店吃满需19万币而产出只6580(仅够14.6把铲),改后全靠挂机但挂机产率未量
- 🔴8501002.ObtainID=100522指向马戏扭蛋币礼包(跳错活动)+ItemRecycle未配
- 09-20**UI 皮换皮实测口径**(回答"界面按钮换皮做了没"):**没做,且是当初有意分期**(`15_海洋主题换皮清单` line94/134 标「大头,可分期」+2–3d)。现状=**55 处科技皮引用铺在 13/14 个 UIDigKeys*.prefab**(只 `UIDigKeysSurprise` 干净),大头按引用次数排=`MechaMain/img_mecha_window_inner_bg2`13(弹窗九宫底板)/`img_task_ card_siren_bg_content`9(行·卡底板)/`img_name_level_kuang_siren_content`8(标题条底)/`ActvKvk/kvk_ui_anniu_return`6(返回钮)/`MechaMain/img_mecha_window_button4`6(铲子·探测仪钮底)/`ActvKvk/kvk_anniu_yjrq_closure`5(关闭钮),余 7 张各 1 处
- ☠**`x3t_*` 是逻辑皮系标签不是文件名前缀**:`grep x3t_` 14 个 prefab **恒 0 命中**,差一步误报「已换完」;判某界面用了哪套皮只能 guid→sprite 路径反解后按**第一级目录**归类(方法论已入 `KB\方法论\活动程序开发\X3客户端GUI知识.md` 末段,含遍历树要挡非 RectTransform 子节点的 KeyError)
- 09-20**顺手挖出白做件**:`ActvDigKeys/img_Activity_digkey_icon_{pack,achievement_pack}.png`(09-14 产,untracked)**零 prefab 引用 + 零 DK 注册**=完全惰性;☠**尺寸不是问题(当场推翻)**:`SetImageWithDisplayKey` 默认 useNativeSize=false 只换 sprite 不动 rect,节点 rect 在 prefab 写死(UIMain 左侧入口 Icon=116×116/HudRow Btn*/Icon=96或120),256 的图只是被采样下去;真正差的是**alpha 内容占画布比**(新图 90% vs 现役 Monopoly_6 77%)⇒同 rect 下显大约 12%,修法=画布四周补透明留白不是 resize。同时三处配置还挂着深海大富翁借用件:`ActvOnline 108501` col22 ActvIcon=`DK_img_Activity_digkey_hud_icon`/col23 ActvImg=`DK_img_Activity_Monopoly_deepsea_bg`;`Pack__AchievePack 121` col4=`DK_img_Activity_icon_Monopoly_6`;`Pack__ChainPack 859` col4=**空**
- ☠**填 `AchievePack.Icon` 不一定有视觉效果**:字段在生成 cfg 里有(`CSShared/Common/Cfg/CfgProtos/AchievePack.cs:225`)但**客户端 UI 层找不到消费者**,`LeftPartItemType`(`UI/Data/UILeftPartPackData.cs:6`)也没有成就礼包项;有消费者的是 `UIGiftPack.cs:211` chainPackCfg.Icon(ActivityChainPackItem)与 `:236` groupCfg.MainEntranceIcon(GroupActivityItem)⇒动 121 col4 前先确认渲染路径,别承诺看得见

### ☠☠ 第 13 条：缺角方位不匹配时，**改 Shape 比重出美术便宜且更正**（2026-09-20 用户实机第四次打回）
用户截图两件：「这两个需要重出一下，要么就改一下占地格子，因为不匹配他的图像」。
全量扫 40 件美术 vs Shape，**只这两件缺角开在反侧**，而且两件的美术本身都是对的：

| ID | 件 | 旧 Shape | 新 Shape | 错在哪 |
|---|---|---|---|---|
| 850232 | 铁船锚 | `0,0;0,1;1,0;1,1;2,0;3,0` | `0,0;0,1;1,0;2,0;3,0;3,1` | 锚横杆在**顶**、锚爪在**底**；旧配置把第二格放 r1（横杆下方的空白，覆盖 0%），真正有画的锚爪 r3c1（45%）却不占格 |
| 850240 | 登船战斧 | `0,0;0,1;0,2;1,2` | `0,0;1,0;1,1;1,2` | 斧刃在**左下**、斧柄向右下延；旧配置缺角开在左下（r1c0 有画 35% / r1c1 23%），右上 r0c2 反而全空 |

**这条改变了第 9 条的处理顺序**：第 9 条给的解法是「重出美术」，但重出要 prompt 调教、反复验收（铁船锚历史上被打回两次）；
而 **Shape 只是一列字符串，且只要保住「外接框 + 格数」不变，数值侧零影响**（逐关铲子需求 = 格数加权，见 `dig_budget_1000.py` 的 `SIZE`）。
⇒ **先问「能不能改 Shape 去贴美术」，改不了再重出。** 判据三条全满才能改 Shape：
1. 外接框 R×C 不变（否则关卡摆放可行性变）；
2. 格数不变（否则铲子需求/ROI 变）；
3. 新 Shape 下「溢出空格 = 0 且 占格空洞 = 0」。

**验收脚本口径必须用真渲染模型**（我第一版写错过）：`UIDigKeys.Board.cs:937` 是
**Icon 边长 = max(fRows,fCols) × cellSize 的正方形、居中于 footprint 外接框、preserveAspect**，
**不是「拉伸填满外接框」**。拉伸口径算出的覆盖率会偏（战斧 r1c1 拉伸 29% vs 真实 23%），
虽然这两件两种口径结论一致，但临界件会判反。正方形模型下同一张图在 4×2 框里会**上下各被裁掉 1 格**，这正是
850233（横4）与 850236（站4）能共用一张图的原因。

落地：分支 `feature/digkeys-treasure-shape-fix` @ `10e5c5f5` → **MR !827 已合进 dev_festival**（merge commit `27e9d7e7`，09-20）；同日 **MR !806（打捞币替换 + 71-80 ROI）也已合**；
本地 `ExportTable.py` exit 0；改后复扫 40 件 = 0 件不匹配（合入 dev_festival 后又对 `origin/dev_festival` 复扫一次，仍 0 件）。
工具（已固化，别再写一次性脚本）：`KB\方法论\tools\x3_digkeys_shape_art_audit.py` —— 全量定量体检，exit 0/1 可当门禁；`--ref <分支>` 读表不动工作区，`--try <ID>` 穷举「外接框+格数不变」的候选 Shape，`--png` 存叠格对照图。自证：修前 ref 扫出 2 件，恰好就是用户截图那两个；`--try` 各穷举出唯一候选且与我落地的值逐字相等（双路径互证）；修后 ref = 0 件。旧 `_tools/shape_overlay.py` 只能看不能判、且路径硬编码到已废 worktree，**已被取代**。

案子归档：`KB\产出-数值设计\X3_挖孔搬运\27_宝物Shape与美术占地一致性_20260920.md`（已挂进该案 `README_产物目录说明.md` 入口）。

## 09-20：纪念卡「本期大奖」HUD 入口（三侧全落地，只剩 Unity 两道闸门）

用户定的形态 = 从大富翁航海之路移植一份纪念卡展示 HUD，**占图鉴原来的格子**，**图鉴下移到挂机下面**。
（此前讨论的 A 换 `ActvOnline 108501` 的 `ActvImg` 海洋图、B 接两个孤儿图标，**用户已明确取消**。）
用户 09-20 追加一句「**prefab 侧你来做就行**」⇒ 本次代码+配置+prefab 三侧都由 AI 落地，不走默认的「AI 管代码/人手调 prefab」分工。

**唯一入口文档 = KB 目录 `28_纪念卡HUD入口_节点契约_20260920.md`**（含全部 fileID、最终尺寸、复核覆盖面、剩余闸门）。

- **代码**：新增 `UIDigKeys.MemCardPreview.cs`（`UIDigKeys` 的 partial，311 行）+ `UIDigKeys.cs` 三行钩子
  （OnLoad 绑 / OnShown 刷 / OnHidden 收尾）。入口**手绑不进 codegen**，先例 = `UIActvVoyage` 自己这套入口也不在 Auto 文件里。
- **配置**：预览卡 ID 读 **`ActvVoyage.MemorialCardPreviewID`**（第 18 列，meta 依赖 `MemorialCard.ID`、meta0=`c` 仅客户端），
  8501 行从 NF=17 补到 **NF=18 填 `92`**。**没给 `ActvDigKeys` 加列**——proto tag 按位置排，加列得连
  `CfgProtos/*.cs` + 成百个 LFS `ProtoGen/*.bytes` 一起提交（先例 `6eb9b302772`）；而挖孔**本来就共用 8501 这行**
  （存钱罐走 `CActvVoyage.I(contentId)`）⇒ 零 schema 变更。
- **prefab**：`UIDigKeys.prefab` 549→**583 doc**（`git diff --numstat` = `695 8`，分支 `dev_festival`），纯 YAML 手术：
  新建 `BtnMemCardPreview`（34 个 doc，全部重新发号）插进 `HudRow` 末位；`BtnAtlas` 挪进 `ToolCol` 索引 3 并收成
  ToolCol 规格（LayoutElement 132×169→**120×160**、IconFrame→110、Icon→76、y −66→**−55**）。
  过 **41 项独立复核全绿**（脚本 `tmpwork/tiamat_card/audit_prefab_hud.py`，重新解析写完的文件、不复用写入脚本）。
  ☠ 备份 `UIDigKeys.prefab.bak_tiamat`（+ `.meta`）**MR 合掉前别删、别提交**。

**剩下两道只能在 Unity 里点的闸门**：
1. 跑一次 UI 代码生成，图鉴的**路径修正弹窗点 OK** —— 生成器按 `LocalID`（=RectTransform fileID，纯 YAML 挪节点不变）
   反查真实路径并自动改写 `SaveData/UIDigKeys.asset` + `Auto_UIDigKeys.cs`，**两处都不用手改**。
   点 Cancel / 没跑 = 图鉴点不动，日志只有 `AddListener child is null! childPath:Root/HudRow/BtnAtlas` 一条。
2. DisplayKey 面板 **先 `LoadFromDisk` 再 `Save And Generate Code`**（顺序反了用内存旧数据盖盘，清掉卡 92 的新 DK）。
   没做这步症状是**显示成上一张图**，不是空白。

**离线验不了的只有一件**：布局组实际排版出来好不好看（132×169 这格是按兄弟节点算的），真机看一眼微调即可。
方法论已归 `KB\方法论\活动程序开发\X3客户端GUI知识.md` 两节（跨 prefab 搬子树进布局组格子 / 挪 codegen 节点不用手改 Auto）。

## 09-21：GSheet 第八节「主线关卡明细」按 dev_festival @27e9d7e7 重刷（行 201-302）

用户指的就是 `X3-挖孔(异星探索)` gid=1340526752 的 **202:302** 那块（202=表头，203-302=第1~100关）。
重刷工具已固化 = `tools/dig_sheet_level_block.py`（**别再手抄、也别用整页的 `dig_sheet_rows.py`**，后者还是 @ed6578d6 老口径）。

- **快照已刷**：`tools/snap/` 从 `@e7bab065` → **`@27e9d7e7`**（旧的整份归档 `tools/snap_e7bab065/`）。
  实测对挖孔零差异：**挖孔奖励行 85011-85110 逐字相同**；Treasure 只有 850232/850240 的 Shape 改了缺角方位、**格数不变** ⇒ `23_`/`25_` 的结论继续有效，逐关铲子需求 **100 关一格没变**。
- **表里真正变了 12 关**（老表是 09-16 @ed6578d6 的数）：L1/2/3/4/8/13/18 打捞币→养成材料（L1 起铲子不再计价，钻值 2000→0）；L71/72/74/77/78 = 71-80 抬档。
- **列结构从 A-O 扩到 A-Q**：K/L=成本双锚（直售 $0.20 / 有效 $0.1388），M/N=钻值与美刀价值，O/P=ROI@直售 / ROI@有效，Q=通关奖励(带 RewardID)。B201 写了口径+数据源+合计。
- 合计 100 关：**15,396 铲 · $3,079(@直售)/$2,138(@有效) · 价值 $3,162 · ROI 1.03x / 1.48x** —— 与 `23_` 完全对齐。
- ☠ **无锚项判定改成动态**（`i not in dig_budget_1000.GEM` 即无锚）：dev_festival 已把 L61 换成 `180058 海盗女王（纪念卡）`、L100 换成 `5301702 永恒誓约·赛米拉（返场英雄皮肤）`，
  老脚本写死 `54001/54002` 会**静默把它们当 0 价值又不打标**。带 `*` 的 ROI = 该关含无锚项、真实 ROI 更高。
- ⏳ **同页其余段落仍是 09-16 老版**（A2 数据源写 @ed6578d6；一~七节仍叫「能量铲/核心电量」，实际已换皮成「打捞铲/打捞币」；第二节 30 条体检清单里已修的没回勾）——用户只让改第八节，其余没动。

### 09-21 追加：第九节也刷了 + 页签「哪段是活的」台账

用户问「不是核心电量都砍掉了吗，怎么还有」——**前提要先校正**：
**8501002（旧名核心电量，现名打捞币）不是整个删掉，MR !806 砍的只是「关卡通关奖励里发币」这一路。**
实查 `@27e9d7e7`：关卡奖励里 0 处（主线 100 关 + 奖励关 -1~-15 + 特殊关 9995-9999 全清），
但 `ActvDigKeys.HangUpCoinItem=8501002` 挂机 5 档仍产（3/10/15/20/30 每分钟）、
`ActvExchange` 两行仍消耗（500币=1铲 / 4500币=10铲）。
⇒ 🔴 **原来的 🔴「兑换店吃满 19 万币、关卡只产 6,580」升级了：关卡侧现在一个币都不产，全靠挂机**，挂机产率未量这件事变硬。

同批把**第九节（奖励关 -1~-15 + 特殊/循环关，行 A323:J342）**也按同口径刷了（同一个
`tools/dig_sheet_level_block.py --write`，两块一起写）。那块原来错在：L-1/-2 写「核心电量×80/×120」实配是驯养经验 20000/25000、
L-11/-12 写「核心电量×830/×960」实配是冒险阅历 150000/驯养经验 200000、免费奖励列全叫「能量铲」、
-7~-10/-13~-15 与 9998 的「养成材料自选宝箱」实为「深海自选箱」。

**☠ 通用教训（换皮案通用）**：*一次配置替换（!806）会同时制造两类页面陈旧，扫一类会漏另一类* ——
①**数据旧**（奖励内容整个换了）②**称呼旧**（道具 Item.Name 换皮改名：能量铲/核心电量 → 打捞铲/打捞币）。
判据：拿 Item 表现名**全页扫旧名**（本次扫出 42 处），别只对数字。

**页签 `X3-挖孔(异星探索)` 分段状态台账（接手先看这个，别整页当真源）**：
| 段 | 行 | 状态 |
|---|---|---|
| 八、主线关卡明细 | 202-302 | ✅ FINAL @27e9d7e7（09-21 重刷，A-Q 双成本锚） |
| 九、奖励关/特殊关 | 323-342 | ✅ FINAL @27e9d7e7（09-21 重刷） |
| 一~七 / 十~十一 | 1-200 / 344- | ⚠️ 09-16 @ed6578d6 老版，旧道具名，第二节 30 条体检已修的没回勾 |
| 十二、方案 A（补钻石+VIP点） | 409-436 | ✅ 已落地、仍有效 |
| 十二、方案 B（关卡奖励 ×1.725） | 437-557 | ✅ **09-21 已处理**：本体清空，换成 5 行作废存根（为什么废/现在看哪/原内容在备份页签）|
| 十三、09-17 第二批落地(MR !776) | 559- | ✅ **有效**（累充9档/每日豪礼/连锁链免费档＝实际落地记录，不是提案）☠ 我上一轮错判成"作废"，已订正 |

**09-21 第三轮（用户第二次指「为啥这里还有」后动手，不再问）**：
- **方案 B 整段清空 + 作废存根**（行 437-557）。废因三条：①真落地的是 !806 换品类 + !825 抬档，**不是**按 ×1.725 放大同一批道具；②它的「现内容」列自己就过期（L2 实配已是驯养经验×20000）；③系数 1.725 建在订正前的分段 ROI 上。原内容原样躺在备份页签 `_bak_0921_X3-挖孔(异星探索)` 同位置行 437-557。
- **全页改名**（换皮后 Item.Name 为准）：能量铲→打捞铲、核心电量/电量→打捞币、无人机补给站→海港补给站、"500电/铲"→"500币/铲"，共 38 行。
- **两处顺带数据订正**（不只是改名）：A164/B164「关卡通关另给 6,580 币」→ **0（已取消）**；疑点#11 的 D24 同步改成「关卡奖励现在 0 币 ⇒ 100% 靠挂机」。
- ☠ **改名脚本要排除自己写的作废存根**：存根里「核心电量→打捞币」是有意引用旧名，被全局替换会改成「打捞币→打捞币」。第一遍就踩了，回写修好。

### 09-21 第四轮：全页回扫（用户「把全部再扫一轮」）

**报告=`KB/产出-数值设计/X3_挖孔搬运/29_页签体检回扫_20260921.md`（体检状态唯一入口，页签第二节仍是 09-16 原稿没回勾）**；
工具=`tools/dig_page_audit.py`（逐条 say(#,判定,实值)，加条目就加一行）。基线 `origin/dev_festival @47fd07a8`（挖孔相关表与 27e9d7e7 逐字相同）。

结论压缩：**5 条已修可摘牌 / 14 条仍成立 / 10 处数字对不上 / 5 项核对通过**。要改的十处、要摘的五条全在 29_ 里，别在这重复。

**三条必须回写别处的订正**：
- 🔴→✅ **「挖孔礼包全不在 101040 白名单」这条 memory 是错的/已过时**：实查白名单 161 个，**24 个挖孔礼包全部在内** ⇒ 累充 9 档真拿得到。tools README 里「累充白名单决策未落」也已划掉。现行 $1000 = 8,080 铲（付费 7,200）/ 第 81 关 / 有效单铲 $0.1388。
- **疑点 #19 结论反转**：108501 现在 GroupId=151 且 ActvGroupSchedule 有绑定行 ⇒ 按 [[reference_x3_actvgroupschedule_binding]]「有绑定行=不提单」，原来写的"要走 iGame 单独开"不成立。
- **直售链限购已变** 3/2/1/1/1/10/15 → **1/1/1/1/1/1/5**，单日全买 11,744铲/$2,043.67 → **3,458铲/$588.89**。

☠☠ **通用坑（跨案子，最值钱的一条）：出数脚本的「分支指纹」必须跟着快照走，不能在写表那一刻现取。**
本案脚本原来写表时才跑 `git rev-parse origin/dev_festival`，而数据读的是本地 `snap/` 快照 ——
**另一个 agent 会话在中间 fetch 了一下，仓库 ref 前移，于是表里写着 @483494d9、数据却是 @27e9d7e7**，
事后根本看不出来（两个都是真 commit）。修法=拉快照时把 commit 记进 `snap/_REF.txt`，出数只读这个文件。
同族：[[feedback_verification_end_to_end]]（改完配置必刷快照）、[[feedback_check_live_status_before_reporting]]（结论必带 commit 号）。
⇒ **判据**：任何"数据源 @xxxx"的字样，问一句「这个 hash 是从数据来的，还是从仓库当前状态来的」。

⏳ 待用户拍板：A 类摘牌 + C 类改数要不要直接写回页签；以及要不要派独立 agent 二扫（[[feedback_config_finding_check_referrers_first]]）。

### 09-21 第五轮：图鉴收集里程碑「铲→万能信物」等价替换（⏳分支已提交未推）

**「图鉴那块的奖励」在哪**（找了一圈才定位，记下来省下次）：不在配置表的图鉴表里（根本没有图鉴表），
而是 **`ActvTask` ContentID=8501 / TaskType=1430（按收集件数）5 行**：850210/850220/850221/850222/850223，
阈值 5/15/25/35/40 件，奖励 85336~85340；客户端在 **`UIDigKeysAtlas`** 的进度条上领（复用弹弹乐 TaskReward 组件）。
☠ **页签上完全没有这块**，所以前四轮体检都没扫到它。

改动（分支 `feature/digkeys-atlas-reward` @ `ae6113f3`，worktree `C:/X3/gdcfg-digatlas`，**未 push 未 MR，等用户放行**）：
25件 铲×50→信物×2（10,000 钻精确）/ 35件 铲×80→信物×3（16,000→15,000，取整差 −1,000）/ 40件 铲×150→信物×6（精确）。
前两档（深海自选箱×1、×10）不含铲未动。锚=铲 200 钻、信物 5,000 钻。本地 ExportTable 通过。
**影响**：免费铲 880→600；图鉴档钻值 70,400→125,400；$1000 到第 84→**83** 关；有效单铲不变。
未定：35 件档要不要用「信物×3+传奇技能书×1」凑精确（已问用户）。

☠☠ **通用坑（第二次以不同面目出现）：出数脚本里的「事实常量」会悄悄过期，而且不报错。**
`dig_budget_1000.py` 同时踩了三个：
- `RECH_COVERS_DIG = False`（注释「白名单 31 个全是周年/航海包，挖孔一个都不在」）—— 实查白名单已扩到 **161 个、24 个挖孔礼包全在内**，
  ⇒ 所有 @有效价 结论低估：$1000 **8,080→8,830 铲**、第 81→**84 关**、有效单铲 **$0.1388→$0.1257**，满 100 关 ROI@有效 1.48x→**1.63x**。
- `FREE_SHOVEL = 600+50+80+150`、`FREE_GEM = 6400*1+6400*10` —— 写死的正是图鉴里程碑，这次一改就作废。
**全部改成读表现算**。⇒ 判据：脚本里任何「写死的表内事实 + 一句解释性注释」都要当**过期嫌疑**看，
注释越详细越危险（它记录的是**当时**的表）。同族=快照指纹那条（见上一节）、`CLAUDE.md「操作前防线：写配置表前先追完整引用链」`。

🪤 **顺带发现**：Reward 85336~85340 五行的备注**全是从成就礼包整段复制来的**（「挖孔成就礼包 通关≥25 $99.99 内容」），
与实际用途无关。我改的三行已订正，**85336/85337 两行仍是错备注**（没动，避免混进这次 diff）。

### 09-21 第六轮：图鉴收官档加码 + 万能信物曲线三方案 + L79 换纪念卡的坐标

- **图鉴 40 件档 信物×6 → ×10**（用户拍板加码，不再是等值换算）：commit `f0c8569b`，分支 `feature/digkeys-atlas-reward` 累计两提交、**仍未推**。
  三档终态 25件×2 / 35件×3 / 40件×10；图鉴里程碑总值 70,400 → **145,400 钻**。
- **万能信物曲线平滑三方案** → `KB/产出-数值设计/X3_挖孔搬运/30_万能信物曲线平滑方案_20260921.md`（⏳待选 A/B/C，建议 C）。
  求解器 `tools/dig_token_curve_flatten.py` 已固化（可复用到任何「一个道具散在 N 关」的投放）。
  ☠ **「做平」有三种互斥解释，动手前必须先定**：①每关 ROI 相同（数量∝成本，里程碑感消失）②分轨各自 ROI 恒定
  ③数量单调不减（表里曲线好看但 ROI 稍散）。光听「做平点」就开干，十有八九做成用户不要的那种。
  ☠ 分工：`seg_roi_retune.py`=**抬档**（改总量、拉到目标 ROI）；`dig_token_curve_flatten.py`=**平滑**（总量守恒、只改分布），别用混。
- **L79 要换海妖纪念卡的坐标**（用户下一步要动的）：
  页签第八节 **第 281 行**（M281 钻值 / N281 价值 / O281·P281 ROI / Q281 文案，重刷脚本会自动覆盖，别手改）；
  配置只动一行 —— `Reward__Reward.tsv` **ID=41003794**（文件第 35813 行，RewardID=85089）的 `ItemID 4800020 缚饰自选匣-紫` + `MinNum 2`；
  `ActvDigKeysLevel 850179`（Level 79 / CostNum 9 / RewardID 85089）不用动。
  海妖纪念卡候选只有两张：**180081 海妖低语**（MemorialCard 81，已被 Reward 57503/57703 投放）、**180082 深渊回响**（卡 82，已被 57603/57803 投放）。
  纪念卡**无钻锚** ⇒ 换完 L79 仍是 0 钻值、ROI 打 `*`（和现在一样）。

☠ **X3 隔离闸门会误伤只读命令**：`x3_config_isolation_gate.py` 按命令文本里出现主仓路径/`tsv_edit.py`/`ExportTable.py` 判定，
连「git show 读一个 tsv」和「heredoc 里恰好写了这些字样的文档」都会被拦。解法：读表走已有 worktree 或 `--repo <worktree>`，
写文档用 Write 工具而不是 bash heredoc。

### 09-21 第七轮：万能信物曲线按方案 B 落地

用户选 **B（双轨各自拉平，总量守恒）**，理由「有些层很奇怪，时高时低」。commit `4a1f248c`（分支累计 3 提交，**仍未推**）。
23 行 MinNum 变更（9 关原值已符合）；大奖轨 ROI 2.59~3.57x、小奖轨 0.83~1.11x、全体 0.83~3.57x（改前 0.52~4.15x）；合计 454 个不变。
决策记录 + 逐关对照 = `30_万能信物曲线平滑方案_20260921.md`（已标 ✅B 已落地）。
⚠️ 已当面告诉用户：**B 修的是 ROI 不是数量列**，数量仍有 5 处回落（大奖 L37→42/L57→63/L92→96、小奖 L70→75/L90→95），
因为那几关铲子成本本来就低；要数量也单调 = 切 C，一条命令。

**落地/复核已折进求解器**（不再留 scratchpad 脚本）：
`dig_token_curve_flatten.py --plan B --apply <worktree>` 逐格断言改、`--verify <worktree>` 重读工作区独立复核。

☠☠ **本轮最贵的教训：我做了一次「区分不了的验证」，等于没验。**
上一轮说「指纹改成读 `snap/_REF.txt`」其实**根本没落到文件上**（patch 的 `assert old in s` 里 `r'C:\x3\gdconfig'`
双写了反斜杠，与文件内容不匹配，但我只看了脚本打印的 "patched" 就信了）；随后我"验证"的方式是
**往 _REF.txt 里写 `47fd07a8`，再 grep 输出里有没有 `47fd07a8`** —— 而 git 现取的值恰好也是 47fd07a8，
**两条代码路径给出同一个答案，这个测试什么都证明不了**。直到写了个真·不同的值（分支名）才暴露。
⇒ **规则：验证一条「数据从 A 来还是从 B 来」的改动，必须让 A 和 B 给出不同的值（哨兵值）。**
   相同值下的通过 = 没验证。同族：[[feedback_verification_end_to_end]]、[[feedback_never_fabricate_tool_output]]（写完必 grep 复核）。
配套改进：`dig_sheet_level_block.py` 现在读不到 `snap/_REF.txt` 就 **SystemExit 报错**，不再偷偷回退到 git 现取；
NOTE 模板也去掉了硬编码的 `origin/dev_festival`，指纹里写什么就显示什么（现在页签上标的是分支名+sha+「未合入」）。

### 09-21 第八轮：收官大奖 L97→L99 对换 + 🔴发现纪念卡在另一条分支已做完

**对换**（commit `cc2cf6bc`，分支累计 4 提交仍未推）：用户嫌 96/97 两个里程碑挨着。
只对换**内容**不动 RewardID↔关号映射：85107(L97) 信物×48→神秘金属×74，85109(L99) 神秘金属×74→信物×48。
尾段节奏变成 L95小奖(1.44x@有效) → L96大奖(4.81x) → L97(0.90x) → L98(1.21x) → L99大奖(3.26x) → L100皮肤。
⏳ **副作用待定**：L99 贵得多（585 铲 vs L97 391 铲），同样 48 个信物 ROI 从 3.07x 掉到 **2.05x@直售**，
低于大奖轨 3.05x；要齐平需补到 ~72 个（总投放 +24 个信物 ≈ +$120）。
`dig_token_curve_flatten.py` 的 `MILESTONES` 已同步把 97 换成 99。

🔴🔴 **别重做：「中间塞新纪念卡」在 `feature/digkeys-tiamat-memcard` 上已经全做完了**
（worktree `C:/X3/gdcfg-tiamat`，**未合进 dev_festival**）。卡 = **Item 180092「紫夜迷航（纪念卡）」/ MemorialCard 92**
（☠「紫夜迷航」就是那个海妖皮肤的名字 ⇒ 用户说的「海妖的纪念卡」多半指这张，**不是** 180081 海妖低语 / 180082 深渊回响，那两张是深海节旧卡）。
已铺 **62 张**：关卡 10 关（L10×1 L20×1 L30×2 L40×2 L50×3 L61×3 L70×2 L80×3 L90×3 L100×5 = 25）+ 成就 15 档（85321-85335 各 1~4 = 37）。
L79 那条分支**没动**（仍是缚饰自选匣-紫×2）。

☠ **两条分支改同一个 `Reward__Reward.tsv`，合并顺序必须先定**：
tiamat 是**新增** 180092 行，我这条是**改** 52003 行的 MinNum，行级不重叠，
但动到同一批 RewardID（85040/85050/85060/85080/85090/85100 + 85321-85335）且 Reward 表有「同组 seq 必须连续」硬规则
（[[reference_x3_reward_table_rules]] 规则2）⇒ **合并后必须逐行核 seq + 复核 52003 那 23 行还在不在**。
建议顺序：**先合 tiamat → 我这条 rebase 上去 → 重跑 `dig_token_curve_flatten.py --verify` → 重刷页签**。
⚠️ 想给 L79 也发 180092，必须等 tiamat 先落地，否则 dev_festival 里没这个道具 = 配出断链。

⇒ 通用一条：**动某个模块的奖励前，先 grep 一遍别的 worktree/分支有没有人在同一批 RewardID 上干活**
（本机 8 个 gdconfig worktree 同时存在，隔离闸门只拦"别在主仓改"，不会告诉你"别人正在改同一张表"）。

### 09-21 第九轮：紫夜迷航纪念卡（180092）投放核算 + $400 满级改造（⏳待选甲/乙）

**报告=`KB/产出-数值设计/X3_挖孔搬运/31_紫夜迷航纪念卡投放核算_20260921.md`（该卡数值唯一入口）**；
工具=`tools/dig_memcard_path.py`（`--replan` 通用试算 / `--pacing` 拍板版节奏；`--repo` 可读未合入分支的投放）。

**卡**：Item 180092 / MemorialCard 92 / 属性组 1024，6 级；`MemorialCardLevel.Num` 是**增量**，
累计 1/4/10/22/42/**62** ⇒ 满级 62 张，而投放正好 62 张 = **必须全拿，漏一张就差一级**。

**现状（tiamat 分支）够不着目标**：满级要 **~$1,870**，$400 只到 **4 级（24 张）**；
37 张锁在成就礼包（15 档全买 $1,036.85），25 张要求通关 L100。

**与原数值的替换对比**：25 组里 **24 组纯追加、只有 L61（85071）是真替换**（海盗女王 180058 被顶掉；
180058 在远征悬赏令 15600014 另有渠道，不断链）。

**用户拍板的新分配（PLAN2，已写进脚本 dict）**：1.99/4.99/9.99 三档不给卡；两个 $99.99 档
（208516 门槛1关、208518 门槛35关）**各 15 张**；208514×3、208515×6 ⇒ 成就侧 **39 张 / $269.96 / 自带 1,910 铲**；
其余 11 档不给卡、**铲子 +10%**（共 +544 铲）。关卡侧 = 62−39 = **23 张**（用户「关卡的抠 2 张出来」）。
甲 铺到 L50 ⇒ **满级 ≈$270**（一铲都不用另买）／乙 铺到 L55 ⇒ **≈$333**（补 545 铲 ≈$63）。⏳ 待选。

☠ **评估这类「礼包里夹卡」的投放，不能用铲/$ 贪心模拟**：贪心为了铲子会跳过 208516（7.0 铲/$ 不如 208518 的 7.5），
于是永远买不到卡，结论假性偏低（我第一版就这么翻车，$400 算出只有 4 级其实是"贪心玩家"不是"集卡玩家"）。
⇒ **先按目标分人群定买法，再跑模拟**：集卡玩家 = 先买齐带卡档、余钱换铲。

🔴 **改配置前两个连带问题**：①L35 一次给 15 张，4 级直接跳 5 级，跳幅偏猛（要缓就把 208518 换成门槛更后的 $99.99 档）；
②**L61 会被掏空** —— 关卡侧前移后它不发卡，而原奖励（海盗女王）已被 tiamat 顶掉 ⇒ 变空奖励关，必须补东西。

### 09-21 第十轮：纪念卡方案甲已落地（tiamat 分支 `1974b088`，未推）

用户选**甲（关卡侧铺到 L50）**＋「208516 的自带铲也得同步」。落地全文见 `31_` 第七节，这里只留 keypoint：
成就侧 4 档 39 张（208516=15 且铲 700→**750** 对齐同价的 208518；208514=3、208515=6、208518=15），
其余 11 档删卡行 + 铲 +10%；关卡侧 23 张铺到 L50，L70/80/90/100 删卡行，**L61 恢复海盗女王 180058×1**。
⇒ 4 档自带 1,960 + 免费 600 = 2,560 铲 ≥ 通关 L50 的 2,392 ⇒ **$269.96 直接满级、不用另买铲**。
落地脚本 `tools/dig_memcard_apply_plan2.py`（22 set + 15 delrow + 5 组新增），导表通过、独立复核 62 张对上。

☠ **改哪条分支：卡只存在于 tiamat 分支 ⇒ 卡相关的数值改动必须落在 tiamat**，
不能落在 atlas 分支（那边 Item 180092 根本不存在，配出来就是断链）。判据 = 「这个道具在目标分支的 Item 表里有没有」。

☠ **Reward 表删行不一定破坏 seq 连续**：只有删「组内 seq 块中间的行」才破坏；
tiamat 的卡行都是各组块的**最后一行**，删掉仍连续（逐组核过才动手）。新增行才必须走 `reward_group_migrate.py`。

☠ **`git add -A tsv/` 会把自己留的 `.bak_*` 备份一起提交**（本轮踩了，已 reset 重提）。
⇒ 在有备份文件的 worktree 里提交，**只 add 具名文件**，别用 -A。

✅ ①**同价档铲子已统一**（commit `6262c330`，用户「都统一下统一700和350」）：基线 $99.99=**700** / $49.99=**350**，
非放卡档在基线上 +10%。终态 $1.99=22 / $4.99=44 / $9.99=88 / $19.99=160 / $49.99 带卡350·非卡385 / $99.99 带卡700×2·非卡770×7。
带卡 4 档自带铲 1,960→**1,910**，+免费 600 = 2,510 仍 ≥ 通关 L50 的 2,392 ⇒「$269.96 即满级」结论不变。
☠ 注意这一步**撤回了上一提交「208516 对齐 208518=750」的做法** —— 同一天里同一个格子被改了两次（700→750→700），
看 diff 要认最后一次；这类「先局部对齐、后全局统一」的往返，提交信息里必须写明撤回了什么，否则接手人会以为是反复横跳。
🔴 遗留：
②两条未推分支都动 `Reward__Reward.tsv`，**先合 tiamat → atlas rebase → `dig_token_curve_flatten.py --verify`**。

### 09-21 第十一轮：页签刷成「两条分支的合并态」（第七、八节）

用户「更新一下谷歌文档」。挖孔数值现在分在两条**都没推**的分支上，页签要展示的是二者合并后的样子。

- **真 git merge 试过一次**：`git merge feature/digkeys-tiamat-memcard` 进 atlas —— 合并驱动自动合 46 行、**剩 5 处冲突**，
  已 `merge --abort` 回滚，没留残局。真落地仍按「先合 tiamat → atlas rebase」。
- **页签用「合并预览」**：`tools/dig_merge_preview_snap.py` 行级 3-way（key=RewardID+ItemID，A 改过取 A、否则 B 改过取 B）。
  刷了**第八节**（202-302，关卡侧纪念卡 23 张 + L61 海盗女王回归）和**第七节**（183-199，新增「紫夜迷航」列，总铲 7,350→7,839）。
  B201/B182 的数据源如实标成「A+B 合并预览（两条均未推，非 dev_festival 实况）」。
- ⏳ **真 merge 时有 1 处要人工判**：`85055/52003`（L45 万能信物）—— A 改成 4、B 是 seq 迁移后的 3，**取 A 的 4**。

☠☠ **三条新坑，都是这次现踩的**：
1. **合并两条分支的产物时，别用「按行类型/按文件整体选边」**。我第一版写「卡行取 B、其余取 A」，
   直接把 B 在成就档上做的铲子 +10%/基线统一**整批吃掉**，页签刷出来还是旧铲数（20/40/80/300…）。
   ⇒ 必须**逐格对 base 判谁动过**（key=业务主键，不是行号），两边都动同一格才叫冲突。
2. **合并预览要连「只在一侧新增的道具表」一起同步**：Item 180092 只在 B 的 `Item__Item.tsv` 里，
   不同步的话页签显示成裸 ID「180092×1」而不是道具名。
3. **3-way 比较要去掉行尾空列**，否则 seq 迁移工具重写行时尾部列数变化会**误报冲突**（本案就误报了一格）。
   同理要忽略 col0(seq) 和备注列——那两列本来就两边各自变。
4. 性能：36k 行的表，别在逐行循环里做 `set 差集/sorted`（O(n²)，实测跑到分钟级被超时打断），先按组建索引。

### 09-21 第十二轮：里程碑表改「实付口径」+ 上榜门槛测算

**① 累计里程碑表（页签行 90-103）口径纠正**（用户：「这块没按实际付费吧」）：
原来那列「累计消费」写的是**标价 = 铲数 × 直售锚 $0.20**，不是玩家真花的钱。
现在并列两列，倍数以**实付**为准。工具 `tools/dig_sheet_milestone_block.py`。
满 100 关：**实付 ≈$1,790** / 标价 $3,079 / 价值 $3,162 ⇒ 实付倍数 **1.77x**。
（旧记的 $1,802 是成就档 +10% 铲与累充生效前的，已作废。）
☠ **前 30 关实付倍数 12.76x 是假甜**——免费铲 600 把几乎覆盖到 L30，分母极小；看深度要看 L50 之后。
⇒ 通用：**「实付 ROI」在免费供给覆盖得到的前段没有意义**，报这类曲线必须同时说明免费侧覆盖到哪一关。

**② 顺带订正页签行 105**：「挖孔没有配累充」是 09-16 旧状态 ⇒ 累充在独立活动 101040（9 档返 3,000 铲），
且 24 个挖孔礼包已全在 `RechargePointPackWhitelist`（161 个）里。

**③ 上榜门槛测算（用户：应该 $800 以上才上榜）**：
🔑 **挖孔的排行分 = 当前主线进度关号（1~100）**，不是积分/消耗——
`server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.DigKeys.Resolver.cs:422 GetDigKeysRankScore`
（奖励关期间取将回归的普通关；特殊/循环关返回 0 不上报）。所以「上榜积分要求」＝「通关到第几关」。
实付反查：第79关 $759.84 / **$800 → 第 79 关** / 第80关 $809.76 / 第81关 $849.79。
⇒ 建议 **`Rank__RankCfg.tsv` 的 2085.RankCondition：1 → 79**（想更紧就 80，对应实付 $809.76）。
🔴 现状 **RankCondition=1 = 谁都能上榜**，MaxRankSize=100 会被白嫖玩家占满。⏳ 待用户点数字后改。

### 09-21 第十三轮：未上榜文案链路 + 打捞币超产（两条只查不改，结论留档）

**① 未上榜文案 / 上榜门槛提示的链路（查清了，零新增就能出提示）**
挖孔的榜不自绘，走通用跨服榜：`UIDigKeys.cs:232 → UIHelper.ShowActivityRank(RankID=2085)`。
- 未上榜显示通用文案 **`Text_Unranked`=「未上榜」/Not ranked**（18 语种齐、已校对），**只有三个字，不说门槛**。
- 🔑 引擎自带门槛提示：**`UIHelper.Rank.cs:23 ShowRankCondition()`** 读 `RankCfg.RankCondition`，
  非 0 就用 **`Text_Rank_Condition_Tip`** 渲染成「上榜条件：X」；**==0 时直接把该行清空**。
  ⇒ **把 2085 的 RankCondition 从 1 改成 79/80，提示会自动出现，不用新增文案、不改代码**；
  代价是措辞是通用数字（玩家要自己反应过来「79」＝通关 79 关，因为挖孔排行分就是关号）。
- ☠ **别拿黑市当参考实现**：黑市自己另做了一套 `Text_BlackMarket_RankCondition_*`，不读 `RankCfg.RankCondition`。

**② 🔴 打捞币会大幅超产，且溢出无出口**
产出只剩挂机（!806 后关卡侧 0 产币），消耗只有补给站，**上限 190,000 币**（500×200 + 4500×20 = 400 铲）。
`HangUpMaxMinutes=360`（6h 一满）。按每天收 3 次（18h）算 14 天：
41-60关 226,800（1.2×上限）／61-80关 302,400（1.6×）／**81+ 453,600（2.4×）**；24h 满收则 81+ 达 604,800（3.2×）。
吃满 19 万所需天数：3/分档 44 天、10/分 13.2、15/分 8.8、20/分 6.6、**30/分 4.4 天**。
⇒ **推过 41 关的玩家 14 天内必然超产**，多出来的币没地方花，而 `ItemRecycle` **至今为空**（体检疑点#16）⇒ 活动结束烂在背包。
三条修法（⏳待用户定）：①抬兑换上限（等于多送铲，要重算 ROI）②**降高段挂机产率**（81+ 从 30/分降到 10~12/分即可贴合上限）
③给溢出找出口（补给站加「币换养成材料」无限档 / 配 ItemRecycle 折钻回收）。建议 ②+③（不动铲子投放，ROI 不用重算）。

### 09-21 第十四轮：打捞币溢出的「加速兑换档」设计（ROI 5%，⏳待落地）

用户：「做个加速作为消耗出口，ROI 要够低，5% 差不多」。

**定价公式（可复用到任何「货币沉淀池」）**：ROI = 道具钻值 ÷ (币数 × 币单价)
⇒ **币价 = 道具钻值 ÷ 目标ROI ÷ 币单价**。本案 币单价 0.4 钻 / 目标 5% ⇒ **币价 = 道具钻值 × 50**。

| ItemID | 道具 | 钻值 | 币价 | 实际ROI |
|---|---|---|---|---|
| 11002 | 5分钟通用加速 | 67 | 3,500 | 4.8% |
| **11003** | **30分钟通用加速** | 400 | **20,000** | 5.0% |
| **11004** | **1小时通用加速** | 800 | **40,000** | 5.0% |
| 11005 / 11006 | 3小时 / 8小时 | 2,400 / 6,400 | 120,000 / 320,000 | 5.0% |

**建议放 11003 + 11004 两档、都不限购**（它就是溢出水池，限购＝又造一个新上限）。
落地＝`ActvExchange` 给 ContentID=8501 加 2 行（现有 850101/850102 两行），配在 **tiamat 分支**，导表后刷页签第五节。

⚠️ 两点前提说明白：
- **11004=800 钻是本案已有的估值锚**（`dig_budget_1000.GEM`），11003/11005/11006 是**按时长线性推的**——
  全仓 `Shop__ShopItemCfg` 里**没有加速的钻价锚**可对（实查 0 命中），线性假设要在文档里挑明。
- **吸收量有限**：14 天每天收 3 次，81+ 段溢出 263,600 币 ⇒ 只换 6.6 个 1 小时加速（≈5,300 钻 ≈$5.3）。
  ⇒ ☠ **加速档只解决「币有地方花」，不解决「币产太多」**；根因仍是高段挂机产率（81+ 30/分 vs 上限 190,000）。
  两件要一起做：**兑换加档（兜底）+ 降高段产率（对齐）**。

### 09-21 第十五轮：两条分支已合入 dev_festival（MR !834）+ 循环关改自选箱（MR !835）

**MR !834 已合入 `x3/gdconfig` dev_festival（merge `3368c4f4`）**：一条 MR 装下纪念卡$400满级方案甲 +
信物曲线方案B + 图鉴里程碑 + L97↔L99 + 同价档统一 + 5分钟加速沉淀池。
**MR !835（循环关）已开、待合**：Reward 85130 传奇技能书×2 → **深海自选箱×1**，同时 `850220.CostNum 0→2`
（不改 CostNum 的话，无限回卷关的白嫖额度从 2,000 钻/轮抬到 6,400 钻/轮；改后单轮 ~103 铲=$20.6 换 $6.40 ⇒ **ROI 0.31x**，与 9995-9998 的 0.36x 对齐）。

☠☠ **合并两次都踩到「合并驱动静默吃行」，两次成因不同，都只有审计能抓**：
1. **与上游合：seq 撞号**（col0 41004095-98）—— 我方挖孔卡行 vs 上游新增航海行抢同一批 col0，
   驱动报 `row_add_conflict` 后**保留本地、丢掉上游 4 行**。解法＝`reward_group_migrate.py --start-seq` 把我方整组迁到空闲段腾号，再把上游行原样补回。
2. **两分支互合：`row_local_deleted_remote_modified`** —— 一侧做过 seq 迁移（老 seq 行被判"删除"），另一侧改的正是老 seq 行上的数值。
   解法＝「**数值取改动侧、行位置取迁移侧**」，逐条把数值写回迁移后的行（本案 L40→4 / L45→4 / L70→11 / L80→8）。
⇒ 审计脚本已固化：**`KB\方法论\tools\x3_reward_merge_audit.py`**（键=(RewardID,ItemID)，**禁用 col0 当主键**，
四份对比 base/我方/上游/结果，输出三类异常：丢了的新增、没生效的改动、凭空多出来的行）。

**AI 审查机器人误判要留档**：MR !834 的 pf-robot 报「L61 仍是 180058、少发 3 张紫夜迷航、满级需求达不成」。
**是它错**——L61 保留海盗女王是本次有意设计（卡全部前移到 ≤L50，L61 删卡行后会空奖励故恢复原值），
总量仍 23+39=62 刚好满级。已在 MR 里回复说明，防止别人照它的建议回改。
⇒ 通用：**AI 审查的「缺失/不一致」结论建立在它猜的设计意图上；与本次决策冲突时以决策记录为准，但必须回帖说明**，否则下一个人会"修"回去。

🔴🔴 **我自己的流程失误（最该记的一条）：开工没读 memory 就动手，提错了仓。**
memory 里今天已经有 `reference_x3_gdconfig_truth.md` 的 09-21 条目写着
**「配置真源已并进 x3-project 仓（`C:\x3-project\gdconfig\tsv\`，远端 `x3/x3-project`），旧独立仓不再是提交口，各提一份到 master、festival」**，
我全程用的是旧仓 `C:\x3\gdconfig` 的 worktree，两条 MR 都提进了 `x3/gdconfig`。
实查：x3-project **自己跟踪 554 个 `gdconfig/tsv/` 文件**（不是子模块），其 dev_festival 里**没有今天任何改动**
（ActvExchange 8501 仍 2 行、Item 无 180092）；而旧仓 dev_festival 今天仍被别人合了航海/深渊多笔、AI 审查也在跑 ⇒ 现状像「双仓并存」。
⏳ 已把三个选项（双写 / 只认 x3-project 回滚重提 / 只认旧仓并订正那条 memory）摆给用户，等他定了再改 memory。
⇒ **规则重申：X3 配置类任务开工第一步就是读 `reference_x3_gdconfig_truth.md`**（路径/提交口会变），别凭上一轮的肌肉记忆。

### 09-21 第十六轮：改提 x3-project（MR !2605），用户定「只 MR project 里的配置仓 + 轻量化」

用户裁定：**配置改动只 MR 到 x3-project 的 `gdconfig/`**，旧独立仓 `x3/gdconfig` 不再是提交口；
而且要**轻量化**（别 checkout）。规矩已写进 `reference_x3_gdconfig_truth.md` 置顶，本条只记本案落点。

**x3-project MR !2605**（`feature/digkeys-numbers-df-20260921` @ `cb0e6bbb` → dev_festival）
＝ 旧仓 MR !834 + !835 的等价内容，7 张表：Reward(整组搬52组,37805行) / Item+1 / MemorialCard+1 /
MemorialCardLevel+6 / ActvExchange+1 / ActvDigKeysLevel改1 / i18n Text+19。
旧仓侧：**!834 已合入 `x3/gdconfig` dev_festival**（`3368c4f4`）、**!835 循环关待合** —— 等用户确认旧仓彻底停用后再关/留言。

☠ **零 checkout 的代价：本仓没跑导表**。同内容在旧仓跑过 `ExportTable.py` 通过，
且最容易炸导表的 seq 结构已三重自检（唯一/组内连续/与源逐字节一致），已在 MR 描述里挑明请 CI 把关。
⇒ 通用：**API 直提 = 放弃了本地导表这道闸**，必须在 MR 里写清"哪道验证没做、为什么、谁来补"，不能默默跳过。

☠ **盘满是这次一切绕路的根因**：C 盘 477G 只剩 13G（98%）。`git worktree add` 带 LFS 的仓直接
`No space left on device` + `smudge filter lfs failed`。下次做 X3 配置前先看一眼剩余空间
（腾盘地图见 [[reference_disk_migration_20260713]]）。

### 09-21 第十七轮：本地可测状态确认（只读取证，未改配置）

**本地有全量内容**：worktree `C:\X3\gdcfg-tiamat`，分支 `feature/digkeys-cycle-level`，
HEAD = 「dev_festival 合并结果 + 循环关改动」＝ 旧仓 MR !834 + !835 的全部内容。
导表产物 `temp_dev/ProtoGen/*.bytes` 时间戳 09-21 18:02-18:03（最后一次 ExportTable）。

**验产物不看时间戳、直接解二进制**（命令记下来，省得下次又猜）：
```
python ~/.claude/skills/x3-config-export/scripts/decode_protogen_reward.py \
       C:/X3/gdcfg-tiamat/temp_dev/ProtoGen/Reward.bytes 85130 85338 85340 85326 85071
```
☠ 该脚本是**位置参数**（`<bytes路径> <RewardID...>`），**没有 `--file/--reward`**，写成 flag 会 ValueError。

实测结果（全部正确）：85130 循环关=`8501003×1`（深海自选箱）／85338=`52003×2`／85340=`52003×10`／
85326 成就208516=铲700+VIP500+钻50000+**`180092×15`**（铲子已统一回 700）／85071 L61=`180058×1`（海盗女王未被误改）。

**要真机/本地服测的两个前置**：
① ProtoGen **共 4 份**（client 实体 + server/Resource 软链 + Game/Map/Center 三份 bin 实体拷贝），
读哪份看进程 cwd ⇒ 四份全喂 + md5 对账（`x3_protogen_feed_check.py`），只拷一份就是「改了没变化」。
见 [[reference_x3_local_server_truth]]。
② **C 盘只剩 13G（98%）**，起服写日志 + Unity 重导入很吃空间；连客户端真机那条路大概不够，先腾盘。

⏳ 已把 A（只验配置/数值层，几乎不吃盘）/ B（连客户端看界面）两条测法摆给用户选。
⚠️ 注意 **x3-project 的 MR !2605 还没合**，所以「拉 x3-project dev_festival 来测」拿不到这批内容，
要测只能用上面那个 worktree 的产物，或先把 !2605 合掉。

### 09-21 第十八轮：为 Unity 真机测试喂配置（17 张表三处全绿，⏳服务端热更卡住）

用户选 B（要测 Unity）。已把 `C:\X3\gdcfg-tiamat\temp_dev\ProtoGen` 的产物喂到**三处**
（client / GameServer bin / MapServer bin），**17 张挖孔配置面的表 + i18n cn/en/zh 四处 md5 全一致**：
Reward・Item・ActvExchange・ActvDigKeysLevel・ActvDigKeys・ActvDigKeysTreasure・ActvDigKeysHangUp・
ActvOnline・ActvTask・Pack・AchievePack・ChainPack・ItemObtain・RankCfg・RankRewardSlotCfg・
MemorialCard・MemorialCardLevel。`AllTableDataMd5.txt` 只改对应行（没整份替换）。

☠ **只喂"我改过的表"是不够的**：`x3_protogen_feed_check.py` 一扫发现客户端有 **70 张表**与我的导出不一致
（客户端那份来自别的会话/别的基线，mtime 09-21 14:47）。其中**挖孔配置面**的 ActvOnline / ActvTask / Pack /
ActvDigKeysTreasure / ItemObtain / RankCfg / RankRewardSlotCfg 都在里面 ⇒ 只喂 Reward/Item 会测出"半新半旧"的假结果。
⇒ **判据：把"这个功能读到的所有表"当一个整体喂**，不是只喂 diff 里出现的表。（全喂 70 张会砸别人在途状态，不做。）

🔴 **覆盖了别人在途的测试状态，已全量备份**：`client/.../ProtoGen/` 原有 **75 个未提交 .bytes 改动**，
我覆盖的 17 张里 Reward/Item/ActvExchange/ActvDigKeysTreasure/ActvOnline/ActvTask/Pack/ItemObtain/
RankCfg/RankRewardSlotCfg 都是他们改过的。原文备份在 **`C:\X3\_protogen_bak_0921\{client,gs,ms}\`（121M）**。
☠ **还原必须用这个备份，不能 `git checkout -- .../ProtoGen/`** —— 那会把别人那 75 个改动一起冲掉。

⏳ **卡点：`!gm ReloadGameServer` 不生效**。3080 是活的（日志在跑、玩家 30978 在线、端口 26080 通），
GM 发出去了但日志里**零 Reload 记录**（等 4s 无输出）。本机这台服是 **`GameServer.exe` 起的、不是 `dotnet run`**，
怀疑 GM 通道形态不同。⇒ 已把两条路摆给用户：A 重启本地服（最稳，配置已在 bin 里）／B 只在 Unity 退 Play 重进
（客户端侧够了，但服务端没热更会表现成"界面对了、实际发奖还是老的"）。

### 09-21 第十九轮：Unity 真机测试 —— 纪念卡图不对，锁定在 Unity 侧（配置五层全绿）

用户截图：弹窗里「紫夜迷航（纪念卡）」文案/属性（斗士攻击 +5.00%）都对，**图是另一张圣诞立绘**。
按新沉淀的五层排查序（见 [[workflow_x3_dk_registration]]）逐层查完，**前四层全绿**：
配置 `MemorialCard 92` 指 `DK_img_memorial_card_92_face1` → `Display_Memory.asset` 有注册（guid `757c053c…`）
→ `Path_Memory.asset` 的 `keys` 与 `values` 都有，objPath = `Assets/Resources/MemorialCardUpgrade/Tiamat/tiamat_t2_face1.png`
→ 该 PNG 1,045,282 字节真文件（非 LFS 指针）、`.meta` guid 与 DK 一致。
⇒ **问题在第 5 层 Unity**：要么 AssetDatabase 没导入那 4 张图（09-20 直接拷进 Resources 的），
要么就是 09-20 记的那两道闸门没跑（**DK 面板 LoadFromDisk→Save 顺序不能反** / **跑一次 UI 代码生成**），
最后**退出 Play 再进**。已把这四步交给用户在 Editor 里点。

⏳ 另一条仍悬着：**`!gm ReloadGameServer` 不生效**（日志零 Reload），所以现在界面数值是客户端 bytes 驱动的，
**服务端发奖/扣铲还是老逻辑**；要完整验流程需重启 3080（等用户点头）。

### 09-21 第二十轮：图标链也查完（全绿）+ 关卡奖励预览只有 1 个展示位

用户第二张图＝**关卡奖励预览**，两个问题：
1. **纪念卡资源还是不出来** —— 这次查的是**图标链**（与上一轮的立绘链是两条独立链，见 [[workflow_x3_dk_registration]] 补1）：
   `Item 180092.DK_Icon = DK_icon_card_image_92` → `Display_Item.asset` 有（guid `c54e1af6…`）→
   `Path_Item.asset` objPath = `Assets/Res/UI/Spirits/ItemIcons/icon_card_image_92.png` → guid 反查命中 meta →
   PNG **73,336 字节真文件**（非 LFS 指针）。**逐层与能正常显示的卡 91 完全同规格 ⇒ 配置侧无问题**。
   结论同上一轮：**Unity AssetDatabase 没导入 09-20 拷进去的那批资源**（Editor.log 播 liuliu 的视频是铁证）。
   已给用户三目录 Reimport + DK 面板 LoadFromDisk→Save + 退 Play 重进，判据＝Inspector 里 Texture Type 是 Sprite。
2. 🔴 **关卡奖励预览每关只有 1 个展示位**（截图里 L5 第二个图标被面板右缘切掉）⇒ 现在"原奖励 + 纪念卡"两件的配法在 UI 上放不下。
   两个选项已摆给用户：**甲 纪念卡替换原奖励**（那 10 关钻值归零、ROI 掉，纪念卡无价格锚）／
   **乙 纪念卡挪到图鉴里程碑线**（独立弹窗无此限制，关卡奖励不动）。我倾向乙。⏳待拍板。
   该限制已写进 GUI 归口文档 `KB\方法论\活动程序开发\X3客户端GUI知识.md`。

### 09-21 第二十一轮：接上 Unity HTTP 桥，定位到「DK 路径解析为空」（我上一轮判错已订正）

用户「那你导入�test」⇒ 找到工程自带的 **EditorDebugMCP HTTP 桥 `127.0.0.1:21891/invoke`**
（不用 MCP、和 cwd 无关，工具已固化 `KB\方法论\tools\x3_unity_bridge.py`），直接问跑着的 Editor：

- **资源其实早就导入好了**（reimport 前 `LoadAssetAtPath(...,Sprite)` 已返回 Sprite，guid 对得上）
  ⇒ **我上一轮"Unity 没导入"的结论是错的，已在 [[workflow_x3_dk_registration]] 补3 里订正**。
- 真信号：**`HasDisplayKeyAsset`=True 但 `ToDisplayKeyAssetPath`=空**（卡 92 的图标/立绘/视频三个 DK 全是空；
  对照卡 91 有正常路径）⇒ 运行时拿不到资源才回落成别的卡（第一张图播 liuliu 的视频）。
- 两个候选因：①DK 面板 `LoadFromDisk→Save` 顺序反过导致运行时那份 objPath 被刷空；
  ②Play 会话（20:24 起）早于 Path 资产改动，DK 表是 Play 启动预载的。
⏳ 已请用户**退 Play 再进**，我用桥复查 `ToDisplayKeyAssetPath`；还空就得在 DK 面板 LoadFromDisk→Save 重生成。

⏳ 仍待拍板：关卡奖励预览只有 1 个展示位 ⇒ 纪念卡走**甲 替换原奖励** 还是 **乙 挪到图鉴里程碑线**。

### 09-21 第二十二轮：纪念卡图错的真因＝**客户端把卡 92 和卡 87 拼在一起**（配置/DK/资源全对）

退 Play 重进后我用桥复查：**卡 92 三个 DK 全部解析出正确路径**
（icon→`ItemIcons/icon_card_image_92.png`、立绘→`MemorialCardUpgrade/Tiamat/tiamat_t2_face1.png`、
视频→`Res/Video/Memory/tiamat_t2_face2_dynamic.mp4`）⇒ **「Play 预载旧 DK 表」那条已解决**。
但界面还是圣诞图，Editor.log 仍在播 `liuliu_t2_face2_dynamic.mp4`。

**定位结论（证据链完整）**：
- 界面上的属性「斗士攻击 +5.00%」＝**卡 92**（组 1024 / PropType 220003 / L1=500）
- 立绘与视频＝**卡 87 周年私誓**（组 1019 猎人攻击）
- `git grep -ln "liuliu_t2_face2_dynamic" -- 'client/**'` 只命中 `Path_Video.asset` + `MemorialCard.bytes`，
  而 tsv 里 `liuliu` **只配在卡 87 那一行**；卡 92 那行 `PreviewFace2ResourcePath` /
  `PreviewDynamic2AssetPath` / `DK_Dynamic1/2` / `DK_ImageBig2` 逐字正确。
⇒ **属性用对了 cardId、图走另一条路径拿到了别的卡 = `UIMemorialCardPreview` 的代码 BUG**，
与本次数值改动无关，是 09-20 那批纪念卡客户端代码的遗留。
伴生信号：日志有 `UIVideoPlayer.FallbackDirectPlay` ⇒ 走了兜底直播放分支。
怀疑点：`ShowLevelOneDynamicFace()`（`UIMemorialCardPreview.cs:240`，调用链 166→197→240）
取的是「玩家已拥有的卡列表里的某一张（默认/选中）」而不是传入的 cardId——玩家号上持有卡 87。
⏳ 下一步（已问用户）：读 `UIMemorialCardPreview.cs` 166/197/240 附近定位到具体取值行，
按分工出「节点契约/改法」交程序改（[[feedback_gui_split_code_vs_prefab]]）。

⏳ 另仍待拍板：关卡奖励预览只有 1 个展示位 ⇒ 纪念卡走**甲 替换原奖励**还是**乙 挪到图鉴里程碑线**。

### 09-21 第二十三轮：两个"资源问题"都定位并修掉（都不是资源，是喂表漏/被盖）

**① 卡名空白** ＝ 客户端 i18n 缺 `TXT_MemorialCard_Name_92`。
`CfgProtoTextEx.cs:4561` 的 `Name` 是**拼 key 再查 i18n**（`CheckAndConvertCfgTxtToEmpty`），查不到返回空串。
我 21:0x 喂过 i18n 且 md5 当时对得上，23:4x 复查发现 `cn.bytes` 已被**别的会话盖回旧版**
（`85061b33` → `c94f07e9`）⇒ 已重喂 cn/zh/en，md5 三处全绿、key 在里面。

**② 图是卡 87（圣诞立绘）** ＝ 客户端 `ActvVoyage.bytes` 旧。
挖孔的纪念卡入口 `UIDigKeys.MemCardPreview.cs:78-79` **复用航海表**取 id：
`CActvVoyage.I(ContentID=8501)?.MemorialCardPreviewID`。配置里那行是对的（8501→**92**），
但桥查运行时得到 **0** ⇒ 我喂的 17 张表里**没有 ActvVoyage**。已补喂
`ActvVoyage.bytes` + `ActvVoyageOtherReward.bytes`（三处 md5 全绿）。
⇒ 代码/配置/DK/资源都没问题，纯粹是**喂表清单漏了一张**。

**排查过程中排除掉的**（留档免得重查）：资源文件真实存在且已导入成 Sprite、DK 三条链注册与 objPath 都对、
`TryResolve` 代码逻辑正确（poster 与 video 都取同一张卡自己的字段）、i18n 行本身完整无重复。

⏳ 等用户退 Play 重进，我用桥坐实两项：`CActvVoyage.I(8501).MemorialCardPreviewID` 应为 **92**、
`CMemorialCard.I(92).Name` 应为 **TXT_MemorialCard_Name_92**。
⚠️ 风险仍在：别的会话还在写同一个 ProtoGen 目录，我的喂表可能再被盖；症状复现先比 md5。

### 2026-09-22 卡92（紫夜迷航）Unity 验收 —— 资源/本地化/BUFF 三件事收口
- **灰格子根因 = 运行时 DK 表旧**，不是资源没导入。`Tools/X3/DisplayKey/Save Runtime Path Assets`
  重建后卡 92 的 face1/face2/memory1/memory2 + `DK_icon_card_image_92` + 两条 video DK **全部解析到路径**，
  与卡 91 一一对位。☠ 这一刀同时**静默清掉 30 个"只写 Path 没登记 Display"的裸键**（含挖孔 HUD 图标），
  已全部补登记恢复、`displaykey_gate.py --pre-save` 现在 exit 0 —— 细节与铁律见 [[workflow_x3_dk_registration]] 补 5。
- **本地化**：25 条 `Text_MemorialCard_Preview_*` 已在 cn/en 等 16 语种 bytes 里；卡名/留言走
  `TXT_MemorialCard_Name_92`/`Desc_92`，导表产物已确认有。界面显示 key 原文 = Play 起在喂表之前，退 Play 重进即可。
- **BUFF 改海妖血量满级 30%**：`PropType 220003(斗士攻击) → 26003`，PropNum 250/600/1100/1700/2350/3000
  （万分比 ⇒ 2.5%→30%），Power ×4 同比。☠ 中间踩过 `120234`（同 AttrID 6003 但 CalcType=1 是绝对值），
  选号铁律记在 [[reference_x3_cosmetic_attribute_chains]]。
- 提交口：**x3-project 配置仓 MR !2608**（buff + 25 条 i18n）；数值批次 MR !2605 已 merged 进 dev_festival。
- ⏳ 仍待办：纪念卡「只有一个奖励展示位置」的甲/乙方案未拍板；`Rank__RankCfg` 2085 `RankCondition` 上榜门槛待定数。

### 2026-09-22 关卡奖走「甲 替换原奖励」已落地 + 遗留一个待决（从 MEMORY 索引回迁）
- 关卡奖励预览只有 1 个展示位那个分歧，最后定 **甲案：纪念卡替换原奖励**，
  提交口 **MR !2615**（x3-project 配置仓），与 BUFF 那批 **MR !2608** 一起**已合入 dev_festival**。
  ⇒ 上面第二十轮/第二十二轮里写「⏳待拍板 甲/乙」的段落以此为准，已作废。
- 🔴 **仍待决**：曲线平滑时**撤下来的 16 个万能信物（L30~L50 段）补不补回去**。
  补 = 那段 ROI 回抬、与 §有效价口径需重跑；不补 = L30-50 段养成投放偏薄。用户未拍板。

## ✅ 已修：92 卡（紫夜迷航/提亚马特）的 Dialogue 行一度从没落地

2026-09-22 被 x3-project 的 pre-push 配置审查闸报出来：
`MemorialCard__MemorialCard.tsv` row 92 的 `Memory1Dialogue=920101` / `Memory2Dialogue=920201`
指向 `Dialogue__Dialogue.tsv` 里**不存在的行**。

已核实的范围（三处都查过，全无）：
- `git log --all -S"920101" -- gdconfig/tsv/Dialogue__Dialogue.tsv` -> 全仓历史零命中
- 迁移前的旧独立配置仓 `C:\x3\gdconfig	sv\Dialogue__Dialogue.tsv` -> 也没有
- 但 i18n 是齐的：`TXT_Dialogue_DialogueTxt_920101~920106 / 920201~920206` 与
  `TXT_Dialogue_RoleName_9201xx` 都已在 dev_festival 上

=> 当时只填了 MemorialCard 侧的计划 ID 和文案，**Dialogue 表本体 12 行没建**。
补行时照 85 卡（`853101`/`853201`）的样式来：Dialogue 行要串 NextID 链、给
`DK_Role_F_xx` / `DK_Role_Spine_xx` 立绘与语音 ID，不是纯文本行。

影响面：这条断链在 **dev_festival 上就存在**，任何 push 只要让 MemorialCard 表
进入闸门的「本次变更表」集合就会被拦（合了 dev_festival 的分支必中）。
绕过判据与 `--no-verify` 的使用条件见 [[workflow_x3_config_merge_truth]] 坑3。

**2026-09-22 已由上游修掉**：dev_festival 的 `2f31be7a4c1`「合并 dev 后重导表：补纪念卡92对话行 +
暂摘92配置以解锁导表」补上了这 12 行。留这条是为了记住**排查路径**——
「配置闸报 missing_value」先按上面三处（全仓历史 / 旧独立仓 / i18n 是否齐）定位，
i18n 齐而表行缺 ＝ 当时只填了引用 ID、表本体没建。

## 2026-09-22 通行证 BP「39 级 / 27165 / 0」= 奖励行 id 号段错（已改 tsv，**未提 MR**）
`BattlePassScoreReward` 组 9203 的 20 行克隆福箱组 165 后编成 9202 号段 920221-920240，
引擎按 `id%100` 反解等级 ⇒ 真实 19 级显示 39 级、分母查不到行显示 0。
已改为 920301-920320 并本地验通（ExportTable EXIT=0 / 产物里旧号段 0 命中、新号段 60 命中 /
4 份 ProtoGen 全喂 / 本地服 `ReloadAllLoadedCfgByFilenames: BattlePassScoreReward.bytes` + `1 tables reloaded`）。
✅ **已提 MR [!2645](https://git.tap4fun.com/x3/x3-project/-/merge_requests/2645)**（`fix/bp-rowid-9203-20260922` → `dev_festival`，commit `40a330e`，1 文件 20/20 行，can_be_merged / 无冲突；用 plumbing 直接在 `origin/dev_festival` 上造提交，没动主仓 HEAD/工作区那 34 个别人的脏文件）。
⚠️ 老测试号（stale finishSubItems 键）不会自愈，复验要换号或活动重开；用户 09-22 真机已确认修好。
通用规律与机检入口见 [[reference_x3_battlepass_type_migration]]（BP-01/BP-02）。

## ☠ 「本期大奖」纪念卡预览 HUD 入口：代码 prefab 早就进了，配置空着 = 真机永远看不到

2026-09-22 用户问「那个纪念卡预览的 HUD 放进去了吗」，查下来是**做完了但不可见**：

已在 dev_festival（`fe6cee6` 起）：
- `client/Assets/Scripts/UI/DigKeys/UIDigKeys.MemCardPreview.cs`（311 行）
- prefab 节点 `Root/HudRow/BtnMemCardPreview`（HudRow 下：RankHud / BtnPiggy /
  BtnPack / BtnMemCard / BtnMemCardPreview）
- `UIDigKeys.cs` 四处调用：Bind / Refresh / StopGuide / StopDynamic
- 点击走 `UIHelper.AddListener(EventTriggerType.Click, ...)`，且已补
  `EnsureButtonRaycastable`（P2 搬运节点没有可射线图形，不补就点不着）
- **`onGoGet` 已接线**（早期记的「入口侧未接线」已作废）：有成就礼包组时传回调，
  点「前往获取」打开 `UIMonopolyAchievementPkg`

**但入口显隐是配置驱动的三层链**，任一层断就 `SetActive(false)` 整个隐藏：

```
ActvOnline[108501].ContentID = 8501
  -> ActvVoyage[8501] 第18列（表头第3行标注 MemorialCard.ID）
  -> MemorialCardPreviewContent.TryResolve 解析卡面/动态资源
```

`ActvVoyage` 8501 的**第18列一直是空的**（其余航海之路 2802/2804/2805/2806/2807/
2808/2809 都配了 85~91），所以入口从来没出现过。2026-09-22 补 `92`（紫夜迷航，
＝成就礼包发的道具 180092 对应的 MemorialCard.ID）。

⇒ **教训**：客户端侧「做完了」只代表代码和 prefab 在，**显隐由配置决定的入口，必须
顺着显隐链把配置那一格也查到底**。这个功能的代码 09-21 就进了，白躺了一天多。
好在 `RefreshMemCardPreviewEntry` 里把三种隐藏原因分开打了日志
（没配预览卡＝正常运营选择不打日志；取不到 ActvVoyage 行、资源解析不出＝打 Error），
线上再出「入口没了」能直接从日志分辨，不用人肉翻三张表。

## 2026-09-22 两处投放侧改动（决策与口径，接手直接用）

### 1. 成就礼包里纪念卡排到第一位

**顺序由 `Reward` 表 `DisplayOrder`(col15) 升序决定**，不是 seq、不是行序。
判据是截图实证：界面显示铲/钻/VIP/纪念卡，配置恰好是 DO=1/2/3/4。
改法＝纪念卡改 1、其余顺延，**seq 一个都不能动**（seq 组内必须连续，动了导表报
「ID 不连续」）。涉及 4 组：`85324`(Pack 208514 $19.99) / `85325`(208515 $49.99) /
`85326`(208516 $99.99) / `85328`(208518 $99.99)。

### 2. 能量铲「获取途径」从一档补到五档锚点

☠ 现象是「弹窗只出一个礼包」，**根因不是漏引用，是另外四档从来没建过**。
`ItemObtain 100572`（铲子 8501001 的获取途径）参数列只填了单个 Pack `13701`。

同类锚点都是**五档一组**（4.99/9.99/19.99/49.99/99.99）：
扭蛋高级券 `13034~13038`、26周年寻宝券 `130079~130083`。挖孔只建了 `13701`。

补建 `13702~13705` + Reward `85307~85310`：

| Pack | 价格 | PackPrice | Reward | 铲/钻/VIP |
|---|---|---|---|---|
| 13702 | 9.99 | 107 | 85307 | 50 / 5000 / 50 |
| 13703 | 19.99 | 111 | 85308 | 100 / 10000 / 100 |
| 13704 | 49.99 | 116 | 85309 | 250 / 25000 / 250 |
| 13705 | 99.99 | 115 | 85310 | 600 / 50000 / 500 |

**数值口径（重要，别自己重新拍）**：锚点档＝**同价直售档的 1:1 复制**。
先验证 `13701`($4.99) 与直售 `208503`($4.99) 数值一字不差（铲30/钻2500/VIP25），
才敢把 9.99~99.99 四档直接对齐 `208504~208507`。
⇒ **不引入新单铲价，不动 @有效价口径**（见 [[reference_x3_roi_valuation]] §二十：
渠道被改会让 @有效价静默作废）。PackPrice 行号 105/107/111/116/115 在扭蛋锚点与
挖孔直售两侧交叉验证一致。`13701` 保留（它带限购 6001、走快捷购买入口，与 208503 分工不同）。

锚点包**不需要 i18n**（`13701` 本就没有 `TXT_Pack_Name_13701`，弹窗只显示道具+价格）。

⚠️ 补档让铲子多了 4 个购买入口**曝光**（渠道本身早就有），以后重算挖孔 ROI 时口径要带上。

### 落地

- MR !2646（礼包顺序 + 锚点档，已 merged）
- MR !2648（补配 `ActvVoyage[8501]` 第18列＝92，让 HUD 入口出现）
  —— ☠ 它没能跟着 !2646 进去，原因见 [[workflow_x3_protected_branch_mr]] 末节



## ☠☠ 挖孔有**两套互不相干的积分**，问「积分不对」先分清是哪一套（2026-09-22）

| | 通行证 BP（`102270` 海底探秘通行证） | **排行榜**（`108501` 的 `RankID=2085`）|
|---|---|---|
| 驱动 | **配置** `ActvScore__ActvScoreTask.tsv` | **代码** `ActivityMeta.DigKeys.Resolver.cs:422 GetDigKeysRankScore()` |
| 口径 | **每消耗 1 铲 = 15 分** | **主线通关到第几关**（返回 `levelId`）|
| 状态 | ✅ 09-18 `f6a944b0575` 已改（**纯配置、一行代码没动**）| ❌ 从来没接过铲子，停在 09-17 |

🔴 **超易误判**：用户说「我们已经改成消耗铲子了」指的是**通行证那套**；
排行榜界面（「排名奖励」弹窗）显示的分仍是关卡号。
实例：玩家通到第 3 关、背包 14 铲 ⇒ 榜上显示 **3**。
`GetDigKeysRankScore` 的注释还写着「对齐 `Fishing.cs:193`：上报**主线进度关**」——照钓鱼那套抄的。

### 要把排行榜改成「累计消耗铲子」：地基已经有了
- `ActivityMeta.DigKeys.cs:129` 已有 `digData.piggyBankCount += levelCfg.CostNum;`
  （09-17 `314f871aec5` 「存钱罐接上能量铲消耗」埋的）⇒ **不用新加字段**
- `UpdateActivityRankScore` 是**覆盖式**（SetTotalScore）⇒ 传累计值正好对路，不用改上报语义
- ☠ 两个待验点：① `piggyBankCount` 是存钱罐专用累加器，**要先确认结算后会不会清零**（清了就不能当榜分）；
  ② 现在上报挂在「通关后」，要精确到每铲得挪到扣费那一刻（`levelCfg.CostNum > 0` 分支），
  否则**挂机不通关就不计分**。
- 待拍口径：累计消耗 vs 只算主线关消耗；**免费铲（挂机产出/奖励关赠送）计不计**
  （计了榜就从「付费投入榜」变成「挂机时长榜」）。


### ✅ 更正（2026-09-22 当天晚些时候）：排行榜口径**已于 10:05 改完**，上面那张表的右列作废

`023e3472b07`（zhouyaoxu, 09-22 10:05）**X3NEW-挖孔: 跨服榜分值口径由关卡号改为累计道具消耗** 已合入 dev_festival。

```diff
- private static int  GetDigKeysRankScore(...)
-     if (levelType == REWARD) return pendingNextNormalLevelID;
-     return levelId > 0 && levelId <= MAIN_LEVEL_MAX ? levelId : 0;   // 关卡号
+ private static long GetDigKeysRankScore(ActivityDigKeysData digData)
+     return digData.totalCostNum;                                      // 累计消耗 CostItem 总量
```

实现要点（跟我原先设想的方案不同，以实际代码为准）：
- **新加字段 `digData.totalCostNum`**，两处累加点：**挖掘扣费 + 藏宝图扣费**。
  ☠ **没有复用 `piggyBankCount`** —— 那是存钱罐专用累加器，有清零风险，作者绕开了。
- 返回类型 `int` → `long`。
- **不再区分关型**：奖励关/循环关的消耗一样计入；顺带消除了旧口径
  「levelId 为负导致榜分被覆盖成负数」的风险。
- 换口径动机：旧的关卡号跟榜的**通用文案** `Text_Rank_Condition_Tip`「积分达到{0}可上榜」对不上
  （三个榜界面共用、**不可按榜定制**），而 `RankScoreIcon` 配的本来就是积分图标。
- 同批还改了 `ActivityMeta.DigKeys.Gm.cs`（+31 行，配套 GM）与 `client/Assets/TFWConfig/Protobuf/activity.proto`（+1 字段）。

📌 **要本地看到效果**：这笔同时动了**代码 + 配置 + proto**，所以热更不够，
必须走「本地导表→喂三处→重编 Hotfix→重启」全链（见 [[reference_x3_local_server_truth]]）。

🔴 **过程教训**：我在 09-22 晚些时候全量 fetch + 搜近 7 天全分支提交，得出「这个改动不存在」；
**不到半小时后它就被推上来了**。再一次印证
[[workflow_repo_dirty_triage]]「盘点结论有保质期」：
对多人并行的仓，**「搜了没有」只对搜的那一刻有效**；用户说「据说改了」时，
**先 `git fetch` 再下结论**，别直接拿上一轮的搜索结果回答。

🆕 **2026-09-22 图鉴里程碑「领不了」排查结论**（详见 [[reference_x3_subactivity_tier_claim]] 坑3）：
现象＝界面 7/40、门槛5 已亮但无红点且点击无反应。查实＝配置(`ActvTask` `ContentID=8501`/`TaskType=1430`/5档 `Count=5,15,25,35,40`)全对、
服务端内存也有(`!dump ContentIndexIds[8501]`)、触发点也在(`TriggerMeta.cs:1607`)。
真因两层：①**同 cfgId 108501 开了两个实例**——Center 下发的 Global(`7687519095058857984`) + 有人 GM 手开的单服(`7688238163568885760`)，进度各算各的（已用 `GMForceRemoveServerActivity` 清掉后者）；
②「点了没反应」的直接原因其实是**当时那个实例进度确实没到 5**，15:19:19 挖到第5个后它自己就 `finished:true` 了。
☠ 界面 `7/40` 是客户端自己数图鉴格子（玩家维度），能不能领看 `CheckSubActivityFinished`（**实例维度**）——两个数不同源，这就是「显示够了却领不了」的来源。
⏳ **待提给开发的设计隐患**：图鉴收集数(玩家维度) vs 里程碑进度(实例维度)不同源，活动重开/换实例时图鉴格子还亮着但里程碑清零，线上跨期重开会复现。

🆕 **2026-09-22 纪念卡预览改版搬 master**＝**MR `!2661`**（4 文件，`can_be_merged`）。
☠ 源 `!2607` 是混合 MR，**挖孔那 10 个文件不能进 master**（master 上整个挖孔功能不存在，`UIDigKeys.cs` 等标 MOD 但文件根本没有 ⇒ 搬过去编译不过）；
`Display_Memory`/`Path_Memory` 的改动全是卡92(Tiamat) 的 DK 也剔了。方法论见 [[workflow_x3_protected_branch_mr]]。
⏳ `Server.cs` 的 telnet accept 修复（master 也有该 bug）待单独提。


---

## 2026-09-22 实机一轮修复（接手先看这段，按"现象→根因→落点"排）

| # | 现象 | 根因 | 落点 |
|---|---|---|---|
| 1 | 挖孔从「海底探秘」入口里**整个消失**（只剩累充+通行证） | ServerActivity 实例建的时候**快照了当时的 ActvOnline.GroupId**（`ActivityMgr.cs:1206`），客户端 `RealGroupID` 实例值优先 ⇒ 151→167 改号后老实例还挂在 151（现在是"英雄觉醒"）。配置怎么查都是对的 | GM 下掉重开（`GMRemoveServerActivityByCfgId`→`GMAddServerActivityByCfgId 108501 20160`）。判据/通用规律见 [[reference_x3_activity_list_order]] |
| 2 | 工具栏铲子计数**慢一拍**（顶栏已变、工具栏没变） | 打捞铲 `Type=1` ⇒ `GetItemNum` 走 `ResMeta`，只发 `ResChanged`；UIDigKeys 只挂了背包的 `OnStorageChanged`/`OnEndowReward` | `UIDigKeys.cs` 补挂 `ResChanged`（commit `04ad4a37a7f`，已在 df）。规律进了 `KB\方法论\活动程序开发\X3客户端GUI知识.md` |
| 3 | 获取途径窗 5 张直售卡**标题栏全空白** | `TXT_Pack_Name_13701~13705` 这 5 个**自动 key 在 Text 表里不存在**；`Pack.Name` 单元格填了中文运行时也不读 | MR **!2650**（已合）：克隆 `TXT_Pack_Name_208507` 补 5 条 16 语 |
| 4 | 限购 | — | 同 !2650：`Pack 13705`（$99.99 顶档）`BuyCount 1→10` |
| 5 | 全活动文案还写「能量铲」（道具早叫打捞铲） | 换皮改了道具名、文案没跟着改；顺带发现 3 条句子行只有 cn/en/zh | MR **!2660**（已合）：18 条 i18n×16 语 + 补 13 语空缺 + 配置 CN 源同步 |
| 6 | 图鉴里程碑**达标了没红点** | prefab `UIDigKeysAtlas/BoxGroup/Item/Red` **只有 RectTransform，没有任何图形组件** ⇒ `SetActive(true)` 点亮空气 | 给该节点补 `CanvasRenderer`+`TFWImage`(`img_cm_hongdian` 40×40) |
| 7 | 世界排名第一个皮肤奖励要**突出特效框** | — | `UIDigKeys.HighlightTopRankReward()`：只在挖孔这层给第一格挂橙色光效，不动通用件 `ActvRank`/`ItemUnitView` 模板 |
| 8 | 图鉴**按钮外面**也要红点 | BtnAtlas 下没有红点节点 | 运行时克隆 `BtnIdle/Img_RedDot`，按"有达标未领里程碑"开关 |

☠ **6/7 两条的通用规律已进 GUI 知识库**（空壳节点判据 / 给通用 widget 叠专属表现的正确姿势）。
☠ **7 踩的坑**：`ItemUnitView.showQualityEffect` 对**奖励预览**道具无效 —— 预览 `EndowItemData.itemID` 不带品质位，
`GetItemQualityType` 恒返回 `White`，而品质光效表只配了 Green/Blue/Purple/Orange ⇒ 挂出个空 `EffectRoot`。改成直接指定 Orange。

**待办**：6/7/8 三条**还没提交**（改了 `UIDigKeysAtlas.prefab` + `UIDigKeys.cs`，Unity 编译 0 错，真机效果待验）；
配置侧 !2650/!2660 已合但**还没导表**（用户定"等内容合完一轮再导"）。

### 09-22 续：第 9 条 + 落点总表（MR 号以此为准）

| # | 内容 | dev_festival | dev |
|---|---|---|---|
| 2 | 铲子计数补挂 `ResChanged` | `04ad4a37a7f` | ✅ |
| 3+4 | 5 个礼包名 i18n + `13705` 限购 1→10 | MR !2650 | ✅ |
| 5 | 「能量铲」→「打捞铲」18条×16语 + 补13语空缺 | MR !2660 | ✅ |
| 6 | 图鉴里程碑红点(prefab空壳) + 图鉴按钮红点 + 榜首光效 | `17ea65bc44e` | ✅ |
| 7 | 里程碑 `PreTrace` 0→1 | MR !2669 | ✅ |
| 8 | 榜首光效落错格/复用残留修正 | `d31fa44c565` | **MR !2697** |
| **9** | 挂机弹窗标题→「等级越高，挂机收益越高」16语 | **MR !2698** | **MR !2699** |

**导表**：dev_festival 已跑过一次（jolt build #106 SUCCESS，bytes 已推 client 仓 `d31fa44c565..930d50a050a`）；
本机也走过完整本地链路（sparse worktree 导表 → `x3_protogen_feed_check.py --feed` 喂 26 个 → 服务端重启加载 → `!dump PreTrace`=1 → 重开实例复验 图鉴5/40 且仅5档亮红点）。
之后 09-22 晚用户说「导表排满了，先不用管」⇒ **!2697/!2698/!2699 合完还欠一次导表**。

**🔴 已定位未修（用户暂缓）**：挂机弹窗「您已离线 xx，可获得收益：」后面**道具 ICON 不显示** ——
`UIDigKeysIdle.RefreshRewardPreview` 里 `coinNum <= 0` 就把整行 `SetActive(false)`，
而挂机不足 1 分钟 `CalcHangUpMinutes` 返回 0 ⇒ 判空条件收窄到只看 `coinItemId <= 0` 即可。
（表里另有现成文案 `TXT_ActvDigKeys_IdleTipTooShort`「挂机不足 1 分钟，暂无可领取收益」没被用上，可一并拍板。）

**🔴 环境遗留**：本地服 3080 的 GM 控制台 26080 从 09-22 傍晚起不回包（端口通、服务端级 `!dump` 也不通），要发 GM 得先重启服务器。

**09-22 收工落点复核（按内容判，非 sha）**：8 项改动 × 两分支，`dev_festival` 全 ✅；
`dev` **只差「挂机弹窗标题」**（仍是「欢迎回来」）—— MR **!2699** 未合，且该 MR 详情页 GitLab 返 500。
其余 7 项（铲子计数 / 图鉴按钮红点 / 光效落错格 / prefab 红点补图形 / 打捞铲文案 / PreTrace=1 / 顶档限购10）两分支均已到位。
⇒ 接手第一件事：确认 !2699；打不开就**新分支重提**（内容只有 `TXT_ActvDigKeys_IdleTitle` 一行 16 语，重提零成本）。
**09-23 已处理**：!2699 的 500 根因=与 dev 真冲突（周边插行），关闭重开仍冲突 ⇒ 基于最新 dev 重提 **MR !2727**（`feature/digkeys-idletitle-dev-20260923`@7d8aef50c7f，can_be_merged）替代；!2699 已关闭(09-23 用户同意)。🔴 dev 侧合完仍欠一次导表。

### 09-23 盘点补的数值方法论入口（AIDocs，海底探秘换皮算数值前先读）
- `C:\x3-project\AIDocs\Abyss-Treasure\06-Numeric-Design.md` §4.4 / §5.4：**成本曲线要锚定收入曲线**、用「价值/血量」当平衡标尺。
- `AIDocs\dig-keys\06-Numeric-Mapping-P2-To-X3.md` §5.3：P2→X3 实配口径（对照本文 ☠有效单铲 $0.1257 那段，两边不一致以本文实测为准）。

### 09-23 标题一行自适应（已推 df 8015cc16）
- `UIDigKeys.prefab` Root/TopBar/Title/Txt_Title：BestFit 30~52 + VerticalOverflow=Truncate + 框高 80→60（德语原折两行，根因=BestFit 开着但竖向 Overflow 不缩字）。
- `UIDigKeysPack.prefab` Root/Title：框 368→420(x378→400) + BestFit 24~44 + Truncate + 框高 83→50（原溢出被 UITopResource 资源栏盖住）。
- 通用做法+坑已进 `KB\方法论\活动程序开发\X3客户端GUI知识.md`「标题一行+自适应」节；同类窄标题还有 `UIDigKeysRank` Title(224宽)，外语可能同病未处理。

## 🔎 首关引导「点了没反应」排查笔记（2026-09-23，dev 环境报，未结案）
- ☠**「我们分支没这问题」多半是假阴性**：首挖引导只弹一次，记在 PlayerPrefs `DigKeysFirstDigGuide_<activityId>`=1，开发机早就走完过 ⇒ 永远看不到引导。复现前先把它置 0，再 GM `GMDigKeysSetLevel 1`（本地 GM 的 @uid 用短号，如 30978，**不是** LoginAck 里的长连接号）+ `GMDigKeysAddCostItem`。
- 已排除（本地 Editor 真实点击实测）：引导遮罩挖洞 / 相机 / 手指和光圈抢射线 / 剧情黄条 IntroGuide 重弹 —— 点击都能到格子，服务端 `DoDigKeysDigReq(1,1)` → errCode 0。
- 已比对：dev 与 dev_festival 的挖孔客户端代码、prefab、服务端、ActvDigKeys* 配置**逐字节一致**。
- **09-23 下午新证据（QA 出包实机）**：引导一出全屏遮罩全点不动（点中间目标也不行）＋同包 **HUD 图全空**；Editor 正常 ⇒ 方向转向「出包与 Editor 差异」（资源/DK 没进包 → 引导异步加载失败卡在半初始化？），已派两路只读排查。**QA 包=`qa` 分支**（tip 1c1cd1d3）：挖孔客户端代码 qa≡df，但 **DK 注册差 ~700 行**（Display_MiscIcons/Item/Role/Flag/UI、Path_Effect/Flag/FurnitureSkin、tableResInfo.txt 39 行）⇒ HUD 空首嫌=qa 缺挖孔 HUD 的 DK；切 client 到 qa 复现已向用户摊清单（33 个非本人美术/特效改动需 stash），用户未拍板。
- 客户端「静默无反应」只剩两条路：①服务端没回 Ack（客户端在途锁 5s，每次重发都没回）②点击没进 OnCellClicked。服务端 OnDoDigKeysDigReq 用 Defer 保证必回包、客户端对错误码必弹 tip ⇒ 优先怀疑 **dev 服部署版本与客户端协议不一致**，要用 dev 服日志里有没有 `DoDigKeysDigReq` 来判断。
- **已推 df**：`8015cc16`（主界面/礼包标题）+ `0011051d`（关卡预览宝物名 BestFit18+Truncate & PvRowItem 让位改按实渲染高；纪念卡预览 TxtNodeState 116×64 两行 14~24，**该 prefab 是 Date 系统共用的**）。排行榜标题用户看过判正常，不修。
- **09-23 改判 `74eb5d18`**：用户要求宝物名/纪念卡角标**不折行只缩字**（词组断行别扭）⇒ 新增 `UIHelper.FitTextSingleLine`；宝物名框 330 宽单行 14~46（俄 17/德 26）；角标回原位 116×34 单行 10~30（俄 11，贴卡面不能加宽，用户已知情选定）。`0011051d` 的两行方案作废。

### 09-23 晚：QA 包引导卡死 = 服务端不回挖掘包（DebugUtils 真机实证）
- 手机 172.20.171.183:9999 feval 直连（`feval_runtime_debug.py run --cwd C:/x3-project/client --skip-lint`；probe.py 的 reporter-filter 返回 0 不可信，用 reporter-tail≤150 条本地筛）。
- 实证：IntroGuide 已关、停在第二段；手指点位 RaycastAll 顶层=`Cell_27`（遮罩挖洞正常，HybridCLR 射线过滤假设排除）；点击后 `ActivityMeta.mDigKeysDigSentTime`=20:53:26 非零且 40s 不清零、`LastDigKeysDigAck`=null ⇒ **请求发出、任何 Ack 都没回**。服务端 OnDoDigKeysDigReq 首行 Defer 必回包 ⇒ handler 没被执行。
- 320 服（beta-qa-003，玩家 15943，未跨服）：Play/Map 19:13 部署 tag=qa、Run；Mongo digKeysData 只有 `{levelId:1}`（无 boardMap/dugPoints，服务端从没处理过首挖；存盘可能有延迟）。**热更目录 /data/x3/reload/Resource 挂进容器，最后一次热更=08-25 dev_festival（workflow 1249）** ⇒ 疑似启动加载了陈旧热更 DLL/配置。本账号 JumpServer 无该主机权限，读不到服务端日志——需服务端同学查 320 GameServer 20:53:26 前后日志。
- 客户端缺陷（独立于服务端）：引导只在成功 Ack 收起，无超时/无跳过 ⇒ 服务端任何异常都锁死玩家，建议兜底。「GuideText 没进包」假设被用户实机否定（气泡有显示）。
- **✅ 根因坐实（logcli 查 beta 320 日志）**：20:53:26（与手机发请求同一秒）`OnEntityMessageNtf: unknown msgID, EntityID=15943, msgName=Unknown(76213487), drop`，20:55:49 再现；同窗另有 `KeyNotFoundException 'MechaDriverNtf'` ⇒ **320 服跑的协议表比 QA 客户端包旧**（19:13 部署的 qa 镜像疑似不是最新 qa 代码构建）。修法=服务端用最新 qa 重出镜像并重部 320（Play+Map+Center），重启无用。「08-25 陈旧热更」假设已排除：启动加载镜像内代码，reloadDir 只在触发热更时拷；日志里 5 分钟一次的 reloadTest 不拷文件。
- 客户端兜底（点格即收引导、成功 Ack 才记完成、会话标记防 RefreshBoard 重弹）已在 df 工作区改 `UIDigKeys.Guide.cs`/`UIDigKeys.Board.cs`（qa≡df 同 blob），待编译验证后做基于 origin/qa 的分支开 MR 到 qa。
- **客户端兜底已开 MR !2784 → qa**（分支 `fix/digkeys-guide-fallback-qa-20260923`@0149c9a5，仅 Guide.cs/Board.cs +28 行，can_be_merged）。df/dev 同文件与 qa 同 blob，本地 df 工作区仍留着同样改动（未提交），同步与否待用户定。

### 09-23 晚：QA 包 `bundleName is Null`（图白）——真机 GetBundleName 实测
- 判法：手机 feval `TFW.ResourceManagement.BundleManager.GetBundleName("<path>")` 返回 null = 该图没进任何 AB（报错源 `com.tfw.resources/Runtime/ResourceMgr.cs:563/584` LoadSprite）。
- 118 张挖孔 png 中 19 张 null：**A 类 5 张=代码硬编码路径 LoadSprite、无 prefab/DK 引用 ⇒ 收集器收不到**（`UIMonopolyAchievementPkg.cs:216` 横幅、`UIMonopolyPigBanck.cs:289-291` 存钱罐三张、`UIDigKeys.Terrain.cs:19` 特殊地形）；B 类 13 张零引用惰性图（无害）；**C 类 1 张 `ActivityImg_Download/img_Activity_digkey_hud_icon`**（DK+tableResInfo 都齐仍 null，DOWNLOAD 标记目录、09-18 新增，疑 qa keepLastBuild/DLC 未含新图；海妖白图疑同因）。
- 修法候选：A=AssetBundleCollect 加显式收集器（先例 `CollectQuarantineUnitImages`）或改走 DK(exportCode:1)；C=待查 keepLastBuild/DLC，可能是重出包/DLC 而非改代码。已派只读全仓扫描（产出 KB 方法论/tools/x3_uncollected_image_scan.py），结论未回。
- **A 类修复已开 MR !2786 → qa**（`fix/digkeys-path-images-qa-20260923`@0621d72d）：5 张裸路径图登记进 `Tools.cs` `PathLoadedAssetFiles`（TypeKey=DigKeysPathImage），Editor 调 `CollectPathLoadedAssets` 实测 5 张全收。项目通用机制：**按路径加载、无 DK/prefab 引用的资源一律登记进 Tools.cs `PathLoadedAssetFolders/Files`**。C 类（ActivityImg_Download 新增纯 DK 图）另查：真机上同目录 09-17 后新增的纯 DK 图全 null，老的/有 prefab 引用的正常；包=qa 09-23 17:24~18:47 构建（msgVer 2631），这批图 09-22 22:33 才随 dev→qa 合入。
- **09-23 22:00 liyinghe 合了 !2784（引导兜底）+ !2786（5 张 png）进 qa**；漏的 `bg_special.jpg` 另开 **!2789**。☠ 教训：MR 被合后再往同分支推的提交不会进目标分支、改已合 MR 描述会误导——推之前先查 MR state。
- C 类（海妖/HUD 入口图等 ActivityImg_Download 新图）结论（扫描 agent，机制已读码核实、版本号为推断）：图在包里，但 DOWNLOAD 源的 bundle 位置只认启动时从服务器拉的远端清单（Boot.Res.cs:317 PullManifest UpdateOnDemand），远端疑停在 master res_bundle #953=4507，包是 4510/4514 ⇒ 新图 null。修=跑 qa 同环境 x3_android_res_bundle 或把远端 ondemand 源版本指到 ≥4510（影响同 gold 环境所有客户端，需用户拍板）；真机确认法：看 BundleSourceMgr.Remote/Local 里 ondemand 源 version。其他功能 A 类还有 8 张（黑金/出征/套餐/提亚马特/纪念卡）未修。

## 2026-09-28 · 榜 2085 上榜门槛 7000 体检（第一轮 94 服一组，09-28 08:00~10-05）
- 积分 = 挖掉的铲子数（1:1，前 12 名积分 = 当日 8501001 消耗）⇒ 门槛 7000 分 = 7000 铲 ≈ **$880**（有效单铲 $0.1257）。
- 开放 11h：6,171 人有分，**0 人 ≥7000**；t1=1439 / t10=593 / t50=135 / t100=75。
- 对照同期同 94 服 7 天的福箱池2（`101032`，榜 2012，门槛 2500）：11h 时 t1=1420 / t10=343 / t100=29 → 结束 t1=16,715 / t10=5,147 / t50=709 / t100=482，**只有 24 人 ≥2500**（100 个名额只填了 24 个），≥7000 的 6 人。按福箱「结束 / 11h」倍数（12~17x）推算挖孔结束：t1≈17k、t10≈8.9k、t100≈1.2k ⇒ **≥7000 预计只有 10~15 人，11-100 名的奖励基本发不出去**。
- 结论（已报给用户）：门槛偏高，填满 100 名约需 1,000~1,200，填到约 50 名约需 2,000；改之前要先查代码里 RankCondition 是入榜时过滤还是结算时过滤。
- ✅**09-30 榜 2085 门槛 7000→4000：MR !2999 → master**（分支 `fix/digkeys-rank2085-cond-4000`@0cdad3aa）。此时第一轮开放 2 天、12,422 人参与，只有 1 人 ≥7000（2310 服 2105947，7,375 分），第 2 名 2,308。☠**RankCondition 只在排行榜初始化时读**（`ServerRank.InitRankDetail`→`RankDetail.mMinVal`，没有热更回调、也没有重载 GM）⇒ 热更对第一轮在跑的榜（iGame 15048，挂 Center）无效，要重新加载排行榜（重启 Center）；低于门槛的分数当时没存进榜，门槛改后玩家要再挖一次才进榜。第二轮 15068 新建榜会自动生效。

## 09-30 · 生产告警「GenerateDigKeysBoard treasure cannot be placed」
- 机制：宝物按配置顺序依次随机放，**放不下就跳过**，只打 Error；只有一件都没放下才会重试（先允许旋转、再忽略障碍格）。⇒ 这一关少一件宝物，其余挖完照样通关，**能正常玩**（用户 09-30 定：能正常玩就不管）。
- 例：第 22 关（850122）5×5、中间 3×3 障碍、L 形 850239 不可旋转 ⇒ 外圈只有 1 个位置放得下，先放的竖条 850211 有 2/8 概率压住 ⇒ 约 25% 少一件。
- 模拟全部普通关：master 有 44 关存在放不下的概率（第 66 关 85%、第 96 关 83%、第 59 关 69%…）；09-18 旧配置是 39 关、好几关 100%。⇒ **以前就有，只是服务端静默跳过、客户端看起来正常**，跑包时没人发现。修法（没做，只备着）：整盘重试 30 次 + 大件先放，模拟后只剩第 96 关 0.3%。
- 09-30 续：用户改定 **2000**，!2999 同分支追加 `8da74fcc`（4000→2000），标题/描述已改，can_be_merged。2000~7000 之间有 1 人（1950 服 1766059，2,308 分）要再挖一次才进榜。
- **不重启让在跑的跨服榜吃新门槛的办法（方案，未实施，等用户定）**：`CenterServer/Module/CrossRankModule.cs` 的 `OnReload` 对 RankCfg 只调 `RankType.HandleCfgRankType()`，不重建门槛；`ServerRank`/`RankDetail` 在不可热更的 CSShared/Common。⇒ 在可热更的 `CenterServer.Hotfix` 加一个模块（仿 GameServer.Hotfix `DebtRecycleMgr` 的 IReloadEvent）：RankCfg 热更时反射遍历 `CrossRankModule.mRanks`，对 RankCondition 变了的榜调私有 `ServerRank.InitRankDetail()`（按 Data.slots 重建）+ 兜底 GM `GMReinitCrossRank <rankType>`。顺序：先热更代码，再热更配置。
- ✅**09-30 跨服榜门槛热更生效：MR !3000 → master**（分支 `fix/cross-rank-condition-hot-reload`@c5f2f3bb，只新增 `server/CenterServer.Hotfix/Module/AnnouncementModule.CrossRankCondition.cs`）。IReloadEvent（先 `GetPersistentData(true)` 同步 slots 再反射调 `InitRankDetail`）+ GM `GMReinitCrossRankCondition <rankType>`（日志打每榜 minVal/cfg/slots）。本地 3080/Center65 全流程验证通过（7000→2000 重建、被拒分数再上报进榜、进榜后立即重建名次保留）。☠**调高门槛会把低于新门槛的人清出榜**。上线顺序：先热更 !3000 代码，再热更 !2999 配置。本机工作区里这个文件是未跟踪状态，本地 Center 在跑新 Hotfix（备份 `bin/.../Hotfix/Debug/*.bak_20260930_1246`）。
- 09-30 续：!3000 的 AI 审查（pf-robot）提出「rankType=0 全量同步重建会卡 Center 主线程」⇒ 实测全量扫描 874 个榜 `elapsedMs=0`，重建 2 榜时整次热更 403ms（不重建时 441ms）。已追加 `09392a99`：GM 必须 rankType>0（全量只在热更回调里跑）+ 日志带 elapsedMs；没做分批（分批会和积分上报交错）。已在 MR 下回复（note 848076）。
- 09-30 14:56 **!3000（代码）、!2999（门槛 2000）均已由 yaoyuanchao 合入 master 并部署**。代码不依赖先后顺序（回调每次热更全量比对）；只要 Center 热更或重启过就会生效，只热更 GameServer 不生效。⏳线上确认要请服务端查 Center 日志 `ReinitCrossRankCondition: rank rebuilt ... 2085 ... 7000 -> 2000`，或执行 GM `GMReinitCrossRankCondition 2085` 看 `minVal=2000`。
- 09-30 16:50 logcli 查 prod：**线上 Center（serverid=61, x3-prod-gs-005）16:37 重启**，启动时从 `/home/x3/Hotfix/Release/CenterServer.Hotfix.dll` 加载 Hotfix，16:37:41 两个 2085 榜 `InitFromData`（第一轮 `2085_7689010208918732800` 截止 10-05、第二轮 `2085_7689010071479779328` 截止 10-23）⇒ 门槛按启动时的配置直接生效，热更回调这次用不上（之后 Center 也没热更过，GameServer 16:49 在热更）。☠prod Center 不打 UpdateRankScoreNtf/GetSelfRankSlot 消息日志、启动日志里也没有配置版本号（`gitCommitID: unknown`）⇒ 日志证明不了配置就是 2000；确认办法 = 线上执行 GM `GMReinitCrossRankCondition 2085`（日志打 minVal），或者看客户端上榜条件显示。logcli prod 查询跨度上限约 25h。

- **10-08 线上首轮收入回归(挂周年W4)**：实开 7 天 09-28 08:00→10-05 08:00 北京(=周年 W4 全程；周年日报 END 原误写 10-02 已改 10-05)，96 服 $16.7k/832 人/付费率 38%/ARPPU $20；超R+大R 占 54%(超R主买成就礼包、中R主买BP+直售)，节后 3 天 $8.6k > 节内 4 天。明细+复跑脚本=`KB\产出-数据分析\X3_周年庆_挖孔分R_20261008\`。周年日报已加「挖孔寻宝」模块。
- **10-08 海妖皮肤 54001 触达**：唯一渠道=挖孔榜 Top20 ⇒ 仅 19 人(超R13/大R5/中R1，挖孔花费 $133-994 合计 $6.5k=挖孔 39%)；54002 7天体验本次按设计不投放；Item 描述「暂未开放获取途径」=BUG(用户10-08确认,待修)；海妖皮从W2弹珠改投挖孔榜=设计调整；纪念卡 180092 触达 7,776 人。细节同 KB 分R 目录 README。
- **10-08 挖孔榜付费占比**：数仓无榜表⇒用铲子 8501001 消耗量代理积分(前20与皮肤获得者吻合)；前20 占挖孔付费 39.5%、前100 占 64.3%；进前20门槛≈$126/2150铲；21-100 名花 $4.2k 只拿加速。🔴待确认：疑似内部号 2105947(服2310，用铲7375/挖孔订单$0/只活跃09-28~29/没拿皮肤)是否「超哥」号——已按排除口径算。✅10-20 用户确认 2105947=超哥号（2310 已于 10-19 合入 2370）。
- **10-08 关卡付费漏斗**：L11 33%→L16 9%→L21 4.2%→L50 0.4%；两道墙=L7-11 免费铲耗尽、L12-16 单格消耗 1→2；L50≈$100-135(与本服榜 $100 互证)。用户定体验版放中段奖励⇒我建议 **54002 放 L20**(现发紫夜迷航卡×2，同主题；预览只 1 展示位)。⏳待拍板。还原关卡法=唯一奖励签名，见 KB 分R 目录 README。

## 10-08 周年 W4 上线后回归（入口=`KB\产出-数据分析\X3_周年庆_挖孔分R_20261008\README.md`「挖孔细看」节 + `细看\挖孔通关曲线.html`）
- $16.7k/831 人，拉宽达到、拉深没有：首单 67% 是 $0.99 直售；通行证 32% / 成就 30% / 直售 28%；直售 $49.99/$99.99 两档 7 天共 7 单。
- 通关到达率 L7 76% → L11 33% → L16 9% → L21 4.2% → L50 0.4%；44% 停在 L7（免费铲人均 54 把用完）。
- ~~🔴成就礼包组 121 错位已带上线~~ **10-08 订正=有意设计**（纪念卡方案甲：208516 $99.99@1关带卡×15，包名「≥25关」是旧名没改）。原记录：（208516 $99.99 在通关 1 关解锁，卖了 13 单）；10-08 已报用户，待定性 BUG/有意。
- 本地服 3080 体验：GM 开 108501 主活动 + 102270 通行证（子活动累充 101040 / 每日任务 103906 未开）。
- 10-08 用户定：**只换付费衰减严重的节点**（非关键节点不动）⇒ L16/L36/L39 通关奖励 驯养经验/冒险阅历 → 深海自选箱×1（价值折算取整均为 1），MR !3078 → dev_festival（待合，本地导表绿）。全部 35 处都换的方案被否决。
- 10-08 纪念卡转化回归：满级仅 4 人；同价 $49.99 带卡包买包率约为不带卡的 2 倍，$99.99 分不出；发卡关不拉人过关。明细=挖孔分R README「纪念卡」节。
- 10-08 用户裁定：成就礼包**带卡档转化一致更好**（L20/L25/L35 带卡档均高于相邻不带卡档）且卡提供后续转化 ⇒ 后续挖孔成就礼包继续放卡；覆盖我之前「卡拉动弱」的判断。
- 10-08 挖孔汇报页 FINAL=`KB\产出-数据分析\X3_周年庆_挖孔分R_20261008\X3周年庆_挖孔回归与优化路径.html`（`细看\gen_report.py` 生成）；优化路径 ②③④ 待用户拍板。
- 10-08 用户拍板三条：①万能信物挪到涨价关 ⇒ 9 个涨价关（L16/26/36/46/56/66/81/86/91）与下一关互换 RewardID，MR !3089（待合）；MR !3078 已合。②本服榜加一档**无行军特效版**海妖皮（需美术出无特效版 + 新道具配置，未开工）。③**最重要=主界面把皮肤展示出来，可砍部分功能按钮**（待出界面方案）。

- 🔴 2026-10-08 用户定：万圣 **W2（10-23~29）挖孔再上一周，包装从海底探秘换成万圣**；新增「通关通行证」投放夜玫瑰私密皮肤；**挖孔排行榜（RankCfg 2085）这个版本不上**（界面榜入口要隐藏/无榜兜底）。执行入口＝万圣冲刺看板 T28（KB X3_8-10月节日需求/万圣封包冲刺看板.html）。
- 🔴 2026-10-10 用户：**万圣挖孔 + 通关通行证停做**（覆盖 10-08 「W2 挖孔再上一周」那条；夜玫瑰私密皮肤的通关 BP 投放一并取消）。

## 2026-10-16 摆放告警修复（treasure cannot be placed）
- 根因=PlaceDigKeysSpawnItems 逐份贪心不回溯+兜底只管 placed==0 ⇒ 缺件静默丢弃（报告 https://demo.tap4fun.com/DigKeysPlacementAlert_cdc8e52c/）。
- 修法=带前向检查的回溯（MRV：每层挑可放位置最少的份；任一份 0 位置即剪枝），预算 20000 判定×3 次重试，失败退回原贪心。☠纯「大件先放」回溯在 Lv95 最坏 1.5M 步，必须前向检查（最坏 1925）。
- ✅10-16 用户拍板「全摆」；已直推 dev_festival fff15c99461；用户10-16定只进节日分支、暂不上 dev：MR !3789 已关（分支 fix/digkeys-place-backtrack-dev-20261016 / cb8aa2a4092 保留，要上 dev 时重开即可）；master 未提。worktree C:/x3p-wt-digkeys 可清。
- 验证工具=`KB\方法论\tools\x3_digkeys_board_sim.py --dfs [--levels 96,95]`（Python 镜像）+ scratch C# harness 抽方法原文跑 104 关×3000 局 0 缺件。
- 格子占比（df 关卡表，1-100 普通关，全摆）：宝藏格/总格 40%、/可挖格 48%（现网贪心实得 46%，宝藏格少 3.4%）；后段障碍 7×7（Lv95-98）可挖格宝藏占比 70%+；缺得最狠 Lv66 17→9.4 格(-45%)。算法=对每关 R×C、BlockedCells 去重、TreasurePool×Num 的 shape 格数求和；现网均值用 x3_digkeys_board_sim.py 同口径贪心 1000 局。
- 10-19 复查：10-16~19 现网 x3-prod-error 每天仍 10~19 条（850122~850169 共约 8 关/天），与修前约 20 条/天同量级 ⇒ **不是修复改出的回归**，而是修复（fff15c99461 + 机器人同步 e2da49c8e65）只在 dev_festival 及其衍生分支，qa/dev/master 按祖先关系和代码内容核查都**没有**，现网仍跑旧贪心。☠用户曾以为「qa/dev 已合」——判据=`git show origin/qa:<DigKeys.cs> | grep -c 前向检查`。也不是配置太挤：穷举已证明所有普通关都能摆满。
- ✅10-19 用户定合 master 走热更：MR !3949（分支 fix/digkeys-place-backtrack-master-20261019 = cherry-pick -x fff15c99461 → c64728c1660，can_be_merged，未合）。能热更的依据：只改 GameServer.Hotfix 一个文件里的方法，没有新类型、对象池或静态状态（10-16 master 新加了 RA1017 静态检查，不许 Hotfix 类型进对象池，这次不涉及）。worktree C:/x3p-wt-digmaster 是稀疏检出 + MakeCopy（☠Git Bash 下 sparse-checkout 路径要加 MSYS_NO_PATHCONV=1，不然会被改写成 C:/Program Files/Git/...；编服务端还要补 client/Assets/TFWConfig/FrameworkProtos、TFWCore/Script/Common、Packages/com.tfw.protobuf@1.0.1，再跑 `python server/MakeCopy.py copy`），合完可清。

## X3NEW-3656 挂机上限/计时修复（2026-10-19，MR !4015→df）
- 挂机上限真源=`ActvDigKeys__ActvDigKeys.tsv` 8501 `HangUpMaxMinutes=360`(6h)；规则 `TXT_RuleTips_Content_40006` 第5条原写12h→改6h(16语)。**不改上限**：改720=单次领取翻倍(最高21600币)动补给站经济，要数值拍板。`Abyss__AbyssConst.HangupCap` 是深渊射击玩法的，别混。
- 计时停 00:00 根因：`hangUpTime` 只在 `OnDigKeysHangUpStartReq`(首开挂机弹窗)置；修=`ActivityDigKeysCondition.OnAddActivity` 置 `max(now, activityItem.startTime)`，只对新加入实例生效。
- 疑似同类：猜酒杯 `ActivityMeta.WineCup.cs:337-361` 也是请求时才起算，未验证。

## 线上客诉判据：「一次挖掘扣 2 把铲」（2026-11-27 AI-45665）
- 设计如此：扣铲量 = `ActvDigKeysLevel.CostNum`，按关卡逐级加价（主线 L2-15=1、L16-25=2……L91-100=12）。服务端 `ActivityMeta.DigKeys.cs` 每次请求只扣一次，已挖过的格子在扣费前就被拦掉。
- 数仓判据：`ods_user_asset` 里 Item_8501001、`reason_id='dig_keys'` 每次挖掘一条记录，change_count 等于该关 CostNum；通关看同一毫秒的 `dig_keys_reward`。全服分布正好落在 1~12 阶梯上。
- 诱因：RuleTips 40021 第 1 条的 ru/en/ua 等译文写成「一把/одну/a」，中文没写数量，建议改成「随关卡提升」。记录见 KB 产出-数据分析/玩家工单/AI-45665_深渊宝库铲子双扣_20261127.md
