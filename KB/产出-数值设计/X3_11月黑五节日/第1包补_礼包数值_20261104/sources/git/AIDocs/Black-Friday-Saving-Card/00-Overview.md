# 黑五省省卡 · 总览

> 实证基准日 **2026-11-03**。P2 侧断言来自本机 `D:\P2`（`gs/` 服务端 + `client/` 客户端）当日工作区；X3 侧断言来自本仓 `dev` 基线。
> X3 高频变动文件（`GiftMeta.cs`、`ActivityMeta.cs`、`TriggerMeta.cs`、`ActivityConst.cs`）只写**符号名**不写行号，用 grep 定位。

## 1. P2 原逻辑（搬运的需求基准）

### 1.1 玩法

规则文案原文（P2 `client/client/Assets/P2/Config/fo/i18n/cn.tsv` 的 `EVENT_blackfri_pkg_rule`）：活动期间可购买省省卡（$4.99）；买卡后活动内礼包「全部半价」；先买礼包再买卡不补偿；买礼包可领阶段奖励；活动结束未买的礼包不补偿。

### 1.2 P2 配置结构

| 项 | P2 配置 | 说明 |
|---|---|---|
| 活动 | `activity_config.tsv` ID `21127602`（常量 `EventBlackfriPkg`） | 组件 = 9 个 `package` + 3 个 `task` |
| 省省卡 | iap `2011500029`，$4.99，限购 1 | 购买发道具 `11119906`（效果 `iap_scene_discount`，只用于触发商城列表重推） |
| 4 个礼包 | 每个礼包拆成**两个 iap**：原价 / 折扣 | 团购 $49.99→$19.99、行军特效 $19.99→$9.99、行军表情 $4.99→$2.99、头像框 $4.99→$2.99（`iap_template.tsv` 2013510030~37） |
| 阶段奖励 | `activity_task.tsv` 211574238~40 | 买 8 个礼包模板（原价或折扣均算）中的 1 / 3 / 4 个分别领奖；**卡本身不计** |

复核：`grep -n "^21127602" D:/P2/client/client/Assets/P2/Config/fo/config/activity_config.tsv`；`awk -F'\t' '$1>=2011500029 && $1<=2011500037' D:/P2/client/client/Assets/P2/Config/fo/config/iap_config.tsv`

### 1.3 P2 实现方式

- **服务端零专属代码**：`gs/` 下 `EventBlackfriPkg` 只出现在常量定义、合服保留表 `MergeNotDelActvBaseID`、迁移表（`grep -rn "EventBlackfriPkg" D:/P2/gs --include=*.go`）。
- 原价/折扣二选一完全由**客户端**判断：`UIActivityBlackFiveSavingCardModule.cs` 按「卡是否已买（`CounterLeft`）」决定展示哪个 iap；按钮可点 = 折扣 iap 未买 **且** 原价 iap 未买；未买卡点购买先弹 `UIBlackFiveDiscountCardConfirm`。
- **P2 服务端未见「无卡不得买折扣 iap」的校验**：折扣 iap 的 `filters`/`triggers` 为空，`iap_status` 的 `iap`/`lc` 类型在 `gs/` 无解析（`grep -rn 'Typ == "iap"' D:/P2/gs/game --include=*.go` 仅命中无关的 `hunionmutant`）。**未实证**：P2 `gs/pay` 下单链路未逐行读完。

> 同名易混：P2 另有「黑五抽奖 / 折扣转盘」（`blackfridaydom`，组件 `black_discount`，按权重抽折扣档），与省省卡是两个活动，**不在本次搬运范围**。

## 2. X3 方案总览

### 2.1 核心等价：一张卡 = N 张折扣券

X3 现成机制：`Pack.Allowance` → `PackAllowance`（表头说明「礼包拥有该表配置的道具时，可以再此折扣」）。线上先例：超值月卡 `Pack 30001`（$9.99，`Allowance=100`）持有道具 `999998`「超值月卡半价券（7天）」时 $4.99 购买。

X3 的券是**每次折扣购买扣 1 张**（服务端 `GiftMeta.HandleGiftReward` 内 `ReduceItem(itemId, 1, ...)`），P2 的卡是**不消耗的资格**。用下面的配置让两者等价：

| 约束 | 配置 | 等价性 |
|---|---|---|
| 4 个礼包各 `BuyCount=1`，原价/折扣是**同一个 Pack** | `Pack.BuyCount=1` + `Allowance` 指向各自折扣档 | 每个礼包只能买一次，原价折扣天然互斥（P2 需拆两个 iap 再靠界面互斥） |
| 卡发 **4 张同一种券** | 卡 `Pack.Content` → Reward 含券 ×4 | 4 张券最多用于 4 次折扣购买，覆盖全部礼包 |
| 先买原价后买卡，余券不补偿 | `ActvOnline.ItemRecycle` 活动结束回收 | 与 P2 规则「先买礼包再买卡不提供补偿」一致 |

