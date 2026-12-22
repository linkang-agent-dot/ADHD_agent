# 远航赛原生化落地：prefab 改动清单 + Unity 占用

定稿以 v4.4 / v4.5 效果图为准（`../远航赛优化效果图_v4.5.html`）。
- 分支：`feature/regatta-native-ui-df-20261116`，基于 origin/dev_festival bed35a8253e。
- worktree：`D:\X3Worktrees\regatta-native-ui-df-20261116`，sparse 检出，只含远航赛 prefab 和脚本。
- 节点清单出自 `regatta_sprite_nodes.txt`，是 df tip 实扫结果。

## 改动口径
- 只换 sprite、Image.color、文字颜色/字号、RectTransform 尺寸。复用现役切图的 GUID，不复制资源。
- 节点路径、绑定、交互都不动。
- **保留不动**：
  - 页面背景 img_regatta_board_bg / sea_plain。
  - 数据图：段位章、横幅、军衔章、船、帆、宝箱、任务图标 ti_*、功勋币。
  - 光效、排名页领奖台。

## 逐个 prefab（12 个）

| prefab | 改 | 主要节点 → 换成 |
|---|---|---|
| UIActvGuildRegatta（主页+底栏） | ✅ | TopNav_* 的 Img_LabelBg（pill_bg）去底，文字改白字深描边。倒计时 Img_TimerBg（pill_bg）→ Common_frame_blackBg，加时钟。**底栏 TabBar**：tabbar_bg → img_cm_bg_2；Tab_*/Img_On、Img_Off → Ledger fenye / fenye2；尺寸 144 → 250×96。⚠ 横滑见下文。 |
| UIActvGuildRegattaBoard（任务） | ✅ | 5 个 pill_bg → Common_frame_blackBg。section_header ×2 → img_cm_bg_biaoti3。detail_panel → img_cm_bg_ditu5。plus_btn → 原生加号钮。tile_caption、品质框 q1~3 保留。 |
| UIActvGuildRegattaRank（排名） | ✅ | pill_bg ×2 → blackBg。第 4 名起的行和本人条 → img_ledger_bg_taizhangliebiao / taizhangliebiao2（行模板）。领奖台 podium_*、rank_badge 不动。 |
| UIActvGuildRegattaReward（奖励） | ✅ | row_panel → taizhangliebiao。pill_bg → blackBg。行名次章 → img_cm_rank_icon_1st/2ed/3th + rankbg。 |
| UIActvGuildRegattaFleet（船队 BP） | ✅⚠ | detail_panel / row_panel → 原生件。bp_cell_free / voyage / captain → ui_battlepass_bg_*。等级条 → UIActvBattlePassScore 那套（img_Activity_yjrq_rule + woodenstake_jdt_1）。表头铜银金船 img_Activity_icon_integral_1/2/3 + 锁 img_remember_icon_lock。⚠ **列顺序改为 等级→免费→远航→船长、去掉「当前功勋」胶囊**属于布局调整，要先读格子生成代码确认改 prefab 就够，不够就要动 .cs。 |
| UIActvGuildRegattaMerit（功勋） | ✅ | detail_panel → taizhangliebiao2。row_panel ×5 → taizhangliebiao。stage_track → img_TXDS_pd_5 / pd_1。军衔章不动。 |
| UIActvGuildRegattaLeague（段位介绍） | ✅ | detail_panel → img_cm_bg_tanchu + img_cm_biaoti + 原生关闭钮。row_panel ×5 → taizhangliebiao。pill_bg ×6 → blackBg。 |
| UIActvGuildRegattaRankReward（名次奖励） | ✅ | detail_panel → tanchu。pill_bg ×12 → blackBg / fenye1、fenye2 页签。row_panel → taizhangliebiao。bp_cell_free → 原生道具底。 |
| UIActvGuildRegattaMeritUp（军衔晋升） | ✅ | Img_TitleBg：shop_title（**带南瓜灯**）→ Vip/img_VIP_bg_4，尺寸 684×236 → 1080×110。标题字改黄、字号 80。底带用 Img_Glow 下层现有 Mask 着黑色，或新增 1 个 Image；新增节点要先确认。 |
| UIActvGuildRegattaSeasonMerit（本期功勋） | ✅ | Img_Panel：board_bg → img_cm_bg_tanchu。section_header ×2 → biaoti3。Card / Row1~3：row_panel → taizhangliebiao2 / taizhangliebiao。pill_bg ×4 → blackBg / ditu5（RoleTag 由代码着色，照常生效）。rank_badge_1~3 → img_cm_rank_icon_*。BtnClose：img_cm_anniu_guize → img_cm_zhizuo_guanbianniu，Txt_Close 隐藏。 |
| UIActvGuildRegattaPassShop（通行证购买） | ❌ | 用户定：保持现状。 |
| UIActvGuildRegattaJoin（登船票） | ⏸ | 票面插画保留，只换按钮要不要做，待用户定。默认不动。 |

