# C040 圣诞 W3（12-28 ~ 01-03）周 DLC 盘点：线上老包 + 最新 DLC

> 岗位：dlcscan（第一岗，只读）· 2026-12-21 16:30 · 数据时点：origin/dev_festival `f4f9c4d11e5`（12-21 15:19），origin/master `d20fdcb503a`
> 附录：[提交台账](dlc_scan_附录_提交台账.md) · 原始数据：`per_actv.json`、`elig_5133_df.txt`、`elig_5133_5161.txt`、`jobs_out.txt`、`igame_beta.txt`、`igame_xmas.txt`（都在本目录）

## 一句话结论

本周查了 8 项（看板 6 个，加上追加的纪念册 S1 和鉴藏册）。
- **只发 DLC、而且最新 gold DLC 0.10.5161 已经带上的：5 项。** 限时抢购第 3 轮、跨年折扣、船长的酒窖（猜酒杯）、圣夜纪念册 S1、圣夜永冬鉴藏册。
- **只发 DLC 就够，但最新 DLC 还缺内容的：2 项。** 异族大富翁差 7 条提交，master 和 df 已经分叉；典藏返场转盘（即贬值转盘）差 12 条，其中 3 条是服务端修复。
- **要服务端整版部署再加 DLC 的：1 项。** 圣夜截击（打飞艇 NIKKE 版）：master 上代码和配置都没有，所以任何 DLC 都没带上。它的协议是 2704，master 是 2703；跨服实体在 CenterServer 的非热更程序集里。
- **本周活动都不用出整包。**
- **测试服的情况：** beta 330 上这批活动的 iGame 单全是 status=14（部署失败），beta 和正式服都还没开 W3 活动。
- **iOS 的最新 DLC 号查不到**：CI 上 master 没有 `publish_ios_dlc_m4`。

## 0. 版本身份（全部来自 GitLab CI 2859，不看 Jenkins）

| 项 | 值 | 证据 |
|---|---|---|
| 线上安卓母包（主力） | **0.10.5133**（gold AAB，提交 `6faded099a8`；12-18 20:05 在 `b873b73c760` 上重出过一次，新提交只改了 CI） | job 185990 / 186579 `release_android_aab`；Datain 12-20 12:00 后启动设备数：5133 约 1.2 万台，排第一 |
| 线上安卓母包（长尾） | 0.10.5051（VideoClip 已被裁掉的那批老包）、5127、5135；0.10.5152、5153 的设备也不少（5153 是 12-20 的 gold AAB，job 189885） | live.py 查询结果 |
| **最新 gold DLC（安卓）** | **0.10.5161**，master `00288f709e1`，`android/gold/all`，12-21 12:48 | job 191696 publish；191697 `check_android_dlc_cdn` 显示 **CDN verification: passed** |
| 上一个 gold DLC | 0.10.5158，master `fd27fb7e494`，12-21 10:16，CDN passed | job 190955 / 190956 |
| 最新 beta DLC（安卓） | 0.10.5163，master `fd2e8a6e849`，`android/beta/script`（只出脚本），12-21 13:11 | job 191766 |
| iOS DLC | **查不到**。CI 上 master 没有 `publish_ios_dlc_m4`（只有 12-17 / 12-19 两个分支测试 job） | jobs_out.txt |
| 协议版本 | 母包 5133 / 5161 / 5163 / master 头都是 **2703**（MD5 E2268BBE…），df 是 **2704**（283391DC…，圣夜截击加的） | VersionControl.cs |

**可发性脚本**（`x3_dlc_eligibility_check.py --base b873b73c`）
- 到 `origin/dev_festival`：共 2903 个文件。其中 ❌ 6 个、热更代码 167 个、资源 1049 个、配置 62 个、服务端 54 个。
- 到 5161：共 304 个文件，其中 ❌ 9 个。
- 两边的 ❌ **都是基础设施改动，不是活动改动**：`Plugins/Android/launcherTemplate.gradle`、`com.tfw.resources` 的 Streaming/Bundle（姚远超 12-20~21 的启动和预下载优化）、`GameBoot.Res.cs`（12-21 热更兼容修复）。老包没有这些改动也不影响活动，所以**不需要为活动出整包**。
- 要注意 `fd68161c056`（视频首帧超时保护、高通 AVC 等待真实输出窗口）只进 GP 整包，**老包没有**。下面视频项在老包上卡首帧、黑屏的概率比新包高。

