# X3NEW-2890 x3-project 侧待实现：OAP 充值中心累充活动道具发放

> 本文档由 gate 仓库的接入工作产出，供 x3-project 会话直接执行。
>
> - Jira：X3NEW-2890「接入oap平台的新增累充功能」（子单 X3NEW-2891 测试、X3NEW-2892 配置/策划）
> - 平台文档：<https://wiki.tap4fun.com/pages/viewpage.action?pageId=114673372>（`POST /oap/topup/deliver` 章节）
> - 目标工程：`F:\tap4fun\x3\x3-project-2022\x3-project-2`，分支 `dev_X3NEW-2890_oap_TotalRecharge`
> - gate 侧改动：分支 `dev_X3NEW-2890_oap`，**已提交并推送**（commit `b893c5132`，详见第五节）
> - 本文档正本在 `F:\tap4fun\x3\gate\X3NEW-2890-x3project-handoff.md`（未入库）
> - 全文尽量按**符号名**引用而非行号（行号会漂，符号名不会）；残留的行号请用 `grep -n` 复核

---

## 一、WHAT — 平台协议

平台在玩家于充值中心累充达到某档位并点击领取时，POST 回调项目组，参数 8 个：

| 字段 | 示例 | 用途 |
|---|---|---|
| `game_id` | `x3` | 游戏归属，door 已校验 |
| `account_id` | `281474976717372` | 平台账号 id |
| `character_id` | `1211` | 角色 id |
| `server_id` | `1` | 区服 id |
| `topup_id` | `1` | 累充活动 id |
| `reward_code` | `oap_topup_1999` | **档位奖励编码** |
| `topup_stage_id` | `tsid:x3:1211:1:oap_topup_1999` | **幂等键**（平台保证唯一） |
| `deliver_date` | `2026-08-18T07:25:19Z` | 请求触发时间，RFC3339，仅供对账 |

响应必须是 `{"status":"OK"}`（全大写）。任何其他值平台都判定发放失败，提示玩家重试并**重推**。

平台原文注意事项：

> 由于平台无法保障请求的触发数量以及网络请求的时效与顺序, 项目组需要注意道具发放的幂等性, 保证同一个累充阶段奖励多次请求只发放一次道具(由平台确保累充阶段奖励id的唯一性)

---

## 二、门槛已在 door 侧挡住，游戏服不必重复做

door（`ctl_topup_deliver.go`）已完成：

1. `?version=v2` 签名协议版本校验
2. md5(body) + 支付公钥 RSA 验签（与 `/delivery`、`/oap/pass/deliver` 同款）
3. `game_id == "x3"` 归属校验（`NotifyTopupDeliverReq` 不带 gameId，游戏服无从比对）
4. 必填非空：`game_id` / `account_id` / `character_id` / `server_id` / `topup_id` / `reward_code`
5. `server_id` 必须是正整数的**规范十进制写法**——`-1` / `0` / `+1001` / `0001` 一并挡掉：它是以字符串拼进 etcd discovery 路径的，`Atoi` 能解析不代表拼进路径查得到
6. `topup_stage_id` / `deliver_date` 非空
7. 路由到目标服 `PlayService`；原服取不到实例时借道 running 中 ID 最小的服（`GetValidServerStr` 是 sort 后取首个，非随机分散）——此兜底有一个待联调确认的风险，见 4.4 ②
8. 游戏服回小写 `ok` 时收敛为全大写 `OK` 返回平台（`oapDeliverStatus` 纯函数，有单测覆盖）
9. 游戏服只设 `errCode` 未设 `msg` 时，door 把 errCode 写进日志并回 `errCode N`，不回空 status

**door 故意不做幂等** —— 平台在响应非 `OK` 时会重推，重复必须由游戏服的持久化水位吸收。

---

## 三、HOW — x3-project 侧要做的五件事

### 3.1 同步 proto（2 个文件）

**`client\Assets\TFWConfig\Protobuf\ark.proto`** — 在 `NotifyCardDeliverAck` 之后追加，须与 gate 的 `pb/cspb/ark.proto` 逐字一致：

```proto
// OAP 累充活动阶段奖励发放回调（平台 POST /oap/topup/deliver → door 验签 → GameServer，结构对齐 NotifyCardDeliverReq）
message NotifyTopupDeliverReq {
    string serverId     = 1; // 服务器编号
    string userId       = 2; // 玩家编号（角色id）
    string topupId      = 3; // 累充活动id
    string rewardCode   = 4; // 档位奖励编码（如 oap_topup_1999）
    string topupStageId = 5; // 累充阶段奖励id（形如 tsid:x3:1211:1:oap_topup_1999），游戏服判重的唯一依据，door 已校验非空
    string deliverDate  = 6; // 请求触发时间（RFC3339），每次重推都不同，只可用于对账，不可参与判重
    string body         = 7; // 回调完整 JSON，保留全量字段供对账与平台后续扩展
}

// OAP 累充活动阶段奖励发放响应
message NotifyTopupDeliverAck {
    string msg = 1; // 执行返回结果
}
```

> **与月卡的一处刻意差异**：`topupStageId` 与 `deliverDate` **显式单列**，不像月卡那样只塞在 `body` 里让游戏服自己解析。
> 原因：月卡侧 `OnNotifyCardDeliverReq` 里写的是 `deliverInfo?.PassPeriodId ?? ""` —— `body` 的 JSON 解析一旦失败就**静默降级成空串**，而那正是判重依据，空串会让幂等失效或整笔早返，且现场只看到一个空值查不出原因。
> door 这边本来就已经解析并校验过这两个字段非空（见第二节第 6 条），把校验过的值直接传下去，游戏服不必再解一遍、也少一个失败点。`body` 仍然全量透传，用于对账与平台后续加字段。

对应 msgid（BKDRHash，gate 侧 `pb/cspb/msgid.def` 已补并验证）：

```
3974143299 NotifyTopupDeliverAck
3974435304 NotifyTopupDeliverReq
```

**`client\Assets\TFWConfig\Protobuf\gift.proto`** — 新增投递给 PayMeta 的内部通知，镜像 `OapPassDeliverNtf`：

```proto
message OapTopupDeliverNtf {
  string topupId = 1;      // 累充活动id
  string rewardCode = 2;   // 档位奖励编码
  string topupStageId = 3; // 平台阶段奖励id，幂等键
  string deliverDate = 4;  // 平台请求触发时间，仅记日志用
}
```

