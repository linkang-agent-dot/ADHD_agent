# C040 圣诞 W3（12-28 ~ 01-03）+ 纪念册/鉴藏册 真机 DLC 验证报告

> **岗位**：`dlcreal`（真机 DLC 验证 · 只看不改）
> **日期**：2026-12-21
> **上游依据**：[dlc_scan.md](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0021/dlc_scan.md)（T0021）
> **核心口径**：线上老包 **`0.10.5133`** + Beta 现有最高映射 DLC **`0.10.5154`**（不改远端 entrance、不改测试服时间、不开关活动、不真付）

---

## 一、一句话结论

**实测发现 1 项阻断缺陷、2 项中度问题、5 项轻微瑕疵，全局 0 条 `MissingMethodException` / `NullReferenceException` / `TypeLoadException`。**
本次纠偏了上游「beta 一台都没开」的误判（通过查询 Beta 330 逻辑时间 `2027-02-25` 与 MongoDB `ServerActivity`，确认 4 个核心活动在 330 服正在运行），并在空闲联网真机上完成了这 **4 项已开活动（异族大富翁·圣夜猎雪全套、圣夜纪念册 S1+柳柳皮肤礼、船长的酒窖全套、典藏返场转盘）** 的真机实测与德语抽查；其余 **4 项（鉴藏册、限时抢购第 3 轮、跨年折扣、圣夜截击）** 在全 beta 均未开启或未合入 master/DLC，按规矩记为未覆盖并附补测步骤。

- **阻断（1 项）**：**圣夜纪念册 S1** 同会话内通过圣夜纪念令领取或发放卡盒（MongoDB 实证 `collectCard.boxInventory = {"1": 6, "2": 5}`）后，切至「开卡包」页仍持续显示 **`持有 ×0` /「前往」无法开盒**，必须大退重启重登才同步亮红点。
- **需本人拍板的环境/发版缺口**：
  1. Beta entrance 现有最高映射仍停在 `0.10.5133 -> DLC 5154`（`dev` `eca9bcd5`），尚未指向今日最新 gold DLC `5161` / beta DLC `5163`（差大富翁首领模型清理 `bf86c96d`、ActvPayGacha 按需视频 `7a566838`、累充白名单 `662f1753` 3 条提交）。
  2. 异族大富翁（差 7 条）、典藏返场转盘（差 12 条，目前仍落位在「酒馆活动」而非「圣诞狂欢」组）、圣夜截击（master/DLC 全缺、协议 2704 需服务端整版部署且 `IsOn=0`）需决定合入与开服排期。

---

## 二、版本身份与测试环境（logcat 原文核实）

| 项 | 值 | 证据与说明 |
| --- | --- | --- |
| **真机设备** | `mac13 / RFCW70RHYGA`（**Samsung SM-F946U1**，Android 14 / SDK 34，展开态 `1812×2176`，录屏视频流 `1064×1280`，剩余存储 `167.7 GiB`） | 空闲联网实机。注：已装 5133/5128 的两台空闲 20:9 长屏机 `5a6cd7d3`（OnePlus CPH2551）与 `XNC0224425002837`（HUAWEI LEM-AL00）实测无 Wi-Fi 断网（已将 `5a6cd7d3` 恢复原 `trick.json`）；`8URDU20430012610`（HUAWEI OXF-AN00）与 `R5CR30YEZ2F` 被其他任务占用，严格遵守不抢设备规矩。 |
| **线上老包** | `com.a3.tavernlegend.googleplay` **`0.10.5133`**（`versionCode=5133`） | 线上主力安卓母包 |
| **热更路由** | 原机内 `trick.json = {"env_name":"beta","enable_debug":true}` | **全程未修改、无残留**；未改动任何远端 entrance 配置 |
| **加载 DLC** | **`0.10.5154`**（GitLab Job `190369` `android/beta/all`，`dev` `eca9bcd58ba`） | 当前 beta entrance 现有映射中的最高版本（`0.10.5133 -> 5154`） |
| **测试服与账号** | Beta **330 服**（`dev` 分支，逻辑时间 **`2027-02-25 01:33:14`**），测试账号 `uid=16809`（`Player16809`） | 先按 `force_server_id=310` 登录后游戏内切服至 `#330`；仅对本人测试号 `16809` 执行成长解锁与道具 GM，未动服务器时间与活动开关 |
| **完整日志** | Part 1：[part1_device.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/logs/logs/part1_device.log)（42,308 行）<br>Part 2：[part2.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/logs/logs/part2.log)（4,647 行） | `MissingMethodException = 0`、`NullReferenceException = 0`、`TypeLoadException = 0` |