## 1. 每活动一行总表

「最后一条客户端改动」取 df 上最近的客户端提交。「在 5161 里」先用 `merge-base --is-ancestor` 判；遇到 cherry-pick，再比对活动路径下的文件内容。

| # | 看板名 → 配置（以 df 为准） | ActvOnline / ActvType / ContentID | 客户端 / 服务端 | 近两周提交 c/s/cfg | 最后客户端改动 | 在 5161 里？ | 判定 |
|---|---|---|---|---|---|---|---|
| 1 | **异族大富翁**（本人点名第一优先）→ **圣夜猎雪** P4 + 圣夜通行证 / 猎雪排行 / 圣诞拼图 / 圣夜累充 / 圣夜集市 / 圣夜每日豪礼 | 10072421 / 510 / 51001（配套 10072422~427） | `UIActvMonsterMonopoly*`、`MonsterMonopolyVideoStage`、`MonsterMonopolyHunterPreview`、Res/Video/MonsterMonopoly；服务端 `ActivityMeta.MonsterMonopoly*` | 41 / 10 / 5 | `542852e441e` 12-17 20:02 | ❌ 7 条不是祖先，5 个文件内容不同 | **最新 DLC 还缺（master 和 df 已分叉）** |
| 2 | **打飞艇·NIKKE 版** → **圣夜截击** + 圣夜加冕 / 截击通行证 / 截击累充 / 每日充值 / 雪花商店 / 签到领炮弹 | 10072513 / 513 / 51301（**IsOn=0**）、10072514（IsOn=0）、108205、10072515~517、10072519 | `UI/Actv/XmasCannon/*`（18 个）、Res/Video/XmasCannon + VideoRes/XmasCannon、3 个 shader；服务端 `ActivityMeta.XmasCannon`、`CrossServerActivityXmasCannonMeta`、**CenterServer/Entity/…XmasCannonData（非热更）** | 97 / 19 / 57 | `8198cd96c05` 12-21 14:45（今天还在改） | ❌ master 完全没有（代码、配置 7 行、协议都没有） | **要服务端整版部署 + df 合进 master 再出 DLC** |
| 3 | **圣诞猜酒杯** → **船长的酒窖·圣诞版** + 酒窖通行证 / 补给站 | 109301 / 92 / 9201；109302、109303 | `UI/WineCup/UIWineCup*`、Res/Video/ActvWineCup | 24 / 3 / 16 | `3f74d7a9826` 12-16 | ✅ WineCup 路径内容和 5161 一致（两条不是祖先，都是钓鱼和红点提交，不影响酒窖） | 只发 DLC，已带上 |
| 4 | **贬值转盘** → **典藏返场转盘**（照 P2 贬值转盘做的） | 106903 / 69 / 6903 | `UI/CollectionPayGacha/UIPayGachaRerun`、`ActivityMeta.PayGachaTierSelect`、Fx_UI_PayGachaRerun_*；服务端 `ActivityMeta.PayGachaTier` | 29 / 5 / 8 | `8594614464b` 12-21 15:00（今天回退过去重） | ❌ 12 条不在（21 个文件内容不同；ActvOnline 106903 的 GroupId 和 Priority 也不同：master 不在圣诞狂欢组 10024） | **最新 DLC 还缺；还要服务端热更 3 条修复** |
| 5 | **限时抢购·第 3 轮**（12-31~01-01） | 10072161 / 84 / 8235（第 1、2 轮是 10072150 / 10072160） | `UIActvFlashSale`（近两周没改） | 0 / 0 / 0 | — | ✅ 配置行一致 | 只发 DLC 或同步配置，已带上 |
| 6 | **跨年折扣·折扣券第 2 轮**（12-31~01-02） | 103748 / 5 / 3748 | 通用累充界面，纯配置 | 只有配置 | — | ✅ 配置行一致 | 已带上；**正式服 iGame 单 15767 是 status=19（已撤回）**，要重新提交 |
| 7 | **圣夜纪念册 S1** + 圣夜纪念令 + 柳柳「极光灵鹿」皮肤礼 5826680（12-24~01-03） | 10072431 / 87；10072432 / 22 / 9230 | `UI/CollectCard/*`、Res/UI/CollectCard（OnDemand）、Res/Video/CollectCard | 38 / 5 / 13 | `a851b8f2004` 12-19（祖先在 5161 里） | ✅ 7 条 cherry-pick，内容一致（ASTC 那 70 张和 20 张、迁出 Resources 都已在 master） | 只发 DLC，已带上 |
| 8 | **圣夜永冬鉴藏册**（12-14~01-03，已上线） | 10072301 / 63 / 922 | `UI/CardBook`、`ShopCardGallery`（服务端 10 条） | 18 / 10 / 1 | `106c8b2159e` 12-18 | ✅ 内容一致 | 已在线；正式服单 15773 status=5 |