> ⚠️ **本段已被 6.2 修订**：实际实现多一个字段 `int32 rewardGid = 5`（受理时的配置解析快照）。
> 上面这 4 字段版会导致离线玩家的消息在配置下架后漏发付费奖励，理由见 6.2。以 6.2 与代码为准。
> tag 6 曾短暂用作 `rewardName`，因 `OapTopUp` 表无 `Name` 列而移除，**勿复用该 tag**。
> 该消息是内部 Ntf，gate 侧不认识它，改它不影响已推送的 gate 契约。

> **注意**：`gift.proto` 里 `OapPassDeliverNtf.passPeriodId` 的注释至今仍写「仅记日志用」，但 C# 侧 `OnOapPassDeliverNtf` **早已用它做判重键**——是注释没跟上代码，别被误导。本次新增的 `topupStageId` 注释直接写明它是幂等键。

### 3.2 DeliveryModule 新增 MsgHandler

文件：`server\GameServer.Hotfix\Module\DeliveryModule.cs`，紧邻 `OnNotifyCardDeliverReq` 新增（`grep -n` 自己定位，行号会漂），结构对位：

```csharp
/// <summary>
/// OAP 累充活动阶段奖励发放回调（door 已完成 RSA 验签）：经可靠消息投递给 PayMeta 发奖。
/// 幂等由 PayMeta 按 topupStageId 判定——平台保证该 id 唯一，重推不会重复发奖。
/// </summary>
[MsgHandler]
private async Task OnNotifyTopupDeliverReq(AsyncResponse response, cspb.NotifyTopupDeliverReq req)
```

要点（逐条对位 `OnNotifyCardDeliverReq`）：

1. `long.TryParse(req.userId, out var playerId)` 失败即回错，不投递
2. **校验 `rewardCode` 在累充奖励配置里存在**（对位月卡的 `ProductType == GOLD_PRODUCT_TYPE_MONTH_CARD` 校验），不存在则 `ServerConst.DING_TALK_NOTIFY_FLAG` + Error 告警后回错 —— 平台推来一个游戏侧没配的档位，静默丢弃会变成查不到的漏发
3. **不需要** `JsonConvert.DeserializeObject(req.body)`：`topupStageId` / `deliverDate` 已由 door 单列在 req 上（见 3.1 的说明）。`req.body` 只在需要平台原始字段时才解析——注意 `account_id` **没有**单列，door 只做了非空校验：因为 C# 侧 `CardDeliverInfo` 至今没声明该字段、`DeliveryModule` 全文零使用，属 YAGNI。若累充的发奖或对账确实需要它，说一声，door 侧加一个 proto 字段即可（协议只增不改，不破坏兼容）
4. `int.TryParse(req.serverId, out var serverId)` **必须检查返回值**（月卡版 `OnNotifyCardDeliverReq` 里已检查，照抄即可）
5. `SendReliableMessageEssentialAsync(playerId, ntf, -1, serverId)`
6. 成功回 `msg = "ok"`（door 会收敛成大写），失败回具体 errorCode
7. 整个方法包 try/catch，异常回 `e.Message`

### 3.3 PayMeta 幂等发奖 —— 月卡已有现成正确实现，照抄即可

新建 `server\GameServer.Hotfix\PlayerMeta\PayMeta.OapTopupRed.cs`，**整体对位 `PayMeta.OapPassRed.cs` 的现状**（X3NEW-2504 的改动已落地，该文件现在是正确范例，不是反面教材）。

> 行号会漂，本节全部按符号名引用，用 `grep -n "符号名"` 自己定位。

现成可照抄的四件事：

| 月卡的符号 | 做法 | 累充照抄要点 |
|---|---|---|
| `PayData.oapPassDeliveredPeriods` | `Dictionary<string, long>`：`periodId` → 发放时间 | `oapTopupDeliveredStages`：`topupStageId` → 发放时间。**键用 stageId**（平台保证唯一），不是 `rewardCode`——同一活动多档、多期活动都要各自独立发放 |
| `OnOapPassDeliverNtf` 的判重 | `if (Data.oapPassDeliveredPeriods.ContainsKey(ntf.passPeriodId)) → Warn 后 return` | 同形，换成 `topupStageId` |
| `PruneOapPassDeliveredPeriods` | `Count <= KEEP_DAYS` 早返；否则删掉 `deliverTime < GameTime.Time - KEEP_DAYS * ONE_DAY` 的项 | 同形，但**保留窗口不是「天数」而是「活动周期」**——见下方待确认 |
| 「先落水位再发奖」的顺序与注释 | 先 `Data[key] = GameTime.Time` + `Prune()`，再 `EndowReward` | 顺序不要动 |

**为什么幂等键必须是 `topupStageId` 而不能是时间**（这条判断月卡已验证过，不要退回去）：`ReliableMessage.cs` 的 `Essential: true` **无条件先写 DB，不判断玩家是否在线**。离线玩家的消息躺在 `reliable_message` 集合里等下次登录才被消费，于是「服务器当前时间」记的是玩家上线消费消息的时刻，而平台推的是达成档位的批次，两者可以相差任意天数——按时间判重会把离线期间攒下的多档奖励在上线当天压成一次，静默漏发。月卡代码里那段注释写得很清楚，可直接搬过来。

另需：`topupStageId` 为空时 `ServerConst.DING_TALK_NOTIFY_FLAG` + Error 兜底早返（door 已校验，这里是纵深防御，月卡对 `passPeriodId` 也是这么做的）。

**待确认（阻塞 Prune 的保留窗口）**：月卡的窗口是「月卡最长周期 31 天 + 冗余」，语义清晰。累充的 `topupStageId` 是**每档一条、每期活动一批**，不随天数增长，所以不能直接照搬天数窗口。需要与策划确认「单期活动最多多少档 + 同时在线多少期 + 活动结束后多久不会再重推」，才能定出真正有界的保留策略。

> 本文档上一版曾推荐「`Dictionary<topupId, ...>`，理由是活动数有界」——那是未经确认的假设：`topupId` 随活动期数持续增长，长期运营下一样会撑大玩家 `Data`，正是 Checklist A3 要挡的。以月卡的时间窗裁剪为基底、按上面三个参数定窗口，才是有界的。

