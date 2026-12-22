# 星璃老虎机 · 界面五处改造（R7，2026-11-09）

> **11-11 Codex实机归档**：[验收结论、16页截图及完整导览](Unity验收_Codex_20261111/README.md)。已确认累充入口存在；抽奖/阶段奖/每日即时领奖与防重有回包，充值/交易/结算仍另待验。共享Unity已退Play并释放，本窗24个临时缓存文件已还原，其他窗口叠加态保留。黑五全功能的三类工作拆分见[HTML总览](../../功能总览_20261111/黑五全部功能_分类与实机汇总.html)。

> **✅ 2026-11-11 03:05 已合入 dev_festival：MR !5230 → `cceb311a390`（真合并，未 squash；树 == `ead684b61d3`）。**
> - 最终版：新外壳去牌匾/两侧凸起（`_FINAL_img_Activity_slot_machine_去牌匾去凸起.png`）、删顶部进度牌匾、开启按钮回第 4 轮原位（币图标+×N 在金砖上表面）、倍数圆钮 V10（字在金币上表面，×10 不溢出）、消耗倍数在圆钮正下方、套装避让、结算改现役 UIItemReceive、103792 改名「命运轮」。纪念卡限购 99/99/5/1/3 数仓已核。
> - 实机证据：`D:\X3SlotR7g_20261111\shots`（开启按钮回原位）、`D:\X3SlotR7f_20261110\shots`（合 df 后复验）。各轮效果图在 `第4轮_UI修正_20261110\`。
> - 生效：**服务器部署 × 客户端 DLC，同次上线**（x3-mr-effect-check 11-11）；dev_festival 导表无 webhook 需手动触发。
> - 剩：互动预览按钮（等 3c 星璃互动播放器）→ 单独小 MR。
> - 共享 Unity 复验脚本 `tools/r7b_run.py`（prep / s1~s6 / s5b / shot / record / restore；`R7_OUT`、`R7_EXPORT` 换轮）；坑见 `KB\方法论\tools\X3受控整合与还原_步骤说明.md` 末尾。
>
> 以下为 11-09 当时的记录（历史）。

**（11-09 当时）离线已完成（编译 0 错、导表 exit0、GUI inspect 已过）；实机与录屏未做，等共享 Unity。还没推远端。**
11-09 起老虎机（界面 + 配置 + `feature/bf-slot-v1-df-20261105` 基座分支）由本 Claude 窗口负责，老虎机 Codex 已停手。

- WT：`C:\x3p-wt-slot-ui-v5-20261109`，分支 `feature/bf-slot-ui-v5-20261109`，基于 `cb811c2e`（!5230 头）
- 本地提交：`886255373f5` → `0788297c1bb` → `7db8766b3ae`，可快进到 `origin/feature/bf-slot-v1-df-20261105`
- **暂不推的原因**：prefab 还没在 Unity 里由 Builder 重新生成；新代码配旧 prefab，每日页会空引用。实机生成 prefab 后一起推。

## 用户要求 → 做法（按模块）

| 模块 | 用户原话 / 来源 | 做法 | 为什么这样 / 否决了什么 |
|---|---|---|---|
| 底部累计奖励格 | 「道具数量的表现方式要改一下，用福箱的 UI 来做」 | 启用 v5 底版福箱 prefab 自带的 `Root/Animation/OtherReward`：`ItemUnitView` 道具格角标 + `Num` 门槛 + `Receive`/`Red` 三态 + `Slider`（`CalculateStageFillAmount` 减半格对齐中心）；删手搭 `StageBar` | 节点本来就在 prefab 里（被 Builder 关掉了），不新画；点格子可领直接领，不可领弹奖励详情 |
| 机器顶部进度条 | 「进度那块可以用 X3 通用的进度条」+ P2 录屏第 60 秒 | 通用 `Common/ProgressBar/CommonlyBar.prefab`（TFWSlider，英雄抽卡/推币机/抽卡提示同用）嵌套实例；左币图标、中「已消耗/下一档门槛」、右 `UIItemTemplate` 下一档奖励 | 原「5,229 / 1」实为「持有/单次消耗」不是进度：持有在顶部资源栏，消耗挪到按钮 |
| 抽奖按钮 / 倍数钮 | 用户先认可三颗并排，随后改为「照 P2」 | 一个大按钮只写「币图标 + ×消耗」；右圆钮写 ×1/×5/×10，点按 1→5→10 循环，钮下「消耗倍数」；上方复用福箱原生「跳过动画」开关 `Middle/Jump`（按角色存） | 否决三颗并排（用户改口照 P2）。×5 服务端早已支持（Multipliers=1,5,10，服务端白名单校验），之前只是圆钮看不出能切 |
| 跳过动画 | P2 录屏 | 未勾：转轮至少转 1.2s 再停到服务端结果并弹结算；勾选：回包即停 | 结果始终取服务端 Ack，只改展示时机 |
| 每日任务页 | 「每日任务界面也要用之前的任务界面，不要自创」 | Builder 以现役 `Activity/UIActvTaskTemplate.prefab` 为底；行用现役 `ActvTaskTemplate` 节点；老虎机 `SlotDailyTaskRow` 绑同名节点接每日协议；「前往」→ `UIHelper.OpenActivityPanel` 回老虎机页签 | 不改共用 `ActvTaskTemplate.cs`（十余面板在用，且固定读 ActvTask 子活动、固定 ReceiveActivityReward） |
| BP 额外页「等级 771」 | Codex 验收交接遗留 | **纯配置**：`BattlePassScore` 3792 的 `Desc`（任务计量单位描述）填 `TXT_SlotMachine_BPUnit`「已消耗」 | 直接模式（ScoreMode=1）顶部本来就显示真实积分；空 Desc 才回落「等级」。同表 9203 钓鱼 BP 也是这么配的 |

新增 UI 词条（16 语，AI 标注）：`TXT_SlotMachine_BetLabel` 消耗倍数 · `Text_SlotMachine_DailyCollect` 转出「{0}」图案 {1} 次 · `TXT_SlotMachine_BPUnit` 已消耗。

## 证据

- GUI SOP：`gui-evidence.json`（inspect 已过；finish 待实机）· `inspection.json`（`tools/export_inspection.py` 从 prefab 实际导出 14 节点）
- 编译：`build/GameMainLogic_compile.log`（`x3_frozen_rsp_compile.py`，0 错）· `build/Builder_compile.log`（csc 单独编 Builder，0 错）
- 导表：`build/ExportTable.log`（官方 export_tables 全量 exit0，0 错误；357 条警告均为 proto「import 未使用」通用告警）

## 下一步（实机）

共享主仓 `C:\x3-project` 在 `local/bf-df11-merge-20261027@01f37379`，比老虎机分支旧，没有 v5 代码与协议。按 Codex 11-09 做法用 `KB\方法论\tools\x3_controlled_integration.py`：snapshot → plan → 协议门禁 → apply（需 owner）→ Unity 编译 → 菜单 Tools/Activity/Build Slot Machine → 服务端/客户端灌配置 → GM 开活动加币 → 连续录屏（主界面 → ×1/×5/×10 各抽一次 → 跳过动画 → 累计领取 → 每日页 → BP 额外页）→ restore 逐字节还原 → 推分支。待 leader 登记 owner、确认主仓 156 条在途状态归属。

## 实机断点（11-09 傍晚，受控集成进行中）

- leader 已登记共享 Unity owner=`claude-384c8d7b (linkang-ed)`（半天）；主仓 328 条在途（-uall）只保护不动。
- 受控集成目录 `D:\X3SlotR7Controlled_20261109`：`baseline.json`（HEAD 01f37379，2164 原像在 `original\`）、`plan.json`（目标 = 本地分支 `feature/bf-slot-ui-v5-20261109@7db8766b3ae`，1803 可合并 / 45 未决）。**主仓尚未写入。**
- leader 裁决（11-09）：① `gift.proto`/`gift.cs`/`VersionControl.cs` 实机期取目标版（2669）再官方 ProtogenCli 重生成，录完还原在途原字节 ② `start_local_center.bat`/`start_local_server.bat` 保留在途版不动 ③ 7 个干净合并的在途文件叠加、录完还原 ④ LFS 只读 fetch（已做，43 个）；ProtoGen 统一用本地导表产物 `D:\X3Export\slot-df-20261105\ui_r7_attempt1\official_export\ProtoGen`。
- 本机服：Center 65 / Game 3080 / Map 3081（cwd = 各自 bin，命令行见进程）。
- 剩余顺序：处理 45 未决写入 staged → `x3_protocol_union_preflight.py` 出 gate（field 15 coupon→bargain 按 leader 裁决记录）→ 停 3080/3081（Center 65 共用，先问）→ apply → ProtogenCli → 服务端 Hotfix 重编 → 四份 ProtoGen 喂导表产物（`x3_protogen_feed_check.py --feed`，备份在 %TEMP%\x3_protogen_bak）→ 起服 → Unity 编译 + 菜单 Tools/Activity/Build Slot Machine → GM 开 103791/505/BP/累充 + 加币 → 录屏 → **restore**（`x3_controlled_integration.py restore` + ProtoGen 备份回拷 + 服务端原 bin）→ 在途回到 328 → owner 交回 leader → 推分支。
- **中途断了怎么办**：只要主仓还没 apply（看 `D:\X3SlotR7Controlled_20261109\applied.json` 不存在），什么都不用还原；已 apply 则先跑 `restore` 再说。

## 断点（11-09 19:00，让 Unity 给多倍券录屏）
- 第 2 轮实机已截图：`D:\X3SlotR7Controlled_20261109\shots\r7b\01_main.png`、`02_daily.png`。每日页数据已出（原因是 SlotDailyTaskRow 缺了 `()` 和 `(GameObject)` 两个构造函数，LoopScrollHelper.Create 要用）；传说/至尊切换已移到套装卡上方（AdvanceTab (233,-60)、SetEntry/BtnPlayCG y=-175）；SetFrame 深色底板已加；BgDim 调到 0.8；描述已缩短；规则 RuleTips 379212（16 语）已建。
- 主仓已逐字节还原（porcelain -z 与快照一致，在途 328 条，HEAD 01f37379），Unity 已交回 leader。还原时的 index 字节断言用 `D:\X3SlotR7Controlled_20261109\restore_semantic_index.py` 改成语义断言。
- WT 里还没实机验证的离线改动：活动名「星辰命运轮」（界面标题、ActvName、规则标题，16 语）；103792/103793 的 ActvImg 从万圣节弹珠底图改成 slot_bg_celeste。
- 背景 A/B 待用户选：`老虎机美术_20261105\背景素化_AB\`。
- 下一轮要做：底部累计条和福箱并排对比，样式补齐；顶部进度条和 CommonlyBar 现役样式对比；录屏时隐藏 GM 按钮；查清 UIQuarantineDialog 是谁弹出的、什么条件弹，并做到能稳定关掉；然后录全流程 → 还原 → 推 `feature/bf-slot-v1-df-20261105`。
- 等 leader 拍板：子活动和排行榜名称要不要跟着改；5 个子活动借用的万圣节弹珠图标要不要开美需。
- 11-09 晚：用户定背景 B1，已替换同路径同 GUID 的图（WT c004a57af98）；子活动改名 + 图标换成黑五/星璃现成图（WT 934de15caaf）。下一轮实机注意：B1 本身已经压暗，再叠一层 BgDim 0.8 可能太黑，实机看一眼再定要不要把 BgDim 调回 0.5 左右。

## 第 3 轮 runbook（11-09 晚，leader：今晚收尾；Unity 顺序 多倍券 → 我 → eb）
脚本 `tools/r7b_run.py`，输出目录 `D:\X3SlotR7b_20261109`。按顺序跑，每段可单独重跑：
1. `prep`：先断言主仓在途 == 328（多倍券没还原干净就停，报 leader）→ 快照 → plan（目标=本地分支 feature/bf-slot-ui-v5-20261109）→ 按 leader 11-09 裁决用 `resolve_r7_overlay.py` 处理未决冲突（R7_OUT 环境变量指过去）→ 备份客户端 ProtoGen、三服 bin、**server\Resource\Hotfix**（上一轮漏备这个）。
2. `apply`：确认编辑器空闲 → apply（owner 校验）→ 停服 → 重编三个 Hotfix → 用导表产物 ui_r7_attempt4 喂四份 ProtoGen，并核对一致 → 起服（逐个等 Server Start Success）→ Unity 刷新编译（0 错才继续）→ 进 Play → 等登录 → GM：Center 开 103791，Game 开 103794/103795，给 32448 加 300 币，打印 5 个活动 → quiet。
3. `shot`：主页、每日、BP、规则四张整屏截图，并读出当前暗化层 alpha。觉得太黑就 `python r7b_run.py dim 0.5` 当场调了看。定下来以后，录屏仍用 prefab 原值；要改 prefab 得退 Play、改 Builder、重新生成，先确认时间够不够。
4. `record`：跑 `record_r7.py` 第 3 轮版。流程：主界面 → ×1/×5/×10 各抽一次（记前后余额）→ 跳过动画 → 领累计第 1 档 → 每日页 → BP 额外页 → 「!」规则。每次切页都 quiet。
5. `restore`：退出 Play → 三类漂移归位：①叠加文件被改 → 写回 staged after ②在途文件被 Unity 改 → 写回 original ③原本干净的跟踪文件被改 → 写回 HEAD（其他未知路径直接停）→ 停服 → ProtoGen、bin、Resource Hotfix 镜像回原样 → 受控 restore（index 用语义断言）→ 独立复核（基线 0 处不一致、叠加文件全部回到 before、porcelain 字节一致、HEAD 不变）→ 起服 → Unity 编译。
**气泡是怎么来的**：主仓在途的「雾落检疫」小游戏，台词气泡 UIQuarantineDialog 挂在常驻 Overlying 层，没有 OnHidden，会残留（它代码注释里自己写了）。压法是 `UI.UIQuarantineDialog.Dismiss(true)` 加 `UI.WndMgr.Hide<UIQuarantineGameHud/UIGMButton>(true)`；不行就退回到直接把对应 GameObject 设为不激活。

## 部署交接（11-11 用户定，随第 6 轮跟进 MR 提交）
- **代币/勋章回收只挂主活动 103791**：`ActvOnline.ItemRecycle` 只留 103791 = `3791001,2100|3791002,82062012|3791003,2100`；103792 每日、103794 BP、103795 累充的 ItemRecycle 已清空（用户原话「只保留本体回收」）。为什么：四个 AO 都是 TC0、各自独立 iGame 单，任何子 AO 先关就会在老虎机还能转时把全背包币/勋章收走。
- **兑换店 103793 必须和主活动 103791 同时关**（同 SID / 时区 / 同一结束秒）：勋章是兑换店货币、由 103791 回收；兑换店晚关 = 店开着币没了，早关 = 勋章被回收前没处花。103792 / 103794 / 103795 也按同窗提单（iGame提单总表 第 313/315/325 行）。
- 排名奖励已照福箱 67021~28（铭牌叠加 + 3h 加速，去信物），段位 1/2/3/4-5/6-10/11-20/21-50/51-100；铭牌文案 82043~48「XX（铭牌）」含黑五福箱三件。
- 未核留交接：2500 分入榜门槛约多少美元（审查子代理粗估 ~$500，未独立验证）；`RankCfg.MailMaxRankNum` 只控制排名邮件里附带的榜单快照条数，不影响发奖（老虎机 100 / 福箱 3）。
- 本地服叠加态的临时操作，还原时撤：`!gm @32448 GMRemoveServerActivityByCfgId 106911`（11-11 为用户看星璃皮开的预购）。

## ⏸ 断点交接（11-11 17:50，用户 18:00 关机；明早从这里接）
**现在的状态（不要动，叠加态保留）**
- 共享主仓 `C:\x3-project` = 受控整合叠加态（基线 328 条 / porcelain-z hash 前缀 fcc922a1f492f9d6 / HEAD 01f37379e9e / 分支 local/bf-df11-merge-20261027）。Unity **已退出 Play**（编辑态），三服（Center 65 / Game 3080 / Map 3081）照常跑，测试号 uid 32448。
- WT `D:\X3Worktrees\slot-ui-v5-20261111` 分支 feature/bf-slot-ui-v5-20261109：本轮全部改动已**本地 commit 017c468d3ca（未推送）**，工作区干净。
- 叠加清单 = `D:\X3SlotR7i_20261111\applied.json`（受控整合）+ `post_apply_edits.txt`（叠加后手工同步的明细，逐条带时间）。其中 11-11 新增：
  - 第 6 轮代码/布局/prefab 同步进主仓（UISlotMachine*.cs、ActivityMeta*.cs、SlotMachineGuiLayout.json、5 个 SlotMachine prefab）——都在 applied，restore 写回。
  - i18n 16 份 bytes + AllTableDataMd5 i18n 行喂进 client + 三 bin ProtoGen（restore 整目录 /MIR 回原）。
  - GM 开预购 106911（实例 7706826292399702016）给用户看星璃皮。
  - **星璃传说两条新视频：只做了一半，主仓已写入、Unity 尚未导入/未编译、ProtoGen 未喂**：entrance_sbs.mp4 已被 1f hero_v3a 覆盖；新增 `celeste_skin03_slot_sbs.mp4` + `.meta`（guid 7754080f5a394ce6bb8a3877c6b26533，**不在基线**）；Display_Video / Path_Video / Editor tableResInfo 追加 `DK_video_celeste_skin03_slot_sbs`。原件备份 `D:\X3SlotR7i_20261111\legend_video_overlay\`。DK_LegendVideo→slot_sbs 的导表产物在 WT `gdconfig/temp_dev/ProtoGen/ActvSlotMachine.bytes`（WT tsv 已改回原值，未提交）。

**还原步骤（全部看完、提交推送之后）**
1. GM 撤预购：`!gm @32448 GMRemoveServerActivityByCfgId 106911`（看回显 server / forwarded，必要时 GMForceRemoveServerActivity 7706826292399702016）。
2. Unity 退 Play → 手动删 `client/Assets/Res/Video/VideoRes/HeroSkin/celeste_skin03_slot_sbs.mp4` 及 `.meta`（不在基线，controlled restore 不管它）。
3. `R7_OUT=D:/X3SlotR7i_20261111 python tools/r7b_run.py restore`（Atlas staging 目录自删、P9 图集被改写就重跑；末尾 index 断言是已知假信号看独立复核行）。
4. 复核：328 条、porcelain-z hash 前缀 fcc922a1f492f9d6、HEAD/分支不变；`df_deleted_124_清单.tsv` 的 124 个文件已回。
5. 释放共享 Unity owner 登记，交下一个窗口。

**明早待办（顺序）**
1. 接两条视频（看 C 盘 ≥2G）：喂 `ActvSlotMachine.bytes` + md5 行进四份 ProtoGen → Unity Refresh 导入视频 → 编译 0 错 → 进 Play 登录 → 停老虎机「传说」页签。
2. 截图发 7f + 1f：老虎机传说 vs 至尊同位置；英雄页 104403（待机帧 + 施法最亮帧，看实心/压不压名字栏）；英雄页 104405。
3. 排名奖励页实机截图（第 1 名 7 件、4-5 / 6-10 段）；英文截图（概率页、每日页、排名页，看超框）。
4. 最终连续录屏（spin、×1/×5/×10、三同、阶段领取、概率页）。
5. 提交推送：以 origin/dev_festival 最新为底重做合并（**保留 101047.ItemRecycle=1242,2100**，合完单独核这一行）→ 推 → 开跟进 MR 到 dev_festival。视频/新 DK 是否进 MR 等用户点头（点头则按 x3-dk-register 正式落库）。
6. 还原（上节）；收 GUI SOP 第 6 轮证据；交付材料给 leader。
- 未决：!5416 叠加（eb 黑金鉴赏证/集卡册跳转）等老虎机收口；其它 31 个黑五活动开不开等用户。

## 主仓叠加态还原口径（11-11 晚 linkang-ad 实查，还原主仓时按这个核）

> 实查时间 11-11 19:30~19:40，只读，逐文件 sha256 对 `D:\X3SlotR7i_20261111\applied.json` 与 `baseline.json`。**19:41 之后主仓的变化不在这份实查里**（Codex 01a1ca6b 20:34 又喂过 ProtoGen：`ActvSlotMachine.bytes`、`AllTableDataMd5.txt` 时间戳 20:34），还原前请重新对一遍。

**还原目标**：分支 `local/bf-df11-merge-20261027`、HEAD `01f37379e9e` 不变；`git status --porcelain -uall` = 328 条，porcelain-z sha256 前缀 `fcc922a1f492f9d6`。

**为什么不能按「124 个文件」核**：124 只是 leader 7f 特批的 df 清理删除那一类。叠加清单一共 3146 条，其中删除项 978 条（另外 854 条是目标分支本来就没有的文件）。叠加态下 `git status --short` 是 2427 条（-uall 3527 条），其中删除 962 条。

**要回基线的东西，分五类**

| 类别 | 数量 | 内容 | 怎么回 |
|---|---|---|---|
| 叠加清单 | 3146 条 | `applied.json`：target-only 2970、特批删除 124、三方合并 48、协议取目标版 3、msgid 并集 1 | `R7_OUT=D:/X3SlotR7i_20261111 python tools/r7b_run.py restore`，原像在 `original\`、特批删除的原件在 `df_deleted_backup\` |
| 清单内、但内容已不是叠加后字节 | 18 条 | 5 个老虎机 .cs + `SlotMachineGuiLayout.json` + 5 个 SlotMachine prefab（第 6 轮同步）；`Display_Video.asset` / `Path_Video.asset` / `tableResInfo.txt` / `celeste_skin03_entrance_sbs.mp4`（星璃视频半成品）；**3 个 Unity 自动改的**：`AtlasItmeIcons_P9.spriteatlas`、`Common_WhiteImg_Add.png.meta`、`GradientWhiteLeft.png.meta` | restore 按 before 写回即可；restore 若因「当前字节 ≠ after」拒写，先确认是这 18 条再放行 |
| 清单里应删、但文件又出现了 | 16 条 | 全是文件夹 .meta：`AcTemp.meta` 及其下 12 级目录 meta、`Res/Common.meta`、`AVProVideo.meta`、`TextureCompression/Python/__pycache__.meta`（Unity 自动重新生成） | 基线里它们是存在的，restore 从原像放回；注意别被当成「未知新文件」拦下 |
| 不在清单里、但被改过的在途受保护文件 | 67 个 | 66 个客户端 `Res/Config/ProtoGen/` 导表产物（喂表所致）+ `Scripts/CSSharedHotfix/Common/Protos/gift.cs`（11:52 取目标分支版本，`post_apply_edits.txt` 有记） | ProtoGen 整目录镜像回 `client_protogen_original\`（三服 bin 的 ProtoGen、`server\Resource\Hotfix` 同理回 `server_bin_original\` / `resource_hotfix_original\`）；gift.cs 回基线原字节 |
| 不在基线的新文件 | 2 个起 | `client/Assets/Res/Video/VideoRes/HeroSkin/celeste_skin03_slot_sbs.mp4` + `.meta`（guid 7754080f5a394ce6bb8a3877c6b26533）；以及 Unity 为它生成的任何附属文件 | restore 不管它，Unity 退 Play 后手动删。用户点头要这条视频的话，走 `x3-dk-register` 在 WT 正式落库，不从主仓捞 |

**还原后独立复核**（不信脚本自报）：① 328 条且 porcelain-z sha 前缀对上 ② `baseline.json` 的 3529 个文件逐个 sha 一致（实查时除上面几类外 0 差异）③ HEAD / 分支不变、暂存区为空 ④ GM 撤预购 106911（机器 17:58 重启过，实例是否还在先查再撤）。

**当时的环境事实**：机器 11-11 17:58:52 重启，上面「断点交接」写的「三服照常跑、Unity 编辑态」已失效；19:41:20 linkang-ad 重开了 Unity（pid 16548，唯一实例），之后老虎机线交给 Codex 01a1ca6b。WT 第 6 轮提交 `017c468d3ca` 已推到远端 `feature/bf-slot-ui-v5-20261109` 做备份（没开 MR）；`origin/dev_festival` 已到 `3c85f25acd8`（预购第三档老虎机币 Reward 98503660 ×75→×150），提 MR 前以它为底真合，合完单核 98503660 没被盖回 ×75、101047.ItemRecycle=1242,2100。