### 1.1 最新 DLC 缺什么

**异族大富翁（df 有、5161 没有的 7 条，内容不同的有 5 个文件）**
- `8e05dc9db27` 热更不再访问 VideoClip。master 走的是另一种修法（!7671 最小修复），`MonsterMonopolyVideoStage` 改读 `player.length`。**master 上没有 VideoClip 成员访问**，所以不算雷。
- `ccb9f74eed6` 大富翁和圣夜截击视频按段打包、支持跳过等待。`b2613d1eb7a`、`30064de1609`、`c55256065f4` 是 OnDemand 迁移系列，master 用的是自己的 `47b862f70b8`、`52023751857`、`4525ee3d879`。
- 内容不同的文件：`ActvMonsterMonopolyMonster.bytes`、`UIActvMonsterMonopoly.prefab`、`MonsterMonopolyHunterPreview.cs`、`MonsterMonopolyVideoStage.cs`、`UIActvMonsterMonopoly.V51.cs`。
- **反方向也有缺口**：master 今天有 `a01acc08a6a` / `bf86c96d077`「4053 清理异族大富翁旧棋盘三套首领模型及双端资源引用」（linkang），df 上没有。ActvMonsterMonopolyMonster 两边差 40 行。
- 圣夜累充 10072425 和圣夜每日豪礼 10072427 的 `RechargePointPackWhitelist` 两边不一样。
- ⇒ 真机上跑的是 **master 版**，不是 df 版。首领模型、视频播放、累充白名单都要照 master 版来验。

**典藏返场转盘（12 条）**
- 客户端：`8594614464b`、`c0017457862`（大奖去重，做了又回退）、`59d4e438267`（7 项优化）、`15d51f293b2`（验收自查 5 项）、`8b1073e9fde`、`9c74363023f`、`7501aa47252`、`e589901f53c`（大奖立绘和视频）、`803d3061e67`（获得窗等转完再弹、自选可拖）、`936b9d8f8df`（奖池扩品，含配置）、`af1c52f613c`（转动演出重做，24 个文件）、`d6775c8a43b`（归入圣诞狂欢组）。
- 服务端：`8e72a5cb049`、`59d4e438267`、`15d51f293b2`，都在 GameServer.Hotfix，热更就能生效。

**圣夜截击**
- df 上 97 条客户端提交都不在任何 DLC 里。
- 协议 2704 需要服务端整版发布。客户端 DLC 也必须出自 2704 的代码，否则新老协议对不上。

## 2. 老包兼容雷区（逐活动逐项）