**并发前提（必须保持）**：平台文档明说「无法保障请求的数量以及网络请求的时效与顺序」，而 door 是**每请求一个 goroutine**，同一 `topupStageId` 的两次重推会并发投递两条可靠消息。判重必须在玩家 Entity 的单线程上下文内执行——`PayMeta` 挂在玩家实体上天然满足，但**不要把判重挪到 Module / Mgr 层**，那里没有这个保证。

### 3.4 GM 入口 —— 照抄 `GMOapPassDeliverSimulate`

月卡的 `GMOapPassDeliverSimulate(string productId, string periodId = "")` 已经是正确范例：`periodId` 是**可选参数**，省略时按 UTC 日期生成 `ppid:gm:{Master.ID}:{productId}:{yyyyMMdd}`，方法注释写明「省略则同日重复调用会被幂等挡下（验重复推送）；显式传不同值可验跨周期正常发放」。

累充照抄这个模式：`GMOapTopupDeliverSimulate(string rewardCode, string stageId = "")`，`stageId` 省略时按 `tsid:gm:{Master.ID}:{rewardCode}:{yyyyMMdd}` 生成。这样一条 GM 同时能验「同 stageId 被拒」和「不同 stageId 正常发」两种情形。

> 本文档上一版写「月卡版写死 `"gm"` 就是这个问题」——**该事实已不成立**，月卡早就改成可选参数了。方向（stageId 必须可变）是对的，但不要按「先去找一个坑」的思路走，直接照抄现成实现。

### 3.5 到账通知 / 红点 / 打点归因（上一版漏了这一节）

月卡在 `EndowReward` 成功之后还做了两件事，累充不能只发奖就收工：

```csharp
SendOapPassDeliverMail(goldCfg);      // 到账邮件
ScheduleRefreshOapPassRed();         // 刷新未领数量红点
```

**① 到账邮件（必做，且带一个新配置项）**

月卡走 `GetMeta<MailMeta>().SendMailToSelf(MailConst.MAIL_ID_GOLD_MONTH_CARD_DELIVER, SysOpReason.WEB_CHARGE, detail)`，`detail` 是 `MailExtraDetailInfo`，正文用商品名的 i18n key（服务端不提前本地化）。邮件 ID 是 `client\Assets\Scripts\CSShared\Common\Mail\MailConst.cs` 里的代码常量——月卡占了 `MAIL_ID_GOLD_MONTH_CARD_BUY = 3000017` 与 `..._DELIVER = 3000018`。

累充需要：新增一个 `MAIL_ID_*` 常量（代码）+ **策划侧配一套邮件模板与多语言文案**（配置）。注意 X3NEW-2892 的「配置」子单当前描述里只提了奖励配置，**这个邮件文案很可能没被算进去**，需要主动确认，否则代码写完了发不出邮件。

月卡还留了一个可照抄的细节：`goldCfg.Name` 为空（i18n 缺失）时用 `DING_TALK_NOTIFY_FLAG` + Warn 告警但**不阻断发奖**——奖励照发，文案缺失转人工。这个取舍是对的，别改成拦截。

**② 红点（大概率不做，但要确认）**

月卡有 `oapPassUnclaimedCount` 未领数量红点，驱动金砖商店入口。累充的领取入口在**充值中心（平台 H5）**，不在游戏内，所以大概率不需要游戏内红点。

若产品要求在金砖商店挂累充入口红点，则对位 `ScheduleRefreshOapPassRed` 实现，并注意它为什么是「延后」拉取——月卡那行注释写明了：*平台要等本发货回调返回成功才入库扣减，此刻立即回查必读到扣减前的旧值*。同样的时序对累充成立。

**③ 打点归因 `SysOpReason`（需与数据侧确认）**

月卡发奖用 `SysOpReason.WEB_CHARGE`（`SysOpReason.cs`，注释是「web 充金砖到账」）。累充若沿用同一个，**BI 侧就无法把累充活动的发放与普通 web 充值到账拆开**；要能拆，就得新增一个枚举值。

这不是代码问题而是数据口径问题：先问清「累充发放要不要单独出报表」，再决定复用还是新增。新增的话记得 `user_asset` 打点的 reason 枚举要同步给数据组。

### 4.1 `reward_code` → 奖励内容的映射（阻塞 3.2 与 3.3）— 归属 X3NEW-2892

游戏服当前**没有**任何 OAP 累充奖励配置。已在 `x3-project/server` 全量搜过 `Topup|TopUp|累充`：只有 `ActivityMeta.cs` 里游戏内活动的「累充解锁条件」，与充值中心 OAP 累充无关。

需要与策划（陈笑然，X3NEW-2892）对齐：

1. 配置表名与字段：`reward_code`（形如 `oap_topup_1999`）作为主键，还是 `topup_id` + 档位联合键？
2. 奖励内容的表达方式：复用现有礼包 / 奖励组 id，还是新表直接列道具？
3. 平台侧的 `reward_code` 由谁维护、与游戏侧配置如何保证一致（配错会导致 2.2 的「推来一个没配的档位」）
4. 是否需要按活动区间（`topup_id`）限定生效时间
5. **到账邮件的模板与多语言文案**（见 3.5 ①）—— 这项本子单描述里没提，但代码依赖它，不配就发不出邮件
6. **单期活动最多多少档 / 同时在线多少期 / 活动结束后多久不再重推**（见 3.3 待确认）—— 决定幂等水位的裁剪窗口
7. 累充发放要不要在 BI 单独出报表（见 3.5 ③）—— 决定 `SysOpReason` 复用还是新增，需带数据组一起确认

### 4.2 `game_id` 实际值（阻塞联调）

平台文档 `POST /oap/topup/deliver` 的示例是 `"game_id": "k1d23"`（d23 项目），月卡章节示例是 `"p2"`。door 侧沿用 `/oap/pass/deliver` 已验证的 `oapDeliverGameID = "x3"`（对齐 C# `CommonConst.GAME_ID`）。

**若平台给 x3 下发的不是 `x3`，door 会在 `gameId is invalid` 挡掉全部回调。** 联调第一笔就能发现，抓一次真实回调确认即可。

### 4.3 TGS 平台需要配置回调地址