⚠️ 等价性依赖「礼包数 = 券数 且 每包限购 1」。以后任一礼包限购 > 1，券数必须同步重算。

### 2.2 组件结构

```
ActvOnline 新行（ActvType=5 任务模板，UIOverride=UIActvSavingCard，GroupId=黑五节）
├─ ActivityBoundPacks = 卡 + 4 礼包（PackType=1）  → 活动开启自动建 gift、结束回收、仅活动期间可买
├─ ContentID → ActvTask ×3（TaskType=904，Count=1/3/4） → 阶段奖励
├─ ItemRecycle = 券,补偿RewardID                       → 活动结束回收余券
└─ MailID = 101109                                    → 未领阶段奖励补发
4 × PackAllowance（券 → 各自折扣价档）
黑五累充 100652 的 RechargePointPackWhitelist 追加这 5 个 Pack → 计入节日累充（按实付档位计分）
```

选型依据（均为本会话亲核）：

- **`ActvType=5` + `UIOverride`**：先例 `ActvOnline 100660`（26 万圣节总累充，`UIOverride=UIActvCumRecharge`）、`106531`（`UIActvHeroTrial`）。`ActivityMeta.GetActivityUIType` 读 `UIOverride` 换主面板；任务、领奖、补发邮件沿用 `ActivityTaskCondition`。**不需要新 ActvType 编号**。
- **PackType=1 + `ActivityBoundPacks`**：服务端 `GiftMeta.CreateActivityBoundGift` 只给 `ConstCfg.ActivityBoundGiftPackTypes` 白名单内的 PackType 建 gift，当前值为 `1`；先例 `ActvOnline 106190`（海誓之约心意礼包，`130192~130194` 均 PackType=1、`HeadShowTime` 空、`PopUp` 空）。
  - `HeadShowTime` 为空时 `GiftMeta.GetGiftPreviewEndTime` 返回 -1 → 无主城左侧礼包入口；`PopUp` 为空 → 不拍脸。**未实证（运行时）**：未在游戏内确认这 5 个包不会出现在其他礼包列表里。
  - 不选 PackType=16：16 不在白名单，名单外 PackType「由各自模块创建」（`ConstCfg.ActivityBoundGiftPackTypes` 注释原文）；把 16 加进白名单会改变现有转盘券档 / 推币机档等绑定礼包的建包方式，回归面大。现有绑定礼包清单复核：`awk -F'\t' 'NR>6 && $52!="" {print $1, $2, $52}' gdconfig/tsv/ActvOnline__ActvOnline.tsv`

## 3. 与 P2 的差异（逐项）

| # | 项 | P2 | X3 本方案 | 影响 |
|---|---|---|---|---|
| 1 | 折扣资格 | 卡是永久资格，不消耗 | 卡发 4 张券，每次折扣购买扣 1 张 | 玩家视角一致（§2.1 等价约束成立时） |
| 2 | 防作弊 | 服务端未见校验（§1.3） | 服务端 `GiftMeta.CheckCanBuyGift` 校验券（`CheckCanUseDiscount`）与价格档（`GetExpectedPackPrice`），发货 `HandleGiftReward` 扣券 | X3 更严，伪造 `useDiscount` 会被拒 |
| 3 | 原价/折扣 | 两个 iap | 一个 Pack 两个价格 | 限购互斥由 `BuyCount` 保证，不依赖界面 |
| 4 | 余券 | 无此概念 | 活动结束回收（可选补偿，见 D3） | 背包里会短暂出现券道具 |
| 5 | 阶段奖励计数 | 购买 8 个模板 iap 中任意 | 购买本活动绑定且 `Allowance>0` 的礼包（新 TaskType 904） | 卡不计，与 P2 一致 |
| 6 | 折扣表现 | 文案写「半价」，实际 40%/50%/60% | `PackAllowance.Discount` 按实际比例配（400/500/600），按钮提示「可 X 折购买」 | 文案按真实折扣，不写「半价」（D5） |
| 7 | 计入节日累充 | iap_status `recharge_actv` 跳转气泡 | 进黑五累充 `RechargePointPackWhitelist`，按**实付**档位加 902 积分 | 折扣购买积分更少，与「按真实付费计分」一致 |

## 4. 决策点

> **2026-11-03 已定**：D1-A、D2-A、D5（按真实折扣写）按推荐落地；D3 因导表校验不允许补偿为 0，改为每张余券补 1 钻石（RewardID `2100`）；D4 礼包内容由开发出数值初稿、2026-11-03 用户确认按此版，档期仍由 iGame 部署决定。落表细节见 [03-Configs.md](03-Configs.md)。以下为当时的选项与取舍，保留作依据。