| 活动 | VideoClip 被裁成员 | 视频没走 OnDemand / DownloadVideo | 协议新增字段 / 服务端整版 | 新 DisplayKey | 其他 |
|---|---|---|---|---|---|
| 异族大富翁 | **无**。master 版 `MonsterMonopolyVideoStage` 读的是 `player.length/frameCount/frameRate`（L331）；df 版改过注释（L320） | **有（轻）**：视频在 `Res/Video/MonsterMonopoly`，不在 DownloadVideo。BundleMarkConfig 第 124 行已标 DOWNLOAD；没登记 `SeparateOnDemandVideoFolders`，第一次播放要等整个目录的包 | 无新协议（猎手协议 2696/2697 已在 5133 母包里） | 无。DK 走 `Res/Config/DisplayKey/Path_*.asset`，随 AB 发 | master 清理了首领模型，df 没有；老包没有 `fd68161c056` 首帧超时保护 |
| 圣夜截击 | **无**（df `UIXmasCannon.cs` L1314 已改成不访问） | **有**：`Res/Video/XmasCannon`（32 个）和 `Res/Video/VideoRes/XmasCannon`（18 个）**BundleMarkConfig 里没有登记** ⇒ 会进必下 DLC，体积变大，和 x3-video-ondemand-standard 不符；prefab 没检出直接挂的 VideoClip | **有**：协议 2703→2704；`CenterServer/Entity/Activity/Model/CrossServerActivityXmasCannonData.cs` 是非热更程序集 ⇒ **服务端要整版部署** | 新 DK 进 Path_*.asset，随 DLC 发 | 3 个 shader（Muzzle / Occlusion / Ship）要在真机上看变体；主活动 10072513 和加冕 10072514 的 **IsOn=0**（默认关），上线前要有人改成开 |
| 船长的酒窖 | 无。`UIWineCup` 里的 `.clip.length` 都是 Animation，不是 VideoClip | 有（轻）：`Res/Video/ActvWineCup` 已在 BundleMarkConfig 登记（第 88 行），走 VideoRoot 播放 | 12-15 `0e3a4073227` 改过协议，但已在 2703 里，母包到 DLC 一致 | 无 | — |
| 典藏返场转盘 | 无 | 有（轻）：`Res/Video/ActvPayGacha` 在 df 上没登记；master 今天 `7a566838154` 改成了按需下载。大奖「只有视频的皮肤」播的是皮肤立绘视频，走 VideoRoot | 自选协议（`ActivityPayGachaData` 加字段 / `SelectActivityPayGachaTierReq`）已在 2703 和 5133 母包里；剩下 3 条服务端修复是热更 | 无 | — |
| 限时抢购 第 3 轮 | 无 | 无 | 无 | 无 | 纯配置 |
| 跨年折扣 | 无 | 无 | 无 | 无 | 纯配置；正式服单已撤回 |
| 圣夜纪念册 S1 | 无 | 已整改：`Res/UI/CollectCard` 标 OnDemand（第 128 行，markType 1），`Res/Video/CollectCard` 已标（第 125 行）。12-17 前老包加 DLC 全白框，因为资源放在 Resources/StreamingAssets，已经迁出并进了 master（`4786209a1d8` / `b5486a4fcc5`） | 购买链路在 2695 里，母包已有 | 无 | 纪念卡 ASTC（12-17）已在 master；要重点看老包上还有没有白框，以及按需下载第一次加载时的占位 |
| 圣夜永冬鉴藏册 | 无 | 无 | 无（`aaf13122cfe`「纯热更幂等自愈」） | 无 | 已在线 |

## 3. 测试服与开放情况

- **正式服 iGame（只读查询）**
  - 鉴藏册 15773 status=5（12-14~01-03）。
  - 跨年折扣 15767 status=19（已撤回）。
  - 圣夜截击、圣夜猎雪、酒窖圣诞版、典藏返场、限时抢购第 3 轮、纪念册 S1 **都还没有单**。
  - 限时抢购只有第 1 期 15763 和第 1 轮 15794，都是 status=19。
- **beta（igame-qa，只读查询）**
  - 330 服这批「回归测试」单全是 **status=14（部署失败）**：猎雪 10841、酒窖圣诞版 10842、典藏返场 10844、纪念册 S1 10840 / 10856 / 10857、圣诞折扣 10850。
  - 圣夜截击在 beta 上**从来没提交过**。
  - 所以 W3 活动在 beta 上**一台都没开**。