**必查版本身份 logcat 原文**：
```text
# Part 1 (part1_device.log)
L277:  [ThreadID:1] Pull bundle manifest from cache succeed, source = main, version = 5154
L1294: [ThreadID:1] DownloadTextAsync success, url: https://9058af16802e2fx3-tgsbeta.a3games.com/tgs/gateway2/entrance?client_id=x3:0.10.5133&bundle_id=com.a3.tavernlegend.googleplay cost: 71405
L1335: [ThreadID:1] minPatchVersion:5133 from build version
L1417: [ThreadID:1] Pull bundle manifest from cache succeed, source = ondemand, version = 5154
L1654: [ThreadID:1] Streaming group 'Hotfix' is ready
L8223: [ThreadID:1] ConnectServer: serverId=330 mergedServerId: 330
L8239: [ThreadID:1] OnConnectServerAck: 0

# Part 2 (part2.log, 重启复进 330)
L209:  12-21 19:35:30.481 I/Unity (28870): [ThreadID:1] Pull bundle manifest from cache succeed, source = main, version = 5154
L527:  12-21 19:37:05.024 I/Unity (28870): [ThreadID:1] minPatchVersion:5133 from build version
L562:  12-21 19:37:05.211 I/Unity (28870): [ThreadID:1] Pull bundle manifest from cache succeed, source = ondemand, version = 5154
L694:  12-21 19:37:09.347 I/Unity (28870): [ThreadID:1] Streaming group 'Hotfix' is ready
L983:  12-21 19:37:14.589 I/Unity (28870): [ThreadID:1] ConnectServer: serverId=330 mergedServerId: 330
L1023: 12-21 19:37:14.896 I/Unity (28870): [ThreadID:1] OnConnectServerAck: 0
```

> **重要纠偏（Beta 330 活动现状）**：上游 T0021 查 iGame 活动单见 `10840~10857` 全为 `status=14` 遂判定「beta 一台都没开」。本次直接查 Beta 330 逻辑时间（`2027-02-25`）与 MongoDB `ServerActivity`，证实 330 服实际有 4 组 W3 活动正在生效窗口内（`2027-02-20 09:55 ~ 2027-02-27 09:55`）：`10072421~427`（圣夜猎雪全套）、`10072431~432`（圣夜纪念册 S1 + 纪念令，且有两套重叠实例）、`109301~303`（船长的酒窖全套）、`106903`（典藏返场转盘）。其余 9 台 beta 服均无本次 W3 活动。

---

## 三、每活动一行总表（共 8 项）