`/oap/topup/deliver` 需要在 TGS 控制台登记为项目组回调地址（与 `/oap/pass/deliver` 同一 door 入口）。这一步不在代码里，别漏。

### 4.4 联调必须实测的三件事

**① `topup_stage_id` 同档位重推是否稳定**

本方案前提是「同一档位平台重推的 `topup_stage_id` 完全相同」。依据是文档明文「由平台确保累充阶段奖励id的唯一性」+ 格式定义（末段是档位奖励编码，不含时间）—— 比月卡的 `pass_period_id` 依据更硬（那条是推断）。但仍需抓两次同档位回调对比确认。

若实际每次推送生成新 id，用它判重等于不判重，会**重复发付费奖励**。

**② 借道兜底分支下游戏服的行为（决定一个潜在的不可恢复漏发）**

door 在 `GetRandomServiceId(serverId, "PlayService")` 失败时会借道 `GetValidServerStr()`（running 中 **ID 最小**的服），把消息投给它，由游戏服按 `req.ServerId` 跨服转发。这个兜底**无法区分两种失败**：

- (a) 服存在、PlayService 暂时不可达（重启/发布中）→ 借道合理，能自愈
- (b) `serverId` 不是本项目的服（平台配错、合服后原服注销）→ 消息投向一个不存在的服；**若游戏服此时仍回 `msg="ok"`，door 就会回平台 OK，平台不再重推，这笔付费奖励永久丢失**

兜底本意是「避免漏发」，(b) 情形下反而把「可重推的临时失败」变成「不可恢复的静默丢失」。

该模式完全继承自 `/delivery`（线上跑最久的付费发货接口）与月卡，所以本次**不改设计**。但需要联调时实测一次：停掉目标服的 PlayService 投递一笔，确认游戏服对未知 `req.ServerId` 返回什么、消息落在哪。**若确认会回 `ok`**，door 侧应加一道 `GetAllServersStr()` 白名单挡住未知服（Go 1.18 无 `slices.Contains`，手写循环），三个端点一起收。

**③ `status` 响应大小写**

接口文档明确要求全大写 `OK`，而签名验证 v2 通用文档写的是小写 `{"status": "ok"}`，两份文档不一致。door 侧已收敛为大写。若平台实际按小写判定，会让所有成功都被判失败并触发重推 —— 与 ① 同一轮验证。

---

## 五、gate 侧已完成的改动（背景参考，无需 x3-project 对应）

分支 `dev_X3NEW-2890_oap`，改动 7 个文件：

| 文件 | 改动 |
|---|---|
| `pb/cspb/ark.proto` | +`NotifyTopupDeliverReq/Ack` |
| `pb/cspb/ark.pb.go` | protoc 3.19.6 + protoc-gen-gofast 重新生成（**非手抄** —— 手抄会导致 fileDescriptor 索引撞号，door 在 `init()` 就 panic） |
| `pb/cspb/msgid.def` | +2 行，按 msgid 升序插入 |
| `pb/codec/msg.go` | +2 行 `Processor.Register` |
| `cmd/door/.../receiver/router.go` | +`POST /oap/topup/deliver` |
| `cmd/door/.../handler/ctl_topup_deliver.go` | 新增 handler |
| `cmd/door/.../handler/ctl_topup_deliver_test.go` | 新增 9 个单测 |
| `cmd/door/.../handler/oap_deliver.go` | 新增：两个 OAP 接口共用的协议常量（`oapDeliverGameID` / `oapDeliverOKStatus` / `oapDeliverSignVersion`）与 `oapDeliverStatus` 收敛函数。**不带 `ctl_` 前缀**是刻意的——包内 `ctl_*.go` 一律是端点 handler，本文件无 handler |
| `cmd/door/.../handler/oap_deliver_test.go` | 新增 3 个单测，覆盖 status 收敛（含形近文案不得误判成功） |
| `cmd/door/.../handler/ctl_card_deliver.go` | 月卡同源修复：常量改引用共用定义、`serverId` 规范化校验、空 msg 带 errCode、两处注释与实现对齐 |

经 code review 后一并处理的问题（月卡同源的都同步改了）：

1. `version` 校验的告警级别经两轮讨论后**保持 `Errorf`**：曾一度降为 `Warnf`（顾虑未验签请求刷钉钉），但 prod 6h 全量日志否证了该顾虑——Host 头 1000/1000 都是 `x3-internal-service.t4f.io:13579` 内网入口、零扫描探测流量。而命中该分支意味着回调 100% 失败（玩家付费收不到道具），`t4fenc.go` 只在 `Level >= Error` 时推钉钉，降级等于关掉这个 P0 的唯一主动告警
2. `serverId` 只校验 `Atoi` 不够：`+1001` 会被解析成 `1001` 通过校验，但拼进 etcd 路径查不到、直接落进借道兜底。已改为要求规范十进制写法，测试补了 `-1` / `0` / `+1001` / `0001`
3. `status` 收敛抽成纯函数 `oapDeliverStatus` 并补单测 —— 它是决定功能生死的开关（收敛错平台判全部失败并无限重推），原先内联在 handler 里被 MQ 依赖挡住无法测
4. 游戏服只设 `errCode` 未设 `msg` 时，door 原会回 `{"status":""}`，日志留不下任何线索；现在把 errCode 写进日志与响应

验证结果：

- `CGO_ENABLED=0 GOOS=linux go build -mod=vendor ./cmd/door/` 通过；`go vet ./cmd/door/internal/igame/... ./pb/codec/...` 无告警
- **22 个 handler 单测在 WSL(x3lab) 全部 PASS / 0 FAIL**（月卡既有 10 个无回归 + 累充 9 个 + status 收敛 3 个）。Windows 下 `tse/core` 用 `syscall.SIGUSR1` 编不过，须 `GOOS=linux go test -c` 后把测试二进制丢进 WSL 跑
- `codec.Init()` 实机执行通过：无 msgid 冲突、无 `RegisterType` panic；`msgid.def` 53 行全部与 `BKDRHash` 一致且严格升序（另经 `cmd/tool/genmsgid` 重算，产物逐字一致）
- `Processor.Marshal/Unmarshal` 往返验证：`topupStageId` / `deliverDate` 等新单列字段编解码后不丢

未覆盖（留给集成测试，需真机）：

