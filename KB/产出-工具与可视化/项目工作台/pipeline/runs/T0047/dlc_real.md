# C040 圣诞 W3（12-28 ~ 01-03）+ 纪念册/鉴藏册 真机 DLC 验证报告（第 2 轮 · DLC 5169）

> **岗位**：`dlcreal`（真机 DLC 验证 · 只看不改）
> **日期**：2026-12-22
> **上游依据**：[dlc_push.md](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0029/dlc_push.md)（T0029）、[dlc_real.md](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0023/dlc_real.md)（T0023）、[返工记录.md](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0028/返工/返工记录.md)（T0028）
> **核心口径**：线上老包 **`0.10.5133`**（`com.a3.tavernlegend.googleplay`）+ 最新 Beta DLC **`0.10.5169`**（`master` `15aa421b`，20:9 长屏真机 `1080×2400`，不改远端 entrance、不改测试服时间、不开关活动、不真付）

---

## 一、一句话结论

**阻塞：圣夜截击（`10072513~519` / `108205`）仍全阻塞（master/DLC 全缺、协议 `2703→2704` + `CenterServer` 非热更 + `IsOn=0`、另线 `!7633→dev` 仍冲突，需跟车负责人 12-23 前解冲突并整版停服部署）；并行修复 MR `!7930` 截至 `12:15` 仍为 Draft 未合入 `master`，故当前 DLC `0.10.5169` 暂不含 `!7930` 修复。**

本轮在 **20:9 长屏真机（Samsung SM-A5260，1080×2400）** 上以 **线上老包 `0.10.5133` + Beta DLC `0.10.5169`** 完成了上轮 3 项未覆盖新开活动（**跨年折扣第 2 轮 `103748`、圣夜永冬鉴藏册 `10072301`、限时抢购第 3 轮 `10072161`**）的实机补测，并复核了 DLC `5169` 新增的 **异族大富翁（`10072421`）分段加载**与**典藏返场（`106903`）新界面**。4 份全量 logcat 共 **36,938 行**，全局 **`MissingMethodException = 0`、`NullReferenceException = 0`、`TypeLoadException = 0`、`FATAL EXCEPTION = 0`**。

- **本轮重大销项（1 项）**：上轮 T0023（DLC 5154）发现的 **异族大富翁首进下载 25.1 秒上半屏纯深蓝空屏（P2）**，在 DLC `5169`（含 `55a16f6f222` 分段加载）上冷启动实测已优化至 **≤ 5 秒**即出 57.6→60.1fps 弗莱彻动态立绘与完整棋盘，**实证销项**。
- **本轮新发现问题（1 项中度日志/配置不齐 + 2 项轻微残留，均交 `dlcfix` 一并处理）**：
  1. **【P2 中度 · 日志/配置不齐】圣夜永冬鉴藏册「藏品回收」页必打 `E/Unity` 报错**：每次打开 `UICardBookRecycleMain` 均报 `CConstCfg.CardShopShow 配置了 6 条，但预制体只有 3 个 ItemMid 槽位，多余的将被丢弃；请配置组核对`（实测触发 3 次）。
  2. **【P3 轻微 · 配置残留】限时抢购第 3 轮（`10072161`）**：`ActvOnline` 顶栏右上角资源图标仍绑着福箱钥匙 `9820047`（P3 货架已把钥匙档全换成黄金罗盘，货架不卖钥匙），且货架木柜底纹沿用夏日棕榈叶/太阳。
  3. **【P3 轻微 · 文案残留】圣夜永冬鉴藏册（`10072301`）**：开圣诞鉴藏宝箱的获得弹窗标题仍为通用旧词「获得海域藏品」。