| # | 看板名 → 配置名（ActvOnline） | 结论 | 入口 / 首屏 | 核心操作与领奖结算 | 付费确认窗 | 视频 / 按需下载 | 德语（`de`） | 异常 / 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1** | **异族大富翁**（第一优先）→ 圣夜猎雪（`10072421` + `10072422~427`） | **轻微**（含 1 项 P2 体验隐患 + 3 项 P3） | 图标无白框；**首进下载 25s 期间上半屏纯深蓝空屏**（P2） | 普通骰 `9820075` / 雪晶骰 `9820076` 走格打怪结算、猎手预览、5 配套页签（拼图/累充/通行证领 1 级/排行/集市 160 勋章换雪晶骰）全通 | 特权 `$9.99` 弹一键全购对比确认窗；通行证高级锁弹 `$9.99` 确认窗 | `v41_fletcher_idle`/`ult_cine`/`fire1`、`yeti_hit_*` 播完回调正常，0 异常；首进未分单视频打包等 **25.1s** | 主城/集市 `Winterbasar` 与底部 6 页签完整无溢框 | 0 崩溃异常；P3：特权旧文案（全格满级/绯红修女）、雪晶骰「岛屿数」旧词、圣夜累充 200 档排在 100 档前；跑的是 5154 版（不含 df 7 条与 master `bf86c96d`） |
| **2** | **圣夜纪念册 S1 + 柳柳「极光灵鹿」皮肤礼**（`10072431` / `10072432` / `5826680`） | **阻断**（1 项 P1 阻断 + 1 项 P2 日志报错 + 2 项 P3） | 入口与全部卡图（12-17 ASTC）**0 白框、0 灰块**；切皮肤礼页左侧「纪念册」被返回球遮半词（P3） | 纪念令 1 级一键领补给卡包×1 到账 DB，**但同会话切「开卡包」页全显 `持有 ×0` 无法开盒（P1 阻断）**，须大退重登才亮红点 | 柳柳 `5826680`（`$99.99`）全项对齐 `CollectCardData.cs`，正确触发 `SdkBuyProduct`+`create order`（无应用内二次确认窗，无 GMS 时遮罩等 ~120s 超时） | `skin_liuliu_aurora_pack.mp4` 首次远程按需 **2.83s** 出首帧，二次本地缓存 **228ms** 秒开，0 异常 | `Schneemärchen · S1` 卡册与皮肤礼 `Weihnachtskarten-Angebot` 无溢框（同现返回球遮 `Sammlung` 半词） | 0 崩溃异常；**P2**：每次打开纪念册必打 `E/Unity`: `Empty bundle path for asset: UIRankTemplate_New.prefab`；330 服开重两套实例致双入口 |
| **3** | **圣夜永冬鉴藏册**（`10072301`） | **未覆盖** | — | — | — | — | — | 全 beta 10 台服均未开（仅正式服 15773 在线，严禁测正式服/自开活动） |
| **4** | **船长的酒窖·圣诞版**（`109301~109303`，猜酒杯） | **轻微**（核心全通，1 处 P3 旧主题装饰残留） | 图标与首屏高清无白框 | 放大镜、3 瓶倒酒猜杯、补给站 `109303`（含头像框「圣夜醇酿」与纪念卡「为你举杯」）、酒窖通行证 `109302` 均正常 | 侍酒师特权 `$4.99` 正常弹一键全购对比确认窗（右下角 `-33%` 底留旧红唇印 P3） | `WineCupXmasNormal.mp4` 首进按需 **7.35s** 出首帧；`WineCupXmasUnhappy.mp4` 双缓冲 **237ms** 切换、播完自动回正；阿米娜动态卡 131ms 秒播 | 未覆盖（32m 租约到期自然归还） | 0 崩溃异常；录屏完整 |
| **5** | **典藏返场转盘**（`106903`，贬值转盘） | **轻微**（核心全通；位置与 df 分叉差异） | 图标无白框；**实际落位在「酒馆活动」页签栏，不在「圣诞狂欢」组** | 5 档 10 件自选、确认锁定弹窗、实抽 2 次（每次扣 10 币 `30003`，中传奇技能书×8 / ×12 并弹获得窗）全通 | 买币弹窗 `2026501~2026505`（`$4.99`~`$49.99`）正常展示 | master 5154 旧演出无立绘视频（df 12 条未入 DLC） | 未覆盖（32m 租约到期自然归还） | 0 崩溃异常；跑的是 master 旧演出（缺 df 12 条提交） |
| **6** | **限时抢购·第 3 轮**（`10072161`） | **未覆盖** | — | — | — | — | — | Beta 与正式服均无活动单 |
| **7** | **跨年折扣·折扣券第 2 轮**（`103748`） | **未覆盖** | — | — | — | — | — | Beta 无单（330 仅开着上一期圣诞折扣 `103747`）；正式服 15767 已撤回 |
| **8** | **圣夜截击**（打飞艇·NIKKE 版，`10072513~519` / `108205`） | **未覆盖（全阻塞）** | — | — | — | — | — | master/DLC 完全没有代码与配置；协议 2703→2704、CenterServer 非热更需服务端整版部署；主活动 `IsOn=0`；beta 从未开过 |

---

## 四、问题清单（按严重度排序，每条附实测截图/录屏 + 日志证据）