- 游戏服回 `msg="ok"` 时 door 收敛成全大写 `OK`
- Ack 类型不符时不 panic（代码里已有 comma-ok 保护）

---

## 六、x3-project 侧执行进度（2026-08-18 会话追加，正本即本文件）

> 本节由 x3-project 会话写入，gate 仓库的 `X3NEW-2890-x3project-handoff.md` 不含本节。
> 断言均为本会话亲验；可复跑的值一律给命令不给快照。

### 6.1 已完成并落盘（分支 `dev_X3NEW-2890_oap_TotalRecharge`）

3.1 已完整闭环，另加两处与奖励配置无关的前置项：

| 文件 | 改动 | 性质 |
|---|---|---|
| `client/Assets/TFWConfig/Protobuf/ark.proto` | +`NotifyTopupDeliverReq/Ack`，与 gate `pb/cspb/ark.proto` 逐字一致 | 手写 |
| `client/Assets/TFWConfig/Protobuf/gift.proto` | +`OapTopupDeliverNtf` | 手写 |
| `client/Assets/TFWConfig/Protobuf/msgid.def` | +3 行 | **生成产物** |
| `client/Assets/Scripts/CSSharedHotfix/Common/Protos/ark.cs` | +288 行 | **生成产物** |
| `client/Assets/Scripts/CSSharedHotfix/Common/Protos/gift.cs` | +135 行 | **生成产物** |
| `client/Assets/Scripts/CSShared/Game/DataModel/PayData.cs` | +`oapTopupDeliveredStages`（`Dictionary<string, long>`，`[BsonSerializationTargets(SerializationTargets.DB)]` 纯服务端水位） | 手写 |
| `client/Assets/Scripts/CSShared/Common/Mail/MailConst.cs` | +`MAIL_ID_OAP_TOPUP_DELIVER = 3000019` | 手写 |
| `client/Assets/Scripts/CSShared/Common/SysOpReason.cs` | +`OAP_TOPUP_DELIVER = "oap_topup_deliver"` | 手写 |
| `server/GameServer.Hotfix/Module/DeliveryModule.cs` | +`OnNotifyTopupDeliverReq`（3.2 全部 7 要点） | 手写 |
| `server/GameServer.Hotfix/PlayerMeta/PayMeta.OapTopupDeliver.cs` | 新建：`OnOapTopupDeliverNtf` + `TryResolveOapTopupReward`（配置空位）+ `SendOapTopupDeliverMail` + `GMOapTopupDeliverSimulate` | 手写 |

> **文件名与 3.3 建议的 `PayMeta.OapTopupRed.cs` 不同**，改用 `PayMeta.OapTopupDeliver.cs`：月卡文件名里的 `Red` 指红点，而累充按 3.5② 不做游戏内红点，沿用会误导。

**⚠️ `msgid.def` / `ark.cs` / `gift.cs` 是生成产物，不要手工编辑。** 生成入口：Unity 菜单 `Framework/ProtoBuf/Generate ProtoBuf Script`（等价 `cd server && make g`；Editor 占着工程时 batchmode 起不来，用菜单或 UnityMCP `execute_menu_item`）。

⚠️ **本 worktree 与主工程的 Unity 实例同名 `client`**，走 UnityMCP 必须先 `set_active_instance` 指定 hash，否则会生成到另一个工程。复核当前实例：读资源 `mcpforunity://instances`，按 `path` 字段认工程。

msgid 已验证与 gate 一致（BKDRHash 独立复算，且用已在线上跑的 `NotifyCardDeliverReq=214953346` 反证算法实现正确）：

```
3974435304 NotifyTopupDeliverReq
3974143299 NotifyTopupDeliverAck
1683298137 OapTopupDeliverNtf      // 内部 Ntf，gate 侧无对应
```

复核撞号（三者均应 0 命中于新增前的版本，且现文件内无同 id 异名）：
`awk '{print $1}' client/Assets/TFWConfig/Protobuf/msgid.def | sort | uniq -d`
—— ⚠️ 该命令**当前会输出 4 组**（`UnionTrapStartBattleReq/Ack`、`ActivityUnionMergeData`、`UpdateCenterCmdInfosNtf`），是**既有同名重复行**而非哈希撞号，与本次改动无关。

验证结果：

- `dotnet build GameServer.Hotfix/GameServer.Hotfix.csproj -t:Compile` → **0 错误**（告警全为既有 `IDE0004`/`IDE0007`）
- Unity Console `error` 级 **0 条**（经 UnityMCP `read_console` 读本 worktree 实例）
- 服务端经 symlink `GameServer.Hotfix/CSSharedCommonHotfix`（→ `client/Assets/Scripts/CSSharedHotfix/Common`）可见新类型
- `client/Assets/Scripts/Protos/ark.cs`（→ `GameServer/cspb/Protos`）**不含**这批消息，与月卡现状一致，**不是漏生成** —— door 回调类消息只进 Hotfix 侧

生成时的副作用（**均无害，但 review 时会看到**）：

1. 约 205 个 `Protos/*.cs` 被写成 CRLF 行尾，`git status` 显示 modified 但 `git diff` **零 hunk**（`.gitattributes` 归一化）。复核真实内容改动：`git diff --numstat | awk '$1!=0 || $2!=0 {print}'`
2. `msgid.def` 里 `VisitRoseStateReq/Ack` 从文件末尾被挪回 `VisitRoseStateNtf` 之后的规范位置（id 与名字不变，净删除 0）。说明此前有人手工追加过这两行 —— 正是「产物不可手编辑」的实例

### 6.2 配置已接入，链路完整（原「留一个配置空位」已闭合）

策划于 gdconfig `dev_X3NEW-2890_oap_TotalRecharge` 分支提交 `2cca563a`（表 + 邮件 + i18n），导表产物由 x3-project `881f6f51afd` 入库。空位已填。

**实际配置形态：`Pack__OapTopUp`，只有三列** —— `Id`(string) / `Key`(string, 即平台 `reward_code`) / `Content`(int, Reward 组 id)。
既无 `Name`（档位名 i18n key），也无 `TopupId`。这否掉了 6.4 原先的两个假设，代码据实调整：

