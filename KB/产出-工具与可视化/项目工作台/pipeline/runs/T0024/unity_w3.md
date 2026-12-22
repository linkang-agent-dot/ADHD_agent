# C042 圣诞 W3 活动 Unity 巡检（unityrun 第 2 轮 · 2026-12-21 18:00~19:05）

> 身份：主仓 `C:\x3-project` 分支 `local/df-20261221` @ **`c9c843af6e6`**（= origin/dev_festival tip，fetch 后核对；叠加增量 0 个文件）· 本地服 Game **3080** / Map 3081 / Center **65**（进程命令行为准）· 测试号 uid **34212**（本轮在 3080 新建，Lv21）· GameView 1080×1920（9:16）· 服务器时间未调（2026-12-21 真实时间），活动全部用 GM 现开 20160 分钟（到 2027-01-04）
> 环境只在 Editor + 本地服，**不是真机结论**；第二轮（线上老包 + DLC）见第 6 节。

## ⚠ 现场状态（按本人 12-21 要求，未还原）
- **主仓目前处于「升级后 df c9c843af6e6 + Play 中」状态**，Unity 停在 Play、活动中心「圣诞狂欢 → 圣夜纪念册」页签（第一个有问题的界面），本地服 3080/65 在跑，W3 活动实例全开着。
- 共享 Unity 租约已转给 **`本人查看-C042`**；本岗的 unity / main_repo 两把队列锁已释放。
- 主仓 git status 130 条，比登记基线 128 多 2 条：`NameplateAtlas_P2.spriteatlas`、`AtlasItmeIcons_P10.spriteatlas`，18:05 进 Play 时 Unity 自动改写（+24 行）。本岗没手动还原（本人要留现场）；归还租约时用了工具参数 `--baseline 130`。
- **E 盘只剩 1.2G（低于 1.5G 红线）**。本岗没往 E 写任何东西（录屏过程稿在 C 盘 `rec_raw\`，1.5G），近 90 分钟 E 盘写入来自 `CodexTemp` 1.9G、`D盘搬迁` 1.0G、`x3-lfs-store` 0.9G。规范要求这时停 Unity，但和本人「留 Unity」冲突，本岗按本人的要求没停，**请你尽快清 E 盘**。

## 一句话结论
6 组活动都从真实入口进去走了一遍，7 条录屏 + 70 张截图。**阻断 1 条**：圣夜纪念册整套界面卡面、卡盒、海报大面积白块。**明显问题 2 条**：圣夜猎雪德语下主界面大量中文没翻译；纪念册弹窗日期写死成「12月23日–12月31日」。圣夜截击主活动因配置 IsOn=0 没导出，本地开不了，主玩法未覆盖。Console 里 0 条 MissingReference / NullReference。

## 1. 每活动一行总表

| # | 活动 | 结论 | 覆盖到哪 | 主要问题 |
|---|---|---|---|---|
| 1 | 圣夜截击 10072513 / 加冕 10072514 | **未覆盖** | — | 两行 `IsOn=0`，导表不导出，GM 开报 `activity config not found`（errCode 1017001）。开炮、子弹、击沉、奖池、尾刀、双榜、视频都没验 |
| 1b | 截击通行证 108205 / 截击累充 10072515 / 每日充值 10072516 / 雪花商店 10072517 | 轻微 | 入口 → 三个页签首屏 + 德语 | 10072516 实例已开（GM 查到 id 7721699300289282050），**但组里没有这个页签**（I3）；截击累充档位顺序 500→50→150→500（I4） |
| 1c | 圣诞倒数日历 10072519 | 通过（只看首屏） | 首屏 | 任务单写的是「签到领炮弹」，配置名「圣诞倒数日历」，挂在**圣诞狂欢组 10024**，不在圣夜截击组；内容是冰晶炮弹 ×10/天、第 7 天 ×30（I6，请你定） |
| 2 | 异族大富翁·圣夜猎雪 10072421（10072422~427） | **轻微（德语严重）** | 入口 → 首屏 → 掷骰 6 次（含阶段奖励、单次打击奖励领取）→ 首领预览 → 猎手切换 → 特权礼包 → 成就礼包 → 拼图 / 累充 / 通行证 / 排行页签 + 德语 | 德语下主界面大量中文（I2）；首领血条阶段标「75% / 50% / 25%」从左到右排，读起来像反的（I5，请你定）；10072426 圣夜集市、10072427 每日豪礼页签在列表外没点到 |
| 3 | 船长的酒窖·圣诞版 109301~109303 | 通过 | 入口 → 倒酒猜杯 2 次（第 2 次过第 1 关领奖进第 2 关）→ 侍酒师特权 → 本期大奖 → 挂机奖励 → 补给站 → 通行证 + 德语 | 无。放大镜一步被领奖窗挡住，没点到 |
| 4 | 典藏返场转盘 106903 | 通过 | 入口（圣诞狂欢组）→ 自选 5 档 10 件 → 确认窗 → 转一整轮 → 第 8 抽出大奖 → 出现「开启第2轮」+ 德语 | 无。没看到大奖立绘 / 视频演出（这轮大奖是船皮「天马启航号」，不是只有视频的皮肤）；获得窗时机、跳过动画没单独验 |
| 5 | 限时抢购第 3 轮 10072161 | 通过（只看首屏） | 首屏 + 德语 | 货架 9 格、额外奖励 0/10、距结束 01:05:30 |
| 5b | 跨年折扣 103748 | 通过（只看首屏） | 主城入口 → 首屏 + 德语 | 无 |
| 6 | 圣夜纪念册 S1 10072431 / 纪念令 10072432 / 极光灵鹿 5826680 | **阻断** | 登录弹窗 → 前往 → 纪念册 → 卡片详情 → 开卡包（真实开 1 个）→ 纪念令 → 圣夜换装 → 特惠礼包 → 回收商店 + 德语 | 白块（I1）；日期文案写死（I7）；未拥有预览页用系统返回键关不掉，只能点页内返回（I8） |
| 6b | 圣夜永冬鉴藏册 10072301 | 通过（只看首屏） | 首屏 + 德语 | 无 |

**统计**：共 10 行，通过 5（其中 3 行只看了首屏）/ 轻微 2 / 阻断 1 / 未覆盖 1 / 请你定 1（1c）。按最差状态计。

**统一未覆盖**
- **20:9 长屏没跑**：只在 9:16 下看过。改 GameView 分辨率要反射改 Editor 视图，规范不让做，已放进第二轮。
- **付费都只看到礼包窗，没点购买键**：Editor 下购买走假实现，点了直接发 `BuyGiftReq` 成交，没有独立确认窗。所以没有付费到账日志。
- 跨日、结束结算、重复领取、重登后状态还在：本轮都没验。

## 2. 问题清单（按严重度）

| 编号 | 页面 | 现象 | 期望 | 证据 | 归属 |
|---|---|---|---|---|---|
| **I1 阻断** | 圣夜纪念册全部页签：主页卡面、超凡三卡、开卡包的卡盒、开盒结果、纪念令图标、换装「额外加赠」、特惠礼包、回收商店卡包图、登录弹窗海报 | 大面积纯白方块 | 显示卡图 / 卡盒图 | `shots\并排\P1_圣夜纪念册_白块.jpg`；`F_圣夜纪念册.mp4` 0~44s；`F2_圣夜纪念册_开卡包.mp4`；Console 原文见下 | dev / dk（待定位） |
| **I2 明显** | 圣夜猎雪主界面（德语） | 「窃礼雪怪 Lv.1」「反击:2回(-2)」「技能:2回(冰封)」「奖励预览」「切换角色」「排行榜」「成就礼包」「猎手特权礼包」「跳过动画」「掷骰出击」都是中文 | 显示德语 | `shots\并排\P2_圣夜猎雪_德语未翻译.jpg`。根因：代码 `Copy("TXT_MonsterMonopoly_Roll_510","掷骰出击")` 等，`TXT_MonsterMonopoly_*_510` 这批键在 `gdconfig/tsv/i18n/Text__Text.tsv` 里 **0 条**，回退成中文占位（`UIActvMonsterMonopoly.cs:47/782/803`、`.Dialogs.cs:205`、`.Pass6.cs:360`） | config（补文本键 + 翻译） |
| **I7 明显** | 纪念册登录弹窗、规则说明 | 写死「12月23日 – 12月31日 · 剩余 13 天 23 小时」，规则正文「限时9天」 | 和实际排期一致（盘点报告写 12-24 ~ 01-03） | `shots\F0_圣夜纪念册_登录弹窗.png`；文本键 `TXT_CollectCard_FestivalDates`、`TXT_CollectCard_Rules_Body`（Text__Text.tsv 第 65648、65701 行，10 种语言都是 23~31） | config（文案），排期以你为准 |
| I3 轻微 | 圣夜截击组 22514 | 组里只有「雪花商店 / 截击累充 / 截击通行证」三个页签。10072516「圣夜每日充值」实例已开，但不显示 | 出现「每日充值」页签，或确认本来就不该出现 | `shots\D1_圣夜截击组_首页.png`；GM 输出 `id:7721699300289282050 cfg:10072516 start 2026/12/21 10:16:58 end 2027/1/4` | dev / config（待定） |
| I4 轻微 | 截击累充 10072515 | 档位从上到下：购买 $4.99 → 积分 500 → 50 → 150 → 500 … | 积分门槛按升序排 | `shots\D3_截击累充.png`、`G6_德语_截击累充.png` | config |
| I8 轻微 | 纪念册「未拥有 · 点击预览」页 | 系统返回键（ui.py back）关不掉，要点页内 PageBack | 返回键回上一层（盘点报告真机清单也要求「轻点空白能回上一层」） | `rec_raw\F_圣夜纪念册_作废1.mp4` 6s 之后：点返回后页签全部点不到 | dev |
| I5 请你定 | 圣夜猎雪首领血条 | 血条上的阶段标从左到右是 75% / 50% / 25% | 看你和 demo 怎么定的 | `shots\A1_圣夜猎雪_首屏.png` | — |
| I6 请你定 | 圣诞倒数日历 10072519 | 「签到领炮弹」实际挂在圣诞狂欢组，不在圣夜截击组 | 你定挂哪组 | `shots\E3_圣诞倒数日历.png` | — |

**I1 的 Console 原文（本轮 Play 期间，节选）**
```
[ThreadID:1] [BuildConfigValidator] Exists("Assets/Res/UI/CollectCard/Cards/after_nightrose_top20.png") → false，该资源不在打包配置中，手机端无法加载。
[ThreadID:1] [BuildConfigValidator] Exists("Assets/Res/UI/CollectCard/Cards/p1_hani_common.png") → false，该资源不在打包配置中，手机端无法加载。
[ThreadID:1] [BuildConfigValidator] Exists("Assets/Res/UI/CollectCard/banner_snow_tavern.png") → false，该资源不在打包配置中，手机端无法加载。
[ThreadID:1] [BuildConfigValidator] Exists("Assets/Res/Shader/CollectCard/CollectCardDepth25D.shader") → false，该资源不在打包配置中，手机端无法加载。
```
- 游戏日志 `LocalLow\hyperion\TavernLegend\Logs\log-2026-12-21-18_06_41.txt` 里，这类告警命中 `UI/CollectCard/UI` 21 个、`UI/CollectCard/Cards` 18 个，另有 `special_hall_panel / scenic_bg_pure / pack_retail / pack_hobby` 等。
- 矛盾点：`Res/UI/CollectCard` 目录的 GUID `e06e9b9cbfd93d742b3a052b1dbe0c74` **在 df 和 master 的 `BundleMarkConfig.asset` 里都有**（df 第 128 / 330 行）。所以不能确定是「真的没进打包配置」，还是「校验器 / Editor 下按需资源的加载路径不认这种目录标记」。
- 主仓在途改动里有 5 个 CollectCard 的 `.meta` 被改过（不是本岗改的），可能也有关系。
- **请 dev 定位**：这条只在 Editor 出现，还是真机也会白？真机第二轮（C040）一定要看纪念册。

**Console 汇总**：游戏日志里 MissingReferenceException 0 条、NullReferenceException 0 条、KeyNotFound 0 条、IndexOutOfRange 0 条。剩下的异常都和产品无关：
- Kinesis TLS 上报失败 5 条（环境网络）。
- 断线时的 SocketException 2 条。
- 本岗连续 Hide 窗口引起的 `UITopResourcePanel hide canceled` 若干条。

## 3. 录屏（按玩家路径排；右栏只写步骤和现象，不写结论）
都放在 `shots\`。规格都是 H.264 / yuv420p / 30fps / 2000×1740，ffmpeg 解码 0 报错；源录制实际约 28fps。

| 编号 · 分类 | 文件 | 验了什么 | 关键时间点 |
|---|---|---|---|
| R1 · 圣夜猎雪 | `A_圣夜猎雪.mp4`（108s） | ① 主城入口进组 ② 首屏 ③ 第 1 次掷骰：走 5 步，首领 45→33，弹「阶段奖励」 ④ 拼图 / 累充 / 通行证 / 排行四个页签 | 0s 主城；5s 点入口；16s 掷骰；82~100s 四个页签。**注意**：27~75s 这几步（第 2、3 次掷骰、雪晶骰、预览、切换角色、特权、成就）被页内「阶段奖励」遮罩挡住，**没有生效**；这几页另外补了截图（A2b / A_RewardPreview / A_HeroSwitch / A_PrivilegePackEntry / A_Achievement / A_Rank） |
| R2 · 船长的酒窖 | `B_船长的酒窖.mp4`（82s） | 倒酒 3 杯后自动提交猜测，猜中过第 1 关领奖，进第 2 关；特权、大奖、挂机、补给站、通行证 | 13~20s 倒酒；22s 起领奖窗；38s 特权；68s 补给站；75s 通行证。放大镜（28s）被领奖窗挡住，没生效 |
| R3 · 典藏返场 自选 | `C_典藏返场.mp4`（34s） | 5 个档位页签自选 10 件，点确认后出「确认奖励」弹窗 | 17 次点击全部生效 |
| R4 · 典藏返场 一轮 | `C2_典藏返场_转动一轮.mp4`（115s） | 第 1~8 抽，逐抽扣币，第 8 抽出终极大奖，本轮结束出现「开启第2轮」 | 2/14/25/36/47/58/70/81s 各一抽；第 9、10 抽的点击没生效（本轮已经结束） |
| R5 · 圣夜纪念册 | `F_圣夜纪念册.mp4`（44s） | 点卡片看详情 → PageBack → 开卡包页；白块全程可见 | 0s 点卡片；6s PageBack；9s 开卡包。15s 之后的 dock 点击没生效（路径随页面变化），这些页另外补了截图 F4~F7 |
| R6 · 纪念册 开卡包 | `F2_圣夜纪念册_开卡包.mp4`（20s） | 用真实「开启 1 个」按钮开补给卡包，看演出、结果页、返回 | 1s 开启；9s 结果页（白块）；12s 返回 |
| R7 · 其余页签巡视 | `E_圣诞狂欢其余页签.mp4`（46s） | 鉴藏册首屏、跨年折扣入口、圣夜截击组入口 | 0s 鉴藏册；26s 跨年折扣；38s 截击组。限时抢购、倒数日历两步点击没生效，另外补了截图 E2 / E3 |

- 作废录制：`rec_raw\F_圣夜纪念册_作废1.mp4`（系统返回键关不掉预览页，见 I8），保留没删。
- 录屏原片和帧序列在 `rec_raw\`（C 盘，1.5G）。规范要求放 E 盘，但 E 盘只剩 1.2G，所以先放 C 盘。

## 4. 服务端对账（同一次操作，日志：`server\GameServer\bin\Debug\net8.0\logs\game-3080.20261221.log`）
- **酒窖**：`WineCupPourReq` ×3 → `WineCupGuessReq {"guessColors":[4,3,7]}` → `WineCupGuessAck errCode 0 correctCount 0`（第 1 次猜）。第 2 次猜中过关。
- **典藏返场**：
  - 自选：`SelectActivityPayGachaTierReq` → `Ack errCode 0 tierRound 1`。
  - 转动：8 次 `DoActivityPayGachaReq drawTimes 1` → `Ack errCode 0`。第 8 次 rewardCfgID **69030019**，就是终极档选的「天马启航号（永久）」。
  - 扣费：纪念币 30003 从 1900 降到 960，扣 940 = 10+10+80+100+120+180+200+240，和配置 `CostNums` 前 8 档之和一致。
  - 配置 `TierStartDraws` 终极档 8、`GrandGrantRest=1`，和画面上「大奖第8~10抽必出」、出大奖后本轮结束对得上。
- **圣夜猎雪**：没抓到单独的 Req 行。看界面数值：骰子 30→26（掷了 4 次有效）、首领 HP 45→24、累计伤害 0→21。
- **付费**：没有。所有礼包都只看到礼包窗。

## 5. 关键数字表（跨页对账用）
| 项 | 值 | 出处 |
|---|---|---|
| 猎手特权礼包 | $9.99 / $19.99 / $49.99，一键全购 $59.99（划线 $79.97） | A_PrivilegePackEntry |
| 侍酒师特权 | $4.99 / $19.99 / $49.99，一键全购 $49.99（划线 $74.97，-33%） | B5 |
| 极光灵鹿皮肤礼 | $99.99 | F5 |
| 雪夜特惠礼包 | 典藏 $1.99 / 珍藏 $4.99 / 至尊 $9.99（每日限购 0/5），至尊 ×2 0/1 | F6 |
| 典藏返场逐抽费用 | 10/10/80/100/120/180/200/240/260/600，共 4 轮 | C4 + 配置 6903 |
| 圣夜猎雪骰子道具 | 普通 9820075 / 雪晶 9820076 | 配置 51001（**盘点报告写的 1283/1284/1285 不对**：1285 本地报 not existed） |

**专有名词**
- 纪念册内部系列名叫「雪夜童话 · S1」（页头、特惠礼包「雪夜特惠礼包」、「雪夜童话·回收商店」），入口叫「圣夜纪念册」。两套叫法并存，请你看是不是有意这样。

## 6. 留给第二轮（真机：线上老包 + 新 DLC）
- **纪念册白块（I1）**：一定要在真机上看。
- 20:9 长屏布局和点击热区。
- 真实支付、到账。
- 视频首次播放的下载与流播：猎雪首领战视频、酒窖船长视频、典藏返场大奖视频本轮都没触发；老包有 VideoClip 被裁、首帧超时保护缺失的风险，见盘点报告 §2。
- 圣夜截击整套：Editor 下也没验（IsOn=0）。真机要服务端整版部署加 df 出的 DLC。
- 跨服榜（猎雪排行、圣夜加冕）：本地只有一个服。

## 7. 环境与复现
- 编译：服务端 Game / Map / Center Hotfix `dotnet build` 都是 0 错误（`logs\build_*.log`，18:01~18:03）；新 Hotfix dll 已拷进三个 bin，md5 一致。Unity 的 ScriptAssemblies 是 17:44 编的，晚于主仓升级。
- 导表：`gdconfig\Tools\table_exporter\ExportTable.py` 三个签名都在、0 个 ERROR（`logs\export.log`）。`x3_protogen_feed_check.py` 比对 client 和三个 bin，615/615 一致，exit 0（`logs\feedcheck_pre.log`），所以不需要再喂。
- 起服：18:04~18:05 三个服都有 `Server Start Success`，0 条类型加载异常，端口 23065 / 26080 / 26081 在监听，Center 有 `OnServiceUp ServerID 3080`，GM `GMGetServerTime` 有 `TELNET MESSAGE`。
- 18:36 本地服的 MongoDB 连接超时（`MongoConnectionException`，环境问题），客户端断线，点确定重连后恢复。
- 登录：Unity 进 Play 时先自动登到了 **6870**（圣夜截击开发 worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` 的服，不是本岗起的，本岗没碰它的进程），然后用客户端 GM `gmswitchtoserverbyid 3080` 切到 3080 建了新号 34212。
- 复现命令（`python C:\ADHD_agent\KB\方法论\tools\x3_gm.py --sid 3080 "<命令>"`）：
  - 开活动：`!gm @34212 GMAddServerActivityByCfgId <cfg> 20160`，主活动 10072421 / 109301 / 106903 / 10072161 / 103748 / 10072431 / 10072301 / 10072515 / 10072517 / 10072519，配套活动跟着自动开出来。
  - 108205 是跨服活动：`--csid 65 "!gm GMAddCrossServerActivityByCfgId 108205 20160"`。
  - 加道具：`!gm @34212 GMAddItem 9820075 30`、`GMAddItem 9820076 5`、`GMAddItem 30003 1900`、`GMWineCupAddCostItem 10`、`GMWineCupAddMagnifier 3`、`GMCollectCardAddBox 1 3`。
  - 客户端 GM：`gmskipallguide`、`gmaddlevel 20`、`gmquarantineskipall`、`gmlang de` / `gmlang cn`（**已切回中文**）。