- **本轮未覆盖项（待 `!7930` + 上述 3 项合入出新 DLC 后合并一次复查销项）**：因 `12:05` `pc-2010092` USB 瞬断且恢复后被他任务占用，本轮在 DLC `5169` 上未能补完「典藏返场实抽新演出/按需视频」「限时抢购 500 钻二次确认落单」及「跨年折扣/鉴藏册/限时抢购/酒窖/典藏返场 德语长文本」；另「鉴藏册卡包商店（节日藏品兑换）」在 Beta 330 商品列表为空经查系测试服时间 `2027-02-25` 超出商品限时 `TC 723002`（`2026-12-08 ~ 2027-01-04`）的环境原因，**非线上缺陷**。

---

## 二、版本身份与测试环境（logcat 原文核实）

| 项 | 值 | 证据与说明 |
| --- | --- | --- |
| **真机设备** | `pc-2010092 / R5CR9011WQY`（**Samsung SM-A5260**，Android 12 / SDK 31，物理分辨率 **`1080×2400` 精确 20:9 长屏**，录屏视频流 `576×1280`，可用存储 `90.5 GiB`） | 空闲联网实机（Wi-Fi `tap4fun` VALIDATED）。注：曾尝试 `mac13/A4FKVB5705000178`（HONOR PTP-AN00），触发荣耀安全模式拦截无法静默装包遂改用本机。 |
| **线上老包** | `com.a3.tavernlegend.googleplay` **`0.10.5133`**（`versionCode=5133`，OTA id=`79590`） | 线上主力安卓母包，免登录直链安装 |
| **热更路由** | 测试前设备未装 X3（无原 `trick.json`）；测试期写入 `{"env_name":"beta","enable_debug":true}` | 测完已由脚本 `rm -f` 清理干净；未修改任何远端 entrance 配置 |
| **加载 DLC** | **`0.10.5169`**（GitLab [Job #193285](https://git.tap4fun.com/x3/x3-project/-/jobs/193285)，`master` `15aa421b`，含 12-21 下午 30 条圣诞 W3 客户端大单） | 由上游 T0029 切入 beta entrance id=292；首启完整下载 `Hotfix` 后强杀重启确认 `Streaming group 'Hotfix' is ready` 再走查 |
| **测试服与账号** | Beta **330 服**（逻辑时间 **`2027-02-25 18:41 UTC`**），测试账号 **`uid=17176`**（35 级、112 万钻） | 仅对本人测试号 `17176` 执行少量测试道具 GM（`230025×2`、`9820075×5`、`9820076×2`、`30003×20`），未动服务器时间与活动开关 |
| **完整日志** | Boot1：[part1_boot.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p1/logs/part1_boot.log)（6,864 行）<br>Boot1b：[part1b_boot.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p1b/logs/part1b_boot.log)（7,725 行）<br>重启1：[part2_interactive.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p1b/logs/part2_interactive.log)（4,988 行）<br>全流程走查：[walkthrough.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p2/logs/walkthrough.log)（17,361 行） | 合计 **36,938 行**；`MissingMethodException = 0`、`NullReferenceException = 0`、`TypeLoadException = 0`、`FATAL = 0` |
| **全流程录屏** | [walkthrough_20x9_dlc5169.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/walkthrough_20x9_dlc5169.mp4) | `ffprobe` 校验通过：H.264 `576×1280`，时长 `22m06s`（1326.6s），`82.13 MB` |

**必查版本身份 logcat 原文**：
```text
# Boot 1 首次拉取远端 5169 Manifest (part1_boot.log)
L508:  12-22 10:32:50.741 I/Unity (28643): [ThreadID:1] DownloadTextAsync success, url: https://9058af16802e2fx3-tgsbeta.a3games.com/tgs/gateway2/entrance?client_id=x3:0.10.5133&bundle_id=com.a3.tavernlegend.googleplay cost: 444
L526:  12-22 10:32:50.893 I/Unity (28643): [ThreadID:1] minPatchVersion:5133 from build version
L540:  12-22 10:32:56.072 I/Unity (28643): [ThreadID:1] Pull remote bundle manifest succeed, name = main, ver = 5169
L551:  12-22 10:32:57.175 I/Unity (28643): [ThreadID:1] Pull remote bundle manifest succeed, name = ondemand, ver = 5169
L1175: 12-22 10:33:13.096 I/Unity (28643): [ThreadID:1] ConnectServer: serverId=330 mergedServerId: 330
L1187: 12-22 10:33:13.833 I/Unity (28643): [ThreadID:1] OnConnectServerAck: 0

# Hotfix 下载完毕强杀重启走查 (walkthrough.log)
12-22 11:42:28.536 I/Unity (19647): [ThreadID:1] Pull bundle manifest from cache succeed, source = main, version = 5169
12-22 11:42:30.393 I/Unity (19647): [ThreadID:1] minPatchVersion:5133 from build version
12-22 11:42:30.588 I/Unity (19647): [ThreadID:1] Pull bundle manifest from cache succeed, source = ondemand, version = 5169
12-22 11:42:36.313 I/Unity (19647): [ThreadID:1] Streaming group 'Hotfix' is ready
12-22 11:42:40.242 I/Unity (19647): [ThreadID:1] ConnectServer: serverId=330 mergedServerId: 330
12-22 11:42:40.532 I/Unity (19647): [ThreadID:1] OnConnectServerAck: 0
12-22 11:42:40.550 I/Unity (19647): [ThreadID:1] CreateLoginReq: playerId: 17176, serverId: 330
```

---

## 三、每活动一行总表（共 8 项 · 结合 DLC 5169 实测与 T0023 继承项）

| # | 看板名 → 配置名（ActvOnline） | 本轮结论 | 20:9 入口 / 首屏 | 核心操作与领奖结算 | 付费确认窗 | 视频 / 按需下载 | 德语（`de`） | 异常 / 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **1** | **异族大富翁**（第一优先）→ 圣夜猎雪（`10072421` + `10072422~427`） | **轻微**（上轮 25s 空屏 P2 **已销项**；待 `!7930` 补德语键/旧皮名） | 图标无白框；20:9 布局无裁切；**冷进 ≤5s 出画**（上轮 25.1s） | 实投普通骰 `84→83`、单次打击奖励结算、排行积分 `20` 与阶段奖励/世界排名图标全通 | T0023 已验证特权/通行证 `$9.99` 确认窗 | **DLC 5169 分段加载生效**：`11:55:19` 开窗 → `t=4s`（`06b`）已 57.6→60.1fps 流畅播放弗莱彻动态视频，0 崩溃异常 | T0023 已测主界面/集市；`!7930` 补 14 键未进 5169 | 0 崩溃异常；`!7930` 合入后复查德语 14 键与特权预览名 |
| **2** | **圣夜纪念册 S1 + 柳柳皮肤礼**（`10072431` / `10072432` / `5826680`） | **阻断（既有待 `!7930` 合入）** | 20:9 首屏高清，12-17 ASTC 卡图 **0 白框、0 灰块** | `!7930` 未合入 master，5169 仍不含开卡包即时同步修复（T0023 P1）与跨年日期修复 | T0023 已验证 `5826680`（`$99.99`） | T0023 已验证 `skin_liuliu_aurora_pack.mp4` 按需播片 | T0023 已测德语 | 0 崩溃异常；5169 实测仍复现 `UIRankTemplate_New.prefab` `E/Unity`（`L11:45:14` / `L11:53:09`），待 `!7930` 合入复查 |
| **3** | **圣夜永冬鉴藏册**（`10072301`，本轮重点补测） | **轻微（含 1 项 P2 日志报错 + 1 项 P3 文案）** | 20:9 首屏 6 章 54 件高清，**0 白框、0 灰块、0 裁切** | 鉴赏家手册翻页、缺卡橙色 `+` 许愿、在线发橙盒 `230025` 即时同步亮红点、**实开 1 盒出 3 件圣诞藏品（`牛奶饼干盘`/`礼物标签串`/`银鹿角盔`）并推进 `3/54`**、藏品回收页全通 | 每日礼包 `$0.99/$2.99/$4.99`；点底部 6 折一键全购弹「黑金鉴赏证 `$19.99` 立即解锁」确认窗 | 无独立视频，全 60fps | 未覆盖（USB 瞬断） | 0 崩溃异常；**新发现 P2**：藏品回收页必打 `E/Unity`（`CardShopShow` 6 条 vs 3 槽位）；**P3**：开盒窗标题仍写「获得海域藏品」；330 卡包商店空系服时间 `2027-02-25` 超 `TC 723002`（`12-08~01-04`） |
| **4** | **船长的酒窖·圣诞版**（`109301~109303`） | **轻微**（继承 T0023；20:9 主城入口高清无白框） | 20:9 主城入口图标高清无白框 | T0023 已走通放大镜/倒酒猜杯/补给站/通行证 | T0023 已验证特权 `$4.99` 一键全购窗（留旧唇印 P3） | T0023 已验证双缓冲圣诞视频 | 未覆盖（USB 瞬断） | 0 崩溃异常；下轮补截德语主界面与特权窗 |
| **5** | **典藏返场转盘**（`106903`，DLC 5169 复核） | **轻微 / 部分未覆盖**（5169 新界面已验；实抽因 USB 断线未完） | 20:9 入口与 **5169 新雪夜港口窗景+右上转盘缩略图+6 件完整终极大奖**全高清无白框；仍在「酒馆活动」组（`!7930` 未合） | 已进 5169 新选奖页核对 5 档 10 件完整列表与持有币 `70`；点选极光驯鹿号后 `pc-2010092` USB 瞬断，实抽新演出待下轮补测 | T0023 已验证买币窗 `2026501~505` | 实抽演出与按需视频待下轮补测 | 未覆盖（USB 瞬断） | 0 崩溃异常；待 `!7930` 合入进圣诞组后一并补实抽演出、按需视频与德语 |
| **6** | **限时抢购·第 3 轮**（`10072161`，本轮重点补测） | **轻微（2 项 P3 配置/美术残留）** | 20:9 首屏、圣诞背景、9 档货架、场次倒计时、额外奖励 `0/10` 完整无白框 | 9 档限购库存显示正常，点 500 钻档切换绿色「确认 500」防误购二次确认正常，规则 4 条清晰；实买二次点击落单待下轮补验 | 现金档 `$4.99~$99.99` 价格与 VIP 点数展示清晰 | 无视频，60fps | 未覆盖（USB 瞬断） | 0 崩溃异常；**新发现 P3**：顶栏右上角仍绑福箱钥匙 `9820047`（P3 货架已全换罗盘无钥匙）、货架柜体底纹留夏日棕榈叶/太阳 |
| **7** | **跨年折扣·第 2 轮**（`103748`，本轮重点补测） | **通过（中文全通；德语待补）** | 20:9 香槟烟花背景、倒计时 `6D 08:35`、文案准确无白框 | 累计登录 1 天领 `20% x1`（`1278`）+ `25% x1`（`1279`）弹「收到物品！」正常，下方礼包自动显示返券 `20% x1`，规则 5 条清晰 | 点圣诞冲刺礼包「前往」跳礼包弹窗，默认勾选 `☑ 使用初级折扣券`，`$4.99→$3.99`（`20% OFF`）展示正常 | 无视频，60fps | 未覆盖（USB 瞬断） | 0 崩溃异常；注：330 同跑 `103747` 共用券窗口风险见 T0029（常规领券/UI 不受阻） |
| **8** | **圣夜截击**（打飞艇·NIKKE 版，`10072513~519` / `108205`） | **未覆盖（长期全阻塞）** | — | — | — | — | — | master/DLC 全缺；协议 `2703→2704` + `CenterServer` 非热更；`IsOn=0`；`!7633→dev` 仍冲突，待 12-23 跟车负责人处理并整版部署 |

---

## 四、问题清单（按严重度排序，每条附实测证据 + logcat 原文）

### 【新增 · P2 中度】1. 圣夜永冬鉴藏册「藏品回收」页必打 `E/Unity`：`CConstCfg.CardShopShow` 6 条超出预制体 3 槽位
- **现象**：每次切入「圣夜永冬鉴藏册 → 藏品回收（`UICardBookRecycleMain`）」，右上角预览区仅能显示 3 个宝箱图标，客户端稳定输出 `E/Unity` 错误日志提示 `CConstCfg.CardShopShow` 配了 6 条而预制体只有 3 个 `ItemMid` 槽位，多余 3 条被丢弃（本轮共进入 3 次、必现 3 次，且同步出现两条 `The referenced script (Bevel) on this Behaviour is missing!` 警告）。
- **证据**：
  - 截图：[04i_album_recycle.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04i_album_recycle.png)（右上仅显示 3 个宝箱格）
  - logcat 原文（[walkthrough.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p2/logs/walkthrough.log) `L6433-6438`、`L7080-7083`、`L7263-7266`）：
    ```text
    12-22 11:50:43.390 W/Unity   (19647): The referenced script (Bevel) on this Behaviour is missing!
    12-22 11:50:43.461 E/Unity   (19647): [ThreadID:1] [UICardBookRecycleMain] ShowShopItem: CConstCfg.CardShopShow 配置了 6 条，但预制体只有 3 个 ItemMid 槽位，多余的将被丢弃；请配置组核对
    12-22 11:50:43.461 E/Unity   (19647): UI.UICardBookRecycleMain:ShowShopItem() (at /Users/tap4fun/x3/x3-project/x3-project/client/Assets/Scripts/UI/CardBook/UICardBookRecycleMain.cs:100)
    ```
- **修复建议（交 `dlcfix`）**：核对 `CConstCfg.CardShopShow` 与 `UICardBookRecycleMain` 预制体槽位数（收口为 3 条配置或补齐槽位/改为只按槽位取前 3 且不打 Error），顺便清理 `Title` 节点的 missing `Bevel` 脚本引用。

### 【新增 · P3 轻微】2. 限时抢购·第 3 轮（`10072161`）：顶栏资源错绑福箱钥匙 `9820047` + 货架柜体留夏日棕榈叶底纹
- **现象**：
  1. `ActvOnline` 行 `10072161` 顶栏展示资源仍配着 `9820047`（圣诞福箱钥匙），导致进入限时抢购 P3 时右上角显示「福箱钥匙 `0 +`」，但 P3 货架（`ActvFlashSale 8235`）已明确把原钥匙档全部替换为黄金罗盘，界面与货架内容错位；
  2. 货架蓝灰色木柜背板雕花仍为夏日主题棕榈叶、太阳与海星（外围背景为圣诞壁炉）。
- **证据**：[05_flashsale_main.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/05_flashsale_main.png)、[05b_flashsale_buy500.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/05b_flashsale_buy500.png)；`ActvOnline__ActvOnline.tsv` 行 `10072161` 资源列为 `9820047`。
- **修复建议（交 `dlcfix`）**：将 `10072161` 顶栏资源列从 `9820047` 改为钻石 `1002` 或当期对应货币（或留空默认显示钻石）；夏日柜体底纹属复用件，视美术排期决定是否换底。

### 【新增 · P3 轻微】3. 圣夜永冬鉴藏册（`10072301`）：开盒结算弹窗标题残留「获得海域藏品」
- **现象**：开启「圣诞鉴藏宝箱·橙（`230025`）」开出 3 件圣诞藏品（牛奶饼干盘、礼物标签串、银鹿角盔）时，获得窗顶栏标题显示为通用旧词 **「获得海域藏品」**，与节日鉴藏册主题不符。
- **证据**：[04l_album_progress.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04l_album_progress.png)、[04k_album_opened.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04k_album_opened.png)。

### 【既有未进 5169 · 待 `!7930` 合入销项】4. `!7930` 尚在 Draft，DLC 5169 仍含 S1 `UIRankTemplate_New.prefab` 报错与既有待复查项
- **现象**：截至 `2026-12-22 12:15` 核查 GitLab API，T0028 修复 MR [!7930](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7930) 仍为 `opened / Draft`（[!7929](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7929) 仅 Editor 白名单已于 `10:41` 合入）。因此在 DLC `5169` 中：
  - 每次切到圣夜纪念册 S1 仍稳定打出 `Empty bundle path for asset: Assets/Res/UI/Prefab/Public/UIRankTemplate_New.prefab`（[walkthrough.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p2/logs/walkthrough.log) `L11:45:14`、`L11:53:09`）；
  - 圣夜纪念册 S1 入口仍显示写死日期 `12月23日 - 12月31日`（[03_xmas_carnival.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/03_xmas_carnival.png)）；
  - 典藏返场（`106903`）仍落位在「酒馆活动」页签栏而非「圣诞狂欢」组（[07h_tavern_rerun.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/07h_tavern_rerun.png)）。

### 【环境现象澄清 · 非缺陷】5. 圣夜永冬鉴藏册「卡包商店（节日藏品兑换）」在 Beta 330 为空
- **实查根因**：[04h_album_shop.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04h_album_shop.png) 显示「节日藏品兑换」商店无商品。核查 `Shop__ShopItemCfg.tsv` 证实全部圣诞鉴藏宝箱商品（`1603011~1604003`）绑定限时 `TimeCycle 723002`（`2026-12-08 ~ 2027-01-04`），而 Beta 330 逻辑时间已推进至 `2027-02-25`（超出限时窗口），属测试服时间差异，正式服 12-14~01-03 窗口内不受影响。

### 【已销项实证】6. 异族大富翁首进下载 25.1 秒深蓝空屏（T0023 P2）→ DLC `5169` 已解决
- **对比证据**：
  - T0023（DLC `5154`）：冷进等待 **25.1 秒**，上半屏纯深蓝空屏；
  - 本轮 T0047（DLC `5169`，含 `55a16f6f222` 分段加载）：`11:55:19.019` 打开 `UIActvMonsterMonopoly`，t=1s（[06a_monopoly_t1s.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06a_monopoly_t1s.png)）提示正在下载，**t=4s（倒计时仅过 5 秒，[06b_monopoly_t4s.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06b_monopoly_t4s.png)）即 57.6→60.1fps 完整出画**（[06c_monopoly_t8s.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06c_monopoly_t8s.png)）。

---

## 五、未覆盖项与下轮最小补测步骤

| 未覆盖项 | 未覆盖原因 | 下轮最小补测步骤 |
| --- | --- | --- |
| **`!7930` 修复项 + 本轮新增 3 项修复复查** | `!7930` 尚在 Draft 未合入 `master`；本轮新发现的 `CardShopShow` 6 vs 3 槽位报错、限时抢购 P3 顶栏钥匙 `9820047`、鉴藏册「获得海域藏品」待纳入修复 | 1. `dlcfix` 补修本轮 3 项并合入 `!7930` 到 `master`；<br>2. `dlcpush` 打新 beta Android DLC、切 beta entrance `0.10.5133` 至新 DLC、并对 Beta 330 做 `!7930` 服务端热更；<br>3. 真机老包 `0.10.5133` + 新 DLC 逐条复查销项（S1 同会话领盒/开盒即时同步、`UIRankTemplate_New` 0 报错、`CardShopShow` 0 报错、稀有卡裁边、猎雪德语 14 键、跨年日期、典藏返场迁入圣诞组）。 |
| **典藏返场 `106903` 实抽新演出与按需视频 + 限时抢购 500 钻二次确认落单** | `12:05` 点选极光驯鹿号瞬间 `pc-2010092` USB 瞬断，恢复上线后被他任务占用至限时窗口临近 | 在下一轮新 beta DLC 真机复查时：进「圣诞狂欢 → 典藏返场」选满 10 件（含史诗立绘皮）锁定实抽 1~2 次，验证新转盘演出、跳过提示、按需立绘视频与专属获得窗；在「限时抢购 3」连点 500 钻档两次验证扣钻与额外奖励 `0/10→1/10`。 |
| **德语（`de`）长文本抽查**（跨年折扣、鉴藏册、限时抢购 3、船长的酒窖、典藏返场） | 同上（USB 瞬断且排队超窗口） | 下轮真机复查末尾切换德语，依次截 5 个活动主界面与确认窗/规则窗确认无溢框截断与未翻译中文 fallback。 |
| **圣夜截击（`10072513~519` / `108205`）** | 长期阻塞：master/DLC 全缺、协议 `2703→2704` + `CenterServer` 非热更、`IsOn=0`、`!7633→dev` 冲突 | 跟车负责人于 12-23 前解 `!7633` 冲突合入 `dev`、整版停服部署测试服、置 `IsOn=1` 并开活动后，再行老包 + 新 DLC 专项真机验收。 |

---

## 六、证据文件索引

- **全流程录屏**：[walkthrough_20x9_dlc5169.mp4](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/walkthrough_20x9_dlc5169.mp4)（22m06s，H.264 576×1280，82.13 MB）
- **关键截图**（[shots/](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/)）：
  - 主城 20:9 HUD 入口全览：[01_hud_clean.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/01_hud_clean.png)
  - 跨年折扣 `103748`：[02_nydiscount_main.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/02_nydiscount_main.png) / [02b_nydiscount_claimed.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/02b_nydiscount_claimed.png) / [02c_nydiscount_rules.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/02c_nydiscount_rules.png) / [02e_nydiscount_jump.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/02e_nydiscount_jump.png)
  - 圣夜纪念册 S1（20:9）：[03_xmas_carnival.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/03_xmas_carnival.png)
  - 圣夜永冬鉴藏册 `10072301`：[04_winter_album_entry.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04_winter_album_entry.png) / [04b_album_set1.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04b_album_set1.png) / [04c_album_card_detail.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04c_album_card_detail.png) / [04f_album_dailypack.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04f_album_dailypack.png) / [04g_album_buyconfirm.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04g_album_buyconfirm.png) / [04h_album_shop.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04h_album_shop.png) / [04i_album_recycle.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04i_album_recycle.png) / [04l_album_progress.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04l_album_progress.png) / [04m_album_3of54.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/04m_album_3of54.png)
  - 限时抢购第 3 轮 `10072161`：[05_flashsale_main.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/05_flashsale_main.png) / [05b_flashsale_buy500.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/05b_flashsale_buy500.png) / [05c_flashsale_rules.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/05c_flashsale_rules.png)
  - 异族大富翁 `10072421`（DLC 5169 ≤5s 出画销项）：[06a_monopoly_t1s.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06a_monopoly_t1s.png) / [06b_monopoly_t4s.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06b_monopoly_t4s.png) / [06c_monopoly_t8s.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06c_monopoly_t8s.png) / [06d_monopoly_roll_video.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06d_monopoly_roll_video.png) / [06f_monopoly_bazaar.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/06f_monopoly_bazaar.png)
  - 典藏返场 `106903`（DLC 5169 新界面）：[07h_tavern_rerun.png](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/shots/07h_tavern_rerun.png)
- **全量日志**：[part1_boot.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p1/logs/part1_boot.log)、[part1b_boot.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p1b/logs/part1b_boot.log)、[part2_interactive.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p1b/logs/part2_interactive.log)、[walkthrough.log](file:///C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/pipeline/runs/T0047/logs/p2/logs/walkthrough.log)