### 【P1 阻断】1. 圣夜纪念册 S1：同会话领盒/获盒后，「开卡包」页未同步仍显 `持有 ×0` 无法开盒
- **现象**：在 Beta 330 服测试号 `16809` 同一次在线会话中，先通过 GM 发放 `9820078`（补给卡包）×5、`9820079`（典藏礼盒）×5，随后在「圣夜纪念令」1 级点击「一键领取」弹出获得窗「补给卡包 ×1」（共 6 个补给卡包 + 5 个典藏礼盒）。紧接着切至相邻的「开卡包」页签，4 档卡包全部显示 **`持有 ×0`**，主按钮显示「前往」而非「开启」，点击只弹获取途径，**完全无法开盒**。
- **服务端数据对照（MongoDB 权威证据）**：直查 Beta 330 `ServerPlayer._id=16809` 证实服务端已实时入库：
  ```json
  "collectCard": { "boxInventory": { "1": 6, "2": 5, "3": 0, "4": 0 }, "storageMigrated": true }
  ```
- **重登对照**：大退重启重登后进入 S1 纪念册，「Öffnen（开卡包）」页签图标立刻亮起红色 `!` 红点，说明仅在登录全量下发时同步了 `boxInventory`，在线获盒（含活动内纪念令领奖）后客户端未收到增量同步或未刷新 `CollectCardMeta.Data`。
- **证据**：
  - 领奖成功：[s1_05b_pass_claimed.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/s1_05b_pass_claimed.png)
  - 同会话切开卡包显 0：[s1_06b_box_selected.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/s1_06b_box_selected.png)、[s1_06_openbox_page.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/s1_06_openbox_page.png)
  - 重登后亮红点：[de_03_s1_main.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/de_03_s1_main.png)
  - 录屏：[s1_album_dlc5154.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/s1_album_dlc5154.mp4)

### 【P2 中度】2. 圣夜纪念册 S1：每次打开界面稳定报 `E/Unity` 缺失模板 Prefab 错误
- **现象**：每次打开 `UIActvCollectCardEntry` 或 `UICollectCardFestival`，`UICollectCardHost.LoadNativeTemplatesAsync` 加载 `UIRankTemplate_New.prefab` 失败并输出 `E/Unity` 错误堆栈（虽有降级容错未崩溃，但必现报错污染线上日志监控）。
- **logcat 原文**（[part1_device.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/logs/logs/part1_device.log) `L20055-20059`、`L31966-31970`）：
  ```text
  Empty bundle path for asset: Assets/Res/UI/Prefab/Public/UIRankTemplate_New.prefab
  UI.<LoadPrefabAssetAsync>d__117:MoveNext() (at /Users/tap4fun/x3/x3-project/x3-project/client/Assets/Scripts/UI/CollectCard/UICollectCardHost.cs:517)
  UI.UICollectCardHost:LoadPrefabAssetAsync(String, CancellationToken)
  UI.<LoadNativeTemplatesAsync>d__108:MoveNext() (at /Users/tap4fun/x3/x3-project/x3-project/client/Assets/Scripts/UI/CollectCard/UICollectCardHost.cs:309)
  ```

### 【P2 中度 / 体验】3. 异族大富翁：首次进入按需下载整目录视频耗时 25.1 秒，期间上半屏纯深蓝空屏无占位
- **现象**：因 `Res/Video/MonsterMonopoly` 未登记 `SeparateOnDemandVideoFolders`（未按单视频拆分），老包首次进入「圣夜猎雪」需下载整包目录，实测从打开到 `v41_fletcher_idle` 准备完成耗时 **25.1 秒**；期间上半屏战区没有任何静态立绘兜底或加载进度提示，呈现一大片纯深蓝色空区域，易被玩家误判为加载卡死/白屏。
- **证据**：
  - 空屏截图：[m02_monopoly_open.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/m02_monopoly_open.png) → 25s 后正常：[m02b_monopoly_wait.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/m02b_monopoly_wait.png)
  - 录屏：[monopoly_dlc5154.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/monopoly_dlc5154.mp4)
  - logcat 原文：
    ```text
    12-21 19:14:27.297 I/Unity (11724): [ThreadID:1] FloatMsg=Text_Downloading_Tip
    12-21 19:14:27.466 I/Unity (11724): [ThreadID:1] WndMgr show ui UIActvMonsterMonopoly ...
    12-21 19:14:52.453 I/Unity (11724): [ThreadID:1] [MonsterMonopoly] Prepare url: v41_fletcher_idle -> file:///.../ed8aa126d94159e974d22414f5fa7303.mp4
    ```