- 活动实例 ID：猎雪 7721699467793006592、酒窖 7721699764145750016、典藏返场 7721699888699801600、限时抢购 7721699931649474560、跨年折扣 7721699974599147520、纪念册 7721700017548820480、鉴藏册 7721700103448166400、截击累充 7721699300289282048、雪花商店 7721699381893660672、倒数日历 7721699424843333632、截击通行证 7721700265866559488。
- 本岗工具：`tools\w3.py`、`tools\rec_flow.py`；流程脚本在 `flows\*.json`。

## 8. 看完怎么恢复（本人说了再做，本岗没做）
本轮**没用 `x3_overlay_incr.py` 叠加**：主仓已经由你升级到 df tip，候选提交就是 HEAD，所以没有 snapshot，也就不需要 overlay restore。恢复只要做下面这些：
1. Unity 退出 Play：`python C:\x3-project\.agents\skills\DebugUtils\scripts\editor_reload.py stop`（在 `C:\x3-project\client` 下执行）。
2. 两个图集还原（Unity 自动改写的那两条）：`git -C C:\x3-project checkout -- client/Assets/Res/UI/Chat/Sprite/Nameplate/NameplateAtlas_P2.spriteatlas client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P10.spriteatlas`。之后 git status 应该回到 128 条。
3. 停本地服：`python C:/x3-project/server/Tools/stop_gs.py --server_id 3080 --grace 10 --center`。Center 65 也是本岗起的，可以一起停。**别动 6870 / 198**，那是圣夜截击 worktree 的服。
4. 租约归还：`python C:\ADHD_agent\KB\方法论\tools\x3_unity_lease.py release --who 本人查看-C042 --baseline 128`（第 2 步之后基线就是 128）。
5. 活动实例：重启本地服后 GM 开的实例会全部消失，不用逐个删。
6. 以后如果真要做「叠加」：`python C:\ADHD_agent\KB\方法论\tools\x3_overlay_incr.py restore --repo C:\x3-project --run <E 盘运行目录>`，然后 `verify`。本轮没有运行目录。