| 原假设（照抄月卡） | 实际 | 代码影响 |
|---|---|---|
| 有 `Name` 可作邮件正文参数 | **无 `Name` 列** | 去掉 `rewardName` 全链路（含 proto tag 6） |
| 用 `Key2Id` 索引直查 | 原表**无 `Key2Id`** | **已补 `oaptopup_def.py` 在导表期生成**，C# 侧维持 O(1) 直查 |
| 按 `TopupId` 区分活动期 | **无 `TopupId`** | `ntf.topupId` 只进日志，不参与查找 |

**⚠️ `Key2Id` 的由来**：它不是导表工具的通用能力，而是逐表手写的后处理脚本产出的 —— `ExportTable.py:138` 按 `def/{sheet_name.lower()}_def.py` 约定加载，`goldprice_def.py` / `webprice_def.py` 各建一份 `Key → Id` 字典塞进顶层。
`COapTopUp.Configs` 的键是 `Id`（"101"）而平台推的是 `Key`（"oap_topup_1"），**没有索引时 `COapTopUp.I(rewardCode)` 查不到东西**，且因 fail-closed 会表现成"配置明明配了却全被拒"。

**已补 `Tools/table_exporter/def/oaptopup_def.py`**（对位 `webprice_def.py` 的最小形态，只有 `@convertTable`）。两处收益：

1. C# 侧回到 O(1) 直查 `COapTopUp.Instance.Key2Id.TryGetValue(rewardCode, out var cfgId)`
2. **重复 `Key` 在导表期即中断出表** —— `reward_code` 是平台契约键，配重两行会让发奖落到不确定的那一档；该链路是付费发放、平台收到 ok 后不再重推，事后不可恢复。导表期拦截远强于运行时告警

> ⚠️ **重跑导表的安全路径**：`local_reload.bat` 的 `[0]` / `[0.5]` 两步会 `git pull` gdconfig **和主仓**（`pull_if_behind.py --path <client_path>`），主仓有未提交改动时会失败或产生冲突。
> 手动跑 `[1]`~`[2]` 即可：`cd gdconfig/Tools/table_exporter && python ExportTable.py && python GenCSharp.py`（`GenCSharp.py` 需要本机 `local.json`，内容 `{"client_path": "<本 worktree>/client"}`，该文件已 gitignore）。
> ⚠️ **`GenCSharp.py` 的 `copy_target_file` 会先删光目标目录所有文件**（仅保留 `.meta` 与 `AllTableDataMd5.txt`），再只拷回 `.proto`/`.bytes` —— 因此它**每次都会删掉 `client/Assets/Res/Config/Proto/custom_types.json`**（`.json` 不在回拷白名单内）。这是既有行为、非本次引入，跑完记得确认该文件是否被删并还原。

**⚠️ 配置只在"受理入口"解析一次，解析结果快照进 Ntf** —— `OapTopupDeliverNtf` 因此比 3.1 原稿多一个字段 `rewardGid = 5`（tag 6 曾是 `rewardName`，随本次调整移除，勿复用）。

原因（本会话实证，与月卡的一处**刻意分歧**）：`DeliveryModule` 回 `ok` 的瞬间平台就固定债务、永不重推；而可靠消息对离线玩家会攒库，消费可能在多日之后（`ReliableMessageSender.IsTimeout` 是 `TimeOut > 0 && TimeOut <= now`，我们传 `-1` 故永不过期），且 `MessageMeta.HandlePullMessageAsync` 里 `NotifyReliableMessageArrive` 之后**无条件** `AddOldMsgID` 并批量删除 —— **handler 提前 return 也照删，没有重投路径**。
若消费端二次解析配置，而累充配置已随活动期下架，就会拿不到值而漏发，且不可恢复。

> 月卡的 `OapPassDeliverNtf` 只带 `productId`、由 `PayMeta` 二次解析 `CGoldPrice` —— 那是**同类隐患，但风险低得多**：`GoldPrice` 是长期商品表，行基本不删；累充配置是按活动期的。本次不改月卡（超出范围），但若日后要收，思路同此。

由此消费端 `OnOapTopupDeliverNtf` **完全不依赖配置**：只做「stageId 非空 → `rewardGid > 0` 纵深防御 → 幂等判重 → 落水位 → 发奖」。校验集中在还能回错让平台重推的入口侧。

**⚠️ fail-closed 仍是安全前提。** 查不到（未配置 / `Content` 为 0 / 同 `Key` 配了多行）一律返回 `false` → `DeliveryModule` 回 `reward not configured` → door 转非 `OK` → 平台按协议重推。改好配置后这批回调自动补发。
**绝不能为了"先跑通"让它返回 `true` 或让调用方放行** —— 一旦回了 `ok`，平台即标记已发放且永不重推，这笔付费奖励不可恢复地丢失（与 4.4② 同一类陷阱，只是触发条件从借道兜底换成了半截链路）。

**到账邮件 3000019 不传参数** —— 正文 `TXT_MailTemplate_Content_3000019`（「您通过网站累充领取了额外奖励，感谢您的支持。」）是固定文案、**无 `{0}` 占位符**，故不构造 `MailExtraDetailInfo`。这与月卡 3000018（正文 `{0}` = 月卡名）不同，别照抄月卡的 `detail.contentArgs.Add(...)`。i18n 16 语齐全。

**仍未落地的一项**：

1. `SysOpReason.OAP_TOPUP_DELIVER` 已加为独立值（BI 可拆），但**待数据组确认**；若确认不单独出报表，改回 `WEB_CHARGE` 是 3 处替换

**不做灰度开关（2026-08-18 决定）** —— 本功能**不引入** `ConstConfig` 开关 key，代码对 `CConstCfg` 零引用。
> ⚠️ 由此产生的运维约束，接手的人要知道：**唯一的关停手段是配置侧** —— 清空 / 改错 `Pack__OapTopUp.Key`，或让平台侧停止回调。
> 代码里没有可热改的开关，出问题时不能靠改一个 ConstCfg 值止血。上线节奏因此更依赖 6.5 的「配置全部就位后再登记 TGS 回调地址」这一步。
> （月卡的 `CConstCfg.OapPayRedOpen` 是**月卡红点**开关，与累充无关，别误当作可复用的累充开关。）