## ⚠ 要用户/leader 拍板
1. **底栏 B2 横滑**：代码写死了 `Root/TabBar/Tab_*` 路径。
   - 出现在 UIActvGuildRegatta.cs 的 FitNavLabels、SelectTab、ENDED_HIDE、Img_MeritTab，以及 Auto_ 生成代码。
   - 要横滑就得在 TabBar 和 Tab_* 中间插 Viewport/Content，路径会变，必须同步改 .cs，否则底栏点击、选中态、展示期隐藏全部失效。
   - 选项 A：改 .cs 路径。UI 脚本在热更程序集里，应该仍只发 DLC，提 MR 前再用工具核。
   - 选项 B：不横滑，6 牌一屏放下，牌宽约 150，等于用户否过的 v2 压窄版。
2. 船队 BP 页「列重排」可能要动代码，先读完代码再报。

## 离线能先做到哪（不占 Unity）
1. 用 `x3_prefab_yaml_edit.py` 直接改 YAML：换 sprite GUID、Image Type/九宫格、颜色、尺寸，12 个里 10 个。改完每个都跑 `check()`。
2. 每个 prefab 出「改前 / 改后」sprite 节点 diff 表。门禁跑 x3-repo-displaykey、ATLAS-01：引用的原生切图都在现有图集里，不新增资源。
3. 编译：只改 prefab 不涉及 .cs，编译不受影响。选 B2-A 才有 .cs 改动，那时跑离线 csc 全量编译。
4. 提 df **Draft MR**。描述写：纯客户端 DLC；本期 iGame 15461 11-18 结束，随下一期上线。

## 需要共享 Unity（预计）
| 段 | 内容 | 时长 |
|---|---|---|
| 准备 | 共享 client 临时切到本分支内容，记 SHA，确认没人在用 | 10 分钟 |
| 静态档 | 10 个 prefab 进 Prefab Mode，Game 视图 1080×1920 各截一张，对照 v4.x 出并排图和差异清单 | 45～60 分钟 |
| 运行档 | 本地服 + GM 开远航赛，截主页、底栏、任务、排名、奖励、船队、功勋实机页。军衔晋升、本期功勋靠 GM 触发，或沿用静态档 | 1.5～2 小时 |
| 还原 | 逐字节拷回，比对 SHA | 10 分钟 |

建议先排 **约 1 小时静态档**。运行档等静态档过了再排。

## 11-16 状态
- 第一次提交 a590d0efc20 + 自查补齐 37e2605ffa2 → df **Draft !5672**。离线 csc 全量 0 错；生效：服务器不动 × 客户端 DLC。
- 共享主仓（C:\x3-project）里这 15 个文件和 df tip 逐字节一致，overlay 只会带进本 MR 的改动。