### 【P3 轻微】4. 异族大富翁：猎手特权礼包文案过时 + 倒计时压人物头顶 + 雪晶骰残留「岛屿数」旧词
- **现象**：
  1. 猎手特权礼包窗仍展示旧版规则与旧皮名：「全格满级·击杀200%·自动复活」「激活三档立享全格满级与维奥莱特史诗皮肤」「史诗皮肤·绯红修女 维奥莱特」（与 12-10 取消全格满级、12-11 定稿新皮「圣夜星辰·维奥莱特」不符）；且副标题倒计时微压人物额头；
  2. 雪晶骰选点弹窗标题写着「选择前进的**岛屿数**」（普通大富翁/航海之路旧文案）。
- **证据**：[m04_privilege_pack.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/m04_privilege_pack.png)、[m06_snow_picker.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/m06_snow_picker.png)

### 【P3 轻微】5. 异族大富翁·圣夜累充（`10072425`）：档位排序颠倒（200 分排在 100 分前）
- **现象**：圣夜累充列表第 1 档为 50 积分，第 2 档为 **200 积分**，第 3 档却为 **100 积分**（顺序倒置）。
- **证据**：[m09_tab_cumrecharge.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/m09_tab_cumrecharge.png)

### 【P3 轻微】6. 圣夜纪念册 S1：切「圣夜换装」时底部栏左端页签文字被返回球遮挡
- **现象**：切到「圣夜换装（Kostüm）」时，底部栏右侧露出第 7 格「跨服 / Rang」，导致最左侧第 1 格被左下角红色返回球压住前半词（中文仅露「念册」，德语仅露「mlung」）。
- **证据**：[s1_07_skin_pack_5826680.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/s1_07_skin_pack_5826680.png)、[de_03b_s1_skinpack.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/de_03b_s1_skinpack.png)

### 【P3 轻微】7. 船长的酒窖·侍酒师特权：右下角 `-33%` 折扣标底留旧主题红唇印装饰
- **现象**：一键全购 `$49.99` 右下角的 `-33%` 折扣角标背后残留旧主题红色唇印图标元素。
- **证据**：[w04_privilege.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/w04_privilege.png)

### 【P3 观察点】8. 柳柳皮肤礼 `5826680`（`$99.99`）直购无应用内二次确认窗 + 330 服重复开双实例
- **现象**：① 点击 `$99.99` 后直接发起 `SdkBuyProduct 115, Gift, 5826680` → `Posted create order` → 拉起 GoogleChannelPay（无应用内二次确认窗；在无 GMS 测试机上全屏等待菊花持续约 120s 直至 `[LPay] BuyProduct sdk_timeout` 才释放，期间返回键被遮罩拦截）；② Beta 330 服当前挂了两套重叠的 `10072431`/`10072432` 活动实例，导致主城与圣诞狂欢组内出现两个重复「圣夜纪念册」入口（属测试服配置，上线单注意勿重开）。
- **证据**：[s1_13_spinner_60s.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/s1_13_spinner_60s.png)、[r01_xmas_carnival.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/r01_xmas_carnival.png)、[part1_device.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/logs/logs/part1_device.log) `L38026-40786`

---

## 五、未覆盖项与补测步骤