- **dev**：`igame_activity.py list --env dev` 认证失败（load_auth 报错），没查到。
- **哪台服接最新 DLC**
  - beta entrance 上 `0.10.5133` 映射到 beta DLC。样板 T0014 当时映射的是 5154。最新 beta DLC 是 5163（master，只出脚本）。实际映射到哪一版，以真机 logcat `Pull remote bundle manifest succeed, name = main, ver = …` 为准。
  - gold 走正式 CDN 5161。
- **beta 服的版本风险**：样板里 310 服是 df 12-15 部署的。如果 310、330 之后用 df 新代码整版部署过（协议 2704），而客户端 DLC 是 master 的 2703，登录会对不上协议。真机岗第一步就看登录。
- **X3Night 夜验**：运行说明写明 12-18~12-21 四个晚上 Agy 验包都是「未交付有效 JSON」，12-21 才修。**夜验目前没有能参考的 DF 真机结果。**

### 要本人或 QA 做的最小步骤（本岗不做）
1. **beta 330 重新开活动**
   - 先在 igame-qa 看 10840~10857 status=14 的失败原因，常见是服务端部署的分支不含这些配置。
   - 然后重新提交：10072421（猎雪，带上 10072422~427）、109301~109303、106903、10072431 / 10072432、10072161、103748。
   - 窗口覆盖到今天就行，**不改服务器时间**。
2. **圣夜截击要能在真机上测**，需要本人决定并安排：
   - ① df 合进 master，或者在 df 上出一个 beta DLC。
   - ② 用 df（协议 2704）整版部署一台 beta 服。
   - ③ 把 10072513 / 10072514 的 IsOn 改成开（或者确认 iGame 控时可以绕过 IsOn）。
   - ④ 在那台服提交 10072513~519 和 108205。
3. **大富翁和典藏返场要测 df 版**：先把缺的 7 条和 12 条合进 master，再出 DLC。如果按现在的 5161 测，测到的就是 master 版。
4. **iOS**：要有人提供 iOS 线上母包号和最新 iOS DLC 号（CI 查不到）。
5. **正式服**：跨年折扣 15767 已撤回，要重新提交。W3 其余活动的正式服单都还没提交。

## 4. 真机测试清单（交 dlcreal / Agy）

**通用环境**
- 设备：AWM 安卓真机。装**线上老包 0.10.5133** gold AAB。如果有 **0.10.5051** 的设备，再补跑一轮视频项（VideoClip 裁剪老包）。
- 不改远端 entrance。版本靠 logcat 核对：`minPatchVersion`、`Pull remote bundle manifest succeed, name = main/ondemand, ver = ` 要等于当前 beta DLC 号（预期 5163 或 5161），截下这两行。
- 服务器：beta **330 服**（QA-003 机器）。账号只用该服现存的测试账号，例如 14122，先用 mongo_query 或 GM 查一下确认还在。
- 付费只点到确认窗，不真付。多语言抽一种长文本语言（**德语**）。每项都截图或录屏。