> **`Prune` 已落地，采用双闸**（`PruneOapTopupDeliveredStages`）：**超条数【且】已过重推期才删**。
> - `OAP_TOPUP_STAGE_KEEP_COUNT = 200` 主上界（约 10KB）
> - `OAP_TOPUP_STAGE_KEEP_DAYS = 90` 安全下界，**保守占位值**，待 6.4 第 6 项据实收紧
> - `OAP_TOPUP_STAGE_ALERT_COUNT = 2000` 超限告警（双闸放行后仍超限时只告警不强删）
>
> **为何不能只看条数**：淘汰掉平台仍可能补推的 stageId → 判重失效 → 重复发付费奖励，不可恢复。
> **为何不能只看天数**：失去上界。仍在重推期内的宁可让字典临时超限——超限只占几十 KB，相对 16MB 有巨大余量；
> 强删则是拿判重正确性换存储，方向错了。超限持续存在时靠 `ALERT_COUNT` 变成可见信号，而非静默膨胀。
>
> ⚠️ `KEEP_DAYS * GameTime.ONE_DAY` 依赖 `ONE_DAY` 是 `const long`（90 天 = 7.78e9，**超 int 上限**）。
> 月卡的 `40 * ONE_DAY` 同样依赖这一点——若哪天 `ONE_DAY` 被改成 int，两处会静默算出负数并把水位全清，后果是重复发付费奖励。

### 6.3 本会话查实的四点修正 / 补充（文档原文未覆盖）

1. **【新增风险 · 影响 4.1 的选型】往 `GoldPrice` 加行会静默放宽支付链路判定。**
   `PayMeta.IsOapTokenPurchase` 与 `DeliveryModule` 的 `isTokenPay` 都以「productId 命中 `GoldPrice.Key`」作为「这是一笔代币购买」的判据。若累充档位以新 `ProductType` 塞进 `GoldPrice`，这两处的判定范围**不改一行代码就被放宽**，且 code review 看不到 diff。
   复核调用面：`grep -rn "CGoldPrice.Instance" --include=*.cs server/`（本会话实测 5 处，全部是 `Key2Id` 点查、无遍历，故**不会漏进商店列表**；风险只在上述存在性判定）

2. ~~**【3.5 遗漏 · 必补】累充也必须做离线补弹**~~ —— **已随 2026-08-19「改为邮件领取」的设计变更消解，不要再补**。
   邮件本身就是持久化的离线安全通道，玩家何时上线何时领；`EndowRewardNtf` 丢弃问题只存在于 `EndowReward` 直发路径。
   下面这段分析仍然正确，但**只对月卡（直发）成立**，累充已不走那条路：

   <details><summary>原分析（保留作月卡侧参考）</summary>
   `StorageMeta.Endow.cs` 的 `EndowReward` 内，`EndowRewardNtf` 的构造被 `if (needShowTip && Player.CanSendMsgToClient())` 守卫 —— 客户端不可达时该 Ntf **根本不构造**，这一层无排队无补发，「获得道具」弹窗永久丢失（奖励已入库，丢的是表现）。
   累充领取入口在平台 H5（见 3.5②），切回游戏同样触发断线重连，与月卡同源。月卡为此有 `StashOfflineOapPassEndow`，`GiftMeta` 有同款 `StashOfflineGiftEndow`（web 礼包购买）—— 这是 **web 领奖类流程的既定必备件**。
   **实现要点**：`PayMeta` 是 partial class，可直接调用现有 `StashOfflineOapPassEndow` 复用同一暂存列表 —— 其 flush 已挂在 `PayMeta.cs` 的 `OnReconnected` / `OnLogin`、cancel 已挂 `OnDestroy`，**零新增生命周期接线**。
   </details>

3. **【设计变更 · 2026-08-19】奖励改为邮件附件由玩家自领，不再直接发放。**

   | | 旧（直发） | 新（邮件领取） |
   |---|---|---|
   | 发放动作 | `StorageMeta.EndowReward(gid, ...)` | `MailExtraDetailInfo.rewardId = gid` 挂附件 |
   | 实际入包时刻 | 回调到达即入包 | **玩家在邮件里点领取**，由 `EndowHelper` 展开 |
   | 离线安全 | 需 `StashOfflineOapPassEndow` 补弹 | **邮件天然持久化，机制整块删除** |
   | 失败可检测性 | `EndowReward` 返回 `ErrorCode` 可判 | 邮件投递是 fire-and-forget，**不可同步检测** |
   | BI 归因 | 回调时刻打点、reason 为 `oap_topup_deliver` | 领取时刻打点、reason 为 **`oap_topup_deliver｜3000019`**（详见下方 ⚠️） |
   | 幂等语义 | 幂等「发奖」 | 幂等「**发邮件**」；不会出现两封同奖励邮件，但玩家领不领与幂等无关 |

   实证依据：`MailFactory.cs:419-421` 是 `if (rewardId == 0) rewardId = cfg.RewardID;` —— **运行时传入优先、模板 `RewardID` 仅作回落，二者覆盖而非叠加**，故无双发风险，策划也不必动 `Mail__MailTemplate` 的 `RewardID` 列（保持留空即可）。
   先例：`UnionIpoMgr.BatchTask.cs:124` / `AbTestService.cs:1047` 的 `detail.rewardId = auctionCfg.Goods; // 邮件领取时 EndowHelper 展开发放`。

   ⚠️ **代价要知道**：邮件发送经 `AsyncJobModule.RunJobAsync` fire-and-forget，**不会向上抛异常**，所以「水位已落但邮件没发出」这种情形代码侧检测不到。补发路径仍是 GM（见 6.5）。

   ⚠️ **BI reason 字符串格式变了，需告知数据组**：`MailFactory.cs:362` 对所有走邮件的奖励统一做
   `SysOpReason.GetNewReason(reason, mailTemplateNo)`，即拼成 `reason + "|" + 模板id`
   （分隔符 `SysOpReason.REASON_SUB_ID_SEPARATOR = "|"`）。这是**框架既有通用约定**、非本功能特例，框架也配了
   `CheckHasReasonSubId` / `SplitReason` 供消费端还原（`MailMeta.cs:339` 即在用）。
   但若 BI 按精确字符串聚合，**`oap_topup_deliver|3000019` 不会匹配 `oap_topup_deliver`** —— 与 6.4 第 7 项一并确认。
   beta 实测印证：直发版 `EndowRewardNtf` 外层 `reason="oap_topup_deliver"`；邮件版 `items[0].reason="oap_topup_deliver|3000019"`（外层为空）。