> 依据 `.agents/rules/shared/design-decisions.md`「多种合理路径必须列 tradeoff 供确认」。推荐项写在第一位。

### D1 阶段奖励怎么计数

| 选项 | 做法 | 代价 | 风险 |
|---|---|---|---|
| **A（推荐）** | 新增 TaskType `904`：购买「被本活动 `ActivityBoundPacks` 收录且 `Allowance>0`」的礼包时，按活动 ContentID 计 1 次 | 服务端 1 个方法 + TaskType 表 1 行 + 导表脚本 1 行特例 | 「`Allowance>0` = 计数对象」是隐式约定，需写进 TaskType 说明 |
| B | 同 A，但计数对象改为 ActvOnline 新增列（礼包白名单） | 配置表结构变更 + 导表脚本建反查索引 | 改 `ActvOnline` 结构，回归面大于 A |
| C | 复用 902（白名单礼包累充积分），阶段门槛改成积分 | 零代码 | 折扣购买积分少，「买 N 个」变成「买够 N 分」，**与 P2 语义不同** |

现有任务类型核对：`901` 计全部付费礼包（不限活动）、`902` 计积分、`903` 计单笔档位，都无法精确表达「本活动买了几个包」。复核：`grep -n "^90[0-9]" gdconfig/tsv/TaskType__TaskType.tsv`。

### D2 余券怎么失效

| 选项 | 做法 | 优点 | 缺点 |
|---|---|---|---|
| **A（推荐）** | `ActvOnline.ItemRecycle`：活动结束（`endTime`）时回收 | 时间跟随 iGame 部署，无需逐期改日期 | 活动结束瞬间仍在支付中的订单，到账时券已被回收 → 发货失败转人工（§01 风险 R1） |
| B | 道具 `ItemLife2` 绝对日期 = 活动结束 + 1 天 | 在途订单有缓冲 | 每期都要手改日期且与 iGame 时间对齐，改漏会提前失效或遗留到下一期 |

### D3 余券回收给不给补偿

P2 规则是不补偿。`RecycleActivityItem` 按「券,RewardID」成对读取，**未实证**：RewardID 留空/填 0 时导表与运行是否正常（现有 `ItemRecycle` 配置全部带真实 RewardID）。选项：不补偿（需先验证上面这点）/ 每张券补一点小额奖励。

### D4 挂哪一期、礼包内容

- X3 已有「26黑五节」活动组 `GroupId=168`（如 `ActvOnline 101357/100652/103015`）。按配置备注，`103015` 写的是 `P1(D0-D6=11-06~11-12)`；黑五当天为 2026-11-27。挂哪一期、开多少天由用户定。
- 4 个礼包的具体内容（P2 是团购 / 行军特效 / 行军表情 / 头像框）与卡的附赠内容由用户定；价格档 X3 `PackPrice` 已有：`103`=$2.99、`105`=$4.99、`107`=$9.99、`111`=$19.99、`116`=$49.99。

### D5 折扣文案

按钮自带提示 `Text_Pack_Allowance_UI_Tips`（「拥有{0}，可{1}折购买{2}」）显示真实折扣。规则说明里是否沿用 P2 的「全部半价」说法：推荐**不沿用**，按实际 4~6 折描述，避免文案与价格不符。

## 5. 开发量

| 端 | 改动 | 详见 |
|---|---|---|
| 服务端 | `TriggerMeta` 新增 904 计数（约 15 行）；可选 GM 一条 | [01](01-Implementation-Server.md) |
| 导表 | `tasktype_def.py` 的 `SPECIAL_PARAMS_COUNTS` 加 `904: 2` | [01](01-Implementation-Server.md) §2 |
| 客户端 | 新界面 `UIActvSavingCard`（prefab + 逻辑），原价购买确认，券变化刷新 | [02](02-Implementation-Client.md) |
| 配置 | ActvOnline / ActvTask / Pack / PackAllowance / Item / Reward / TaskType / Text / RuleTips 新增行，黑五累充白名单追加 | [03](03-Configs.md) |

不碰协议，不改配置表结构（选 D1-A 时），只出 DLC（热更 DLL + 资源 + 配置），不需要出母包。

## 6. 编号登记

- 不触及根 `CLAUDE.md` 列出的 5 张登记表：ActvType 复用 5；券道具 `Type=9` 普通道具、不填 SubType（同 `999998`）；不新增 ItemUseEffect / ErrCode。
- **TaskType `904`** 不在登记簿范围内，但同样是递增常量，多分支并行会静默撞号。本分支 `904` 空闲（复核：`awk -F'\t' '$1==904' gdconfig/tsv/TaskType__TaskType.tsv` 应 0 行）。开发前必须再核 `dev` 与 `dev_festival` 远端：`git fetch && git grep -nP "^904\t" origin/dev origin/dev_festival -- gdconfig/tsv/TaskType__TaskType.tsv`，应 0 命中。