| 活动 | 入口 | 核心操作 | 付费入口（只到确认窗） | 领奖 / 结算 | 视频 / 按需下载 | 多语言（德语） | 阻塞 |
|---|---|---|---|---|---|---|---|
| **① 异族大富翁 · 圣夜猎雪**（第一优先） | 活动中心 → 圣诞组 → 圣夜猎雪（10072421） | 选猎手（弗莱彻默认，霍普金斯 / 维奥莱特要解锁）→ 掷普通骰和雪晶骰（1283 / 1284）→ 走格、打首领（**核对首领模型显示正常**，master 已清理旧棋盘的三套模型）→ 击杀奖励；**每期换卡**：纪念卡预览、阶段奖卡包；**背景 DK** 是本期的；拼图 10072424 大图是本期英雄 | 特权 3 档、圣夜通行证 10072422 至尊（先解锁）、圣夜累充 10072425 档位礼包、圣夜集市 10072426 | 阶段奖 4 档（核对卡包 Reward）、通行证领一级、累充领一档、排行 10072423 页能打开、集市用雪花勋章 1285 兑换一件 | 猎手进场视频、战斗播片（**第一次播放要按需下载，看等待和占位，不能黑屏卡死**）；切后台再回来；老包首帧（没有 fd68161c056 保护） | 规则页、猎手特权文案、集市长名 | 330 服单 status=14，要先重开；按 5161 测的是 **master 版** |
| **② 圣夜纪念册 S1 + 极光灵鹿皮肤礼** | 活动中心 → 圣夜纪念册（10072431）；纪念令 10072432 | 卡册翻页（左右滑、跳页）、开盒、纪念卡卡图（**逐页看有没有白框和缺图**，12-17 全量 ASTC）、卡片详情、分享和未拥有预览页（轻点空白能回上一层） | 锚点货架、触发礼包、纪念令高级 / 至尊、**柳柳「极光灵鹿」皮肤礼 5826680（$99.99）确认窗**：内容是皮肤 + 至尊盒 ×7 + 柳柳耳语信物 1298 + 信物 51014 ×5 + 钻石 5 万 + VIP 500（以 CollectCardData.cs 为准） | 纪念令领一级、开盒结果页的返回键 | 互动视频（Res/Video/CollectCard，按需下载）：第一次播放、损坏重试；图片 OnDemand 异步加载时的占位 | 卡名、礼包说明 | 330 服单 status=14，要先重开 |
| **③ 圣夜永冬鉴藏册** | 活动中心 → 圣夜永冬鉴藏册（10072301） | 打开收藏册、翻页、缺卡详情的橙色加号（能许愿就进许愿确认，不能就隐藏）、解锁同步 | 页内礼包只到确认窗 | 集齐 / 阶段奖领取 | 无视频 | 册名、卡名 | 正式服已开；beta 330 没开，要开 |
| **④ 船长的酒窖（猜酒杯）** | 活动中心 → 船长的酒窖（109301） | 倒酒、猜杯、放大镜、排除标记；酒券和免费来源用完后出现断档补给车（每天一次、60 分钟、三档选一） | 补给站 109303 的每日朗姆酒券 8 档、特权窗、通行证 109302 | 通关奖励、通行证领一级、兑换商店的头像框「圣夜醇酿」 | 船长三段视频（ActvWineCup） | 规则 41101 / 41103 | 330 服单 status=14 |
| **⑤ 典藏返场转盘（贬值转盘）** | 活动中心 → 圣诞狂欢 → 星辉礼堡后面的页签（**master 版 GroupId 是空的，可能不在圣诞组，要记下实际位置**） | 自选 5 档 10 件 → 确认 → 抽（逐抽涨价 10~600）→ 大奖第 8~10 抽出现 → 开下一轮；跳过动画 | 买币礼包 2026501~2026505 只到确认窗 | 获得窗弹出时机、轮次结束、纪念币回收 | 大奖为「只有视频的皮肤」时播立绘视频（ActvPayGacha，没标按需） | 档位页签、概率公示 | 330 服单 status=14；df 上 12 条（演出重做、立绘等）不在 5161，**按 5161 测的是旧演出** |
| **⑥ 限时抢购 第 3 轮** | 活动中心 → 限时抢购（10072161，ContentID 8235） | 货架、倒计时、限购次数 | 各档只到确认窗 | 无 | 无 | 商品名 | beta 和正式服都没单 |
| **⑦ 跨年折扣（折扣券第 2 轮）** | 活动中心 → 跨年折扣（103748） | 累充进度、折扣券发放说明 | 不涉及 | 领一档（要充值的跳过） | 无 | 说明文本 | 正式服 15767 已撤回；beta 没单 |
| **⑧ 圣夜截击（打飞艇 NIKKE 版）** | 活动中心 → 圣夜截击（10072513） | 开炮、集火 / 自动、命中特效（四档子弹、2 档起冲击波）、击沉、幸运奖池、尾刀结算、双榜（圣夜加冕 10072514） | 炮手特权、截击通行证 108205、截击累充 10072515、每日充值 10072516 | 签到领炮弹 10072519、雪花商店 10072517 | 整屏视频（XmasCannon，**没走按需**，看必下体积和第一次进入的加载）、3 个 shader 变体 | 规则和 HUD | **全阻塞**：master 和 DLC 都没有，协议 2704 要整版部署，IsOn=0，beta 没开过 |