4. **【3.5① 补充】邮件模板 ID 取 3000019，不需要走占号登记。**
   `MailConst` 不在项目 `CLAUDE.md` 的五张编号登记表内（复核：`Get-ChildItem client/Assets/Scripts/CSShared -Recurse -Filter *.cs | Select-String -Pattern 'x3-docs/-/edit/master/通用/编号分配登记'`，命中数应等于该表行数，`MailConst.cs` 不在其中）。
   3000019 空闲的依据：`Mail__MailTemplate.tsv` 已占 3000014~3000018。⚠️ **代价**：不走登记簿意味着并行分支可能同时取 3000019 且干净合并，撞号只能靠人工。

4. **【3.3 待确认项的现状】`Prune` 窗口仍缺参数，本会话未擅自定值。**
   需要 4.1 第 6 项的三个参数（单期最多多少档 / 同时在线多少期 / 活动结束后多久不再重推）。月卡的对照实现是 `PruneOapPassDeliveredPeriods` + `OAP_PASS_PERIOD_KEEP_DAYS = 40`（依据「月卡最长周期 31 天 + 冗余」）。

### 6.4 给 X3NEW-2892 的需求清单（多数已随 `2cca563a` 关闭）

**已关闭**：① 配置形态（`Pack__OapTopUp` 独立表）· ② 奖励用 Reward 组 id（`Content`）· ④ 不按活动期限定（无 `TopupId` 列）· ⑤ 邮件 3000019 + 16 语已配 · ⑧ 无档位名 i18n key，且邮件正文无占位符故不需要。

**仍开放**：

3. 平台侧 `reward_code` 由谁维护、与游戏侧 `Pack__OapTopUp.Key` 如何保证一致 —— 配错会命中 fail-closed，平台无限重推 + 钉钉刷屏
6. 单期最多多少档 / 同时在线多少期 / 活动结束后多久不再重推 —— 用于把 `OAP_TOPUP_STAGE_KEEP_COUNT`（现为不依赖参数的保守值 200）收紧到实际量级
7. 累充发放要不要在 BI 单独出报表 —— 决定 `SysOpReason` 保留 `OAP_TOPUP_DELIVER` 还是改回 `WEB_CHARGE`（需带数据组）
9. `reward_code` 的命名与长度约定 —— 它会作为 `topupStageId` 的一段进 `PayData.oapTopupDeliveredStages` 的键并存盘（现有形态 `oap_topup_1` ~ `oap_topup_25`，够短，无问题）
10. ~~`ConstConfig` 加一个灰度开关 key~~ —— **已撤销，本功能不做灰度开关**（2026-08-18 决定），无需策划配任何 ConstConfig key
11. **【新增·数值待确认，疑似漏填而非占位】15 档 `Content` 全部填了 `8260001`，但 Reward 里备着三档递增奖励组**：

    | RewardID | 内容 | 被 OapTopUp 引用 |
    |---|---|---|
    | `8260001` | 道具 `11002`「5分钟通用加速」**×2** | **15 档全部指向它** |
    | `8260002` | 道具 `11004`「1小时通用加速」×1 | **0 处引用** |
    | `8260003` | 道具 `11004`「1小时通用加速」×2 + `1022`「高级用地契」×1 | **0 处引用** |

    而 `Pack__OapTopUp` 的 15 档正好是 **3 组 ×5 档**（Id `101-105` / `111-115` / `121-125`）——
    与三个递增奖励组数量吻合。**强烈怀疑是三档奖励只填了第一组**，请策划核对每组区间应指向哪个 RewardID。
    ⚠️ 数量是 **×2**（`MinNum=2`）；「5」是道具名「**5**分钟通用加速」的一部分，不是数量，别读错。
12. ~~建议补 `oaptopup_def.py`~~ —— **已完成**，见 6.2

### 6.5 剩余收尾

代码链路与配置均已就位，剩下的是验证与三项待确认：

1. **本地起服跑 GM 验四条**（配置已在，不必再传 `gid`）。⚠️ **奖励在邮件附件里，验证要看收件箱而不是背包**：
   ```
   !gm @<pid> GMOapTopupDeliverSimulate oap_topup_1        # 首次：收到 3000019 邮件，附件为 gid=8260001，背包此时应【无】变化
   !gm @<pid> GMOapTopupDeliverSimulate oap_topup_1        # 同日再来：应回「未发信(该阶段已发过邮件)」，且收件箱仍只有 1 封
   !gm @<pid> GMOapTopupDeliverSimulate oap_topup_1 0 tsid:x  # 换 stageId：应再发 1 封
   !gm @<pid> GMOapTopupDeliverSimulate oap_topup_1999     # 表里没有：应回「未命中 OapTopUp 配置的 Key」
   # 最后在游戏内点邮件领取 -> 此时道具才入包，且 user_asset 打点的 reason 应为 oap_topup_deliver
   ```
   `gid > 0` 的绕过仍保留（供配置异常时隔离验证消费端），**只在 GM 上**；受理路径 `DeliveryModule` 无任何绕过——那道 fail-closed 门是资损防线，不可开口。
2. 按 6.4 第 6 项的实际参数收紧 `OAP_TOPUP_STAGE_KEEP_DAYS`（现 90，保守占位）；`KEEP_COUNT` 200 一般不必动。
   **另需向平台方确认一件代码侧无法自证的事：平台是否会在活动结束后做对账补推** —— 这是 `KEEP_DAYS` 取值的唯一依据
3. 数据组确认 `SysOpReason` 后决定保留 `OAP_TOPUP_DELIVER` 还是改回 `WEB_CHARGE`
4. 6.4 第 11 项：确认 15 档是否真的发同一份奖励（现全为 `8260001`）
5. **确认以上就位后**再登记 4.3 的 TGS 回调地址 —— 无灰度开关，这一步是唯一的上线节奏控制点
6. 联调 4.4 的三件事 + 4.2 的 `game_id`

**已在真实导表产物上验过的部分**（Unity Editor `execute_code` 跑 `COapTopUp.Instance.Configs`，非静态推断）：
`CfgCount=15` · `resolve("oap_topup_1")=gid=8260001` · `resolve("oap_topup_1999")=MISS` · 重复 Key 数 0 · `Configs` 键确为 `Id`（`122 => oap_topup_22`）。