| 未覆盖项 | 未覆盖原因 | 最小补测步骤（需本人/QA 先置环境） |
| --- | --- | --- |
| **DLC `5161` / `5163` 差额轻复测**（大富翁首领清理 `bf86c96d`、ActvPayGacha 按需视频 `7a566838`、累充白名单 `662f1753`） | 本岗严禁修改远端 beta entrance；目前 beta entrance 最高映射为 `0.10.5133 -> 5154` | 1. 由维护人把 beta entrance 的 `0.10.5133` 指向最新 `5161`/`5163`（或包含 df 差额提交的新 beta DLC）；<br>2. 老包 `0.10.5133` 重启拉齐新 `Hotfix` 后，复测大富翁首领战斗表现与典藏返场视频按需加载。 |
| **③ 圣夜永冬鉴藏册（`10072301`）** | 全 beta 10 台服均未开（仅正式服 15773 在线） | 1. QA 在 Beta 330 提交开启 `10072301`（窗口覆盖 330 逻辑时间 `2027-02-25`）；<br>2. 老包 `0.10.5133` + 最新 DLC 进入翻页、验证缺卡详情橙色加号许愿逻辑、领阶段奖、切德语截主屏。 |
| **⑥ 限时抢购第 3 轮（`10072161`）& ⑦ 跨年折扣第 2 轮（`103748`）** | Beta 与正式服均无有效活动单（正式服跨年折扣 15767 已撤回） | 1. QA 在 Beta 330 提交 `10072161`、`103748`（正式服同步重提 `103748`）；<br>2. 老包 + 最新 DLC 核对货架/限购/倒计时/确认窗、折扣券说明及德语显示。 |
| **⑧ 圣夜截击（打飞艇·NIKKE 版，`10072513~519` / `108205`）** | 全阻塞：master 与任何 DLC 均无代码/配置；协议 2703→2704、CenterServer 非热更需整版部署；`10072513/514` 的 `IsOn=0` | 1. 将 `dev_festival` 合入 master（或单独在 df 打 beta DLC）；<br>2. 用含 2704 协议的 df 镜像整版部署一台 beta 服（Play+Map+Center 同升）；<br>3. 将 `10072513`/`10072514` 的 `IsOn` 置 1 并提交全套 `10072513~519` + `108205`；<br>4. 老包 `0.10.5133` + 新 DLC 实测开炮、4 档子弹/冲击波、击沉/幸运池/尾刀、3 个 shader 变体、整屏视频首次加载与德语 HUD。 |
| **船长的酒窖 & 典藏返场转盘德语页、20:9 纯长屏复测** | `RFCW70RHYGA`（折叠展开屏）32 分钟租约在切完大富翁与 S1 德语后自然到期归还；另两台空闲 20:9 机无 Wi-Fi | 1. 借空闲联网 20:9 手机（如 `8URDU20430012610` HUAWEI OXF-AN00）装老包 `0.10.5133` + 最新 DLC；<br>2. 补截酒窖与典藏返场的德语主界面/规则窗及 20:9 竖长屏首屏热区。 |
| **老包 `0.10.5051` 视频专项复测** | 无装有 `0.10.5051` 的空闲联网机 | 找/装 `0.10.5051`（VideoClip 裁剪老包）连 beta 拉最新 DLC，重点复跑大富翁战斗播片、S1 皮肤礼视频与船长的酒窖三段视频确认 0 `MissingMethodException`。 |

---

## 六、证据文件索引

- **录屏**（全部位于 `C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0023\shots\`）：
  - [monopoly_dlc5154.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/monopoly_dlc5154.mp4)（306 MB，大富翁首进 25s 下载→战斗播片→雪晶骰→5 配套页签→集市兑换→通行证领奖与确认窗）
  - [s1_album_dlc5154.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/s1_album_dlc5154.mp4)（128 MB，圣夜纪念册 S1 卡图→纪念令领盒→开卡包显 0 阻断现场→柳柳 5826680 皮肤礼与按需视频）
  - [winecup_dlc5154.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/winecup_dlc5154.mp4)（137 MB，船长的酒窖首进按需视频→放大镜→倒酒猜杯双缓冲切播→侍酒师特权）
  - [rerun_spin_dlc5154.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/rerun_spin_dlc5154.mp4)（131 MB，典藏返场自选 10 件→锁定→连续 2 抽与获得窗结算）
  - [de_walkthrough_dlc5154.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/shots/de_walkthrough_dlc5154.mp4)（236 MB，切换德语→大富翁与圣夜纪念册 S1 德语走查）
- **日志**：
  - [part1_device.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/logs/logs/part1_device.log)
  - [part2.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/logs/logs/part2.log)