## 拿到 Unity 后 1 小时 runbook
1. 先确认没人在用 Unity / 本地服。然后 `python unity_kit.py backup`，记 SHA 基线到 `D:\X3_v5_backup\sha_baseline.json`。
2. `python unity_kit.py overlay`，然后在 Unity 里 Refresh，看 Console 0 错。
3. UnityMCP execute_code 跑 `render_prefabs.cs.txt`，10 张图输出到 `D:\X3_v5_shots\`。
4. 底栏横滑：进 Prefab Mode 实拖一次，或在 Play 下拖；确认拖得动、点页签能切换。
5. `python build_sbs.py` 生成 `shots_sbs\*.png`，看图后写 `差异清单.md`，只报量到的差异。
6. `python unity_kit.py restore`，拿到逐字节一致的回执。

## 和定稿的已知差异（自查后仍未做，等 Unity 看图定）
1. 任务格：Img_Q1~3 是整格的品质底图，由代码按品质切显隐。定稿把格底改成 taizhangliebiao4、品质色只留在图标方块上，要先看实机里 Q 图的形态再改，否则会盖掉品质。
2. 任务页「+」钮用的是 BP 原生 img_dtc_btn_+，定稿画的是 黑胶囊 + GraphicBg + WhiteImg_Add。
3. 排名行：原生 UIRankTemplate 没有改（不能改共享模板），要看实际外观是否已和定稿一致。
4. 名次奖励 1~3 名的缎带奖章、本期功勋鸣谢行的缎带都没加：要新增节点，名次奖励还要改代码。
5. 军衔晋升没加黑色底带：Mask 本身已是 0.97 的近黑。
6. 主页倒计时胶囊没加时钟图标：要新增节点。
7. 船队等级条左端用功勋币，不用「!」圆钮（原生里「!」是规则按钮，可点），也没写「N級」。等级数显示在等级列表头的徽章上。
8. 选中的页签没有上抬 6px。

## 11-17 Unity 静态档结果
- 04:25～04:50 借共享 Unity（18 交来，交给 19）。backup → overlay → Refresh 0 错 → 离屏渲染 10 张 → 并排 → 当场修 3 处 → 提交 5932eb698c9 → restore（15/15 基线）→ 重编译 0 错。
- 差异清单见 `差异清单.md`，并排图在 `shots_sbs\`。
- ☠ 渲染坑：远航赛 prefab 根节点 localScale=0（窗口打开动画从 0 起），ScreenSpaceCamera 在 Edit 模式也不布局。要用 WorldSpace 画布 + 根节点缩放置 1 + 全部置 UI 层才出图（render_prefabs.cs.txt 已更新）。

## 11-17 leader 验收拍板 → 已在 WT 落地（f4642247546，离线 csc 7627 源 0 错，305 警告与之前持平；!5672 回 Draft 等运行档）
- 「船队阶段标签全是配色升级」：不是 BUG。prefab 默认文本是 4 份复制；运行时 `UIActvGuildRegattaFleet.cs:171` 按 `TXT_GuildRegatta_ShipStage{1..4}` 写入，df Text 表 = 配色升级/船体升级/船体进阶/特效升级。运行档要实拍确认。
- B：Img_MeritCoin 改名 Btn_Rule，换 img_Activity_yjrq_rule 72×72（公會集結令 btn_Score 同款），点击走 `UIHelper.ShowActivityRuleInfo(Data.CfgId)`（同主页右上「!」）。新增 Txt_Lv，文案 `Text_building_attribute_info_1`={0}级（公會集結令同键），值 = 已达档数（同表头徽章）。填充从 x=140 起，宽度由代码按进度算（右端内缩 18）。
- E：现役 img_cm_rankbg_icon_1st/2ed/3th + img_cm_rank_icon_*，照 UIActvGuildList Ranks/RankN 结构。
  - 本期功勋：Row1~3 各加 Img_RankBand 182×122 贴行左，奖章挪到 -343。
  - 名次奖励：行模板加 Rank1~3（231×155，内含 Icon 120×135，默认关）；FillRow 对单名次 1~3 开对应缎带、关名次字底。
- G：现役先例 = IPO 底栏 TabTemplate 的 Press 态，底板不动、Icon +16、txt +4（牌高 120）。本牌高 96，且 TabScroll 有 RectMask2D，所以选中时 Img +6、Txt +3（LiftTab，基准 Y 首次缓存）。
- A 接受；C 不做；D 保持原生 BP 加号；F/H 留运行档。

## 运行档 runbook（Unity 第 5 棒：19 → e3 → fd → 钓鱼 Codex 01a1e214）
0. e3 交回后：确认 Play 状态、本地三服（65/3080/3081）、当前登录号，问清是否有人在用；`git status` + sha256 对基线。
1. `python unity_kit.py backup`（重记基线）→ `overlay` → Refresh+编译 → Console 0 错 → 反射确认 LiftTab 已加载。
2. 本地服开远航赛：`GMDeployAsArkByCfgId <df 远航赛 cfg> <分钟> <sid>`，时长单位是分钟。`drv.py info/join`，造积分、通行证档位、任务、排名数据（复用 `进界面弹窗_20261104\drv.py`、`rank_write.py`）。
3. 连续录屏（rec_df.py 套路，每步前 clear_push 清礼包弹窗）：
   - 主页：真拖底栏左右滑，依次点 6 个页签，看选中上抬和自动滚入视口。
   - 任务：任务格 Q 底，看可接、进行中、完成态。
   - 排名：行模板。
   - 奖励：行。
   - 船队：阶段名 4 个、等级条「!」点开规则、N 级、填充。
   - 功勋。
   - 段位介绍。
   - 名次奖励：1~3 缎带，4+ 字底，联赛页签选中态。
   - 军衔晋升：叠在主页上的黑色底带（F）。
   - 本期功勋：缎带。
4. 抽帧对定稿出并排 → 差异清单 → GUI SOP finish（targets 指纹 + 每页 runtime checks 四项）。
5. restore 回执逐字节一致 → 重编译 0 错 → 交钓鱼 Codex 01a1e214 + 报 leader。
