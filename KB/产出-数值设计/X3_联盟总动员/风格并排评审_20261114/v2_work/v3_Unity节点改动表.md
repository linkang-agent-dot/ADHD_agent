# 远航赛效果图 v3：Unity 真组件出图 · 节点改动表（拿到共享 Unity 后批量执行）

受众关心：Unity 里具体改哪些节点、换成什么、要占多久、怎么还原。
节点数据全部来自 prefab 实测：`inspect_*.txt`，工具 `x3_prefab_rect_dump.py` / `unity_prefab_sprites.py`，读的是 client `local/df-20261114`。

## 0. 做法与还原
- 改之前把要动的 prefab 复制到 `D:\X3_v3_backup\`，并记下 SHA256。只用 UnityMCP 批量改，不保存 Assets 以外的东西。截完图把文件逐字节拷回，再比对 SHA256，交还原回执。不提交，不推分支。
- 取图分两档：
  - **静态档**：Prefab Mode 或 Edit 场景实例化，Game 视图 1080×1920 截图。底栏和 5 入口没有数据依赖，静态档就够。
  - **运行档**：Play 模式 + 本地服 + GM 开远航赛活动，截任务页真实数据。登船条件要求「公会成员 ≥15」，本地造数据成本高，见 §4。

## 1. 底栏（UIActvGuildRegatta Root/TabBar，6 页签）
现状结构：TabBar 拉伸贴底，高 177；Tab_Race/Task/Reward/Rank/Fleet/Merit 各 144×159，x 偏移为 -268/-121/26/172/319/466，y 距底 79；每格有 Img(109) / Img_On / Img_Off / Txt(26 号)；BtnBack 114×104，左中锚 x71。

IPO 原结构（BottomPublicTabList 与 UIIPOTabPage.TabTemplate 实测）：
- 根节点高 207；Bk 用 img_cm_bg_2，高 140。
- Return 150×150，位置 (85,72)，内含 Img 184×136。
- Scroll View 横向滚动；TabTemplate 270×120（BottomPublicTabList 默认 mid1 为 260×106）。
- Normal / Press 各一张切角牌：fenye2 为未选，fenye 为选中，整格拉伸。
- txt 32 号，左右各内缩 30，Press 偏 y-10、Normal 偏 y-14。
- 另有 Icon 60（模板里有，IPO 实际为空图）、Red 50×50 挂在右上 (-27,-37)、Cd 140×46 在牌上方 y42、Lock 40 在右上。

| 方案 | 怎么改 | 交互变化 |
|---|---|---|
| **B1 照 IPO 原结构** | 隐藏 TabBar 和 Img_TabBarBack，就地实例化 `Common/PanelNew/BottomPublicTabList.prefab`，生成 6 个 270×120 的 TabTemplate：纯文字 32 号，没有图标，红点挂在原位。6×270=1620，超过一屏可视宽度（1080−185），所以横向可滑，一屏约 3.3 格。 | **有变化**：从一屏 6 格变成横滑，后 3 个要滑出来。图上标注。 |
| **B2 保留图标 + IPO 牌比例** | 牌宽 ≥220 时，6 格同样放不下一行，**必须**二选一：B2a 横滑（同 B1，但牌左侧保留 60 号小图标）；B2b 两行 3×2（TabBar 加高到约 260，页面内容区会被压掉约 83px）。 | B2a 横滑；B2b 改布局高度 |
| **B3 照活动中心公共页签**（补充） | 实机里「酒馆活动」底部那条就是 X3 现役的「图标+文字、可横滑」活动页签，远航赛本身也是活动，结构上最贴近。改法是把它的 prefab 当底栏换上去。prefab 名称拿到 Unity 后用 Hierarchy 实查（静态 grep 还没定位到）。 | 横滑 |

结论：IPO 牌的比例下 6 个页签**一屏放不下**。B1/B2a/B3 都是横滑，B2b 是两行；三种都会改交互或布局，需要用户在图上选。上一轮 v2 为了不改交互压窄到 144，用户已经否了。

## 2. 主页 5 入口（Root/TopNav_Task/Reward/Rank/Fleet/Merit）
现状：每个 191×132，锚顶居中，y=-461；内含 Img 109（y+16）、Img_LabelBg 173×41（y-45，img_regatta_pill_bg）、Txt 164×41（25 号，FitNavLabel 动态缩字号）。

| 节点 | v3 改法 |
|---|---|
| Img_LabelBg | Image.sprite 换成 `HighQualitySprite/Common_frame_blackBg`（Sliced），尺寸不变 |
| Txt | 颜色改 (1,0.945,0.725)，加 Outline（深棕 0.2,0.12,0.05，距离 1.5）；字体沿用原 TMP/Text 字体资产 |
| Img（图标） | 不动 |
| 备选 | 整块照 IPO「兑换商店 / 免费领取」入口样式：图标 + 底部压一条深色文字底（IPO UIIPOMain 左上那两个入口）。拿到 Unity 后在 Hierarchy 查到具体节点名再挂。 |

## 3. 任务页（UIActvGuildRegattaBoard）
| 节点（实测尺寸） | 现 sprite | v3 |
|---|---|---|
| Root/Img_BoardBg（拉伸，高 -180） | img_regatta_board_bg（绳索边） | `Sprite/AllianceIPO/Background6`（Sliced） |
| Root/bg | MechaMain/img_siren_jail_bg | 不动 |
| Img_PersonalHeader / Img_UnionHeader（875×68） | img_regatta_section_header | `Common_WhiteImg_Gradient21`（黑色，a≈0.8），文字前加 `Common_WhiteImg_TitleDecoration2` |
| Img_PersonalRefreshBg 278×50 / Img_UnionRefreshBg 342×50 / Img_ChanceBg 415×64 / Img_TimeBg 255×48 / Img_ChipP 178×48 | img_regatta_pill_bg | `HighQualitySprite/Common_frame_blackBg`（Sliced） |
| BtnBuy 55×55 | img_regatta_plus_btn | `Common_Button_GraphicBg` + 子图 `Common_WhiteImg_Add` |
| SelectedPanel 898×250 | img_regatta_detail_panel | `Common/Shared/img_cm_bg_ditu5`（Sliced），或 Background6 |
| BtnAction / BtnSub 100×100 | img_cm_anniu_gold / fenye1 | 套 ButtonYellowBig 的 `img_ck_anniu_shilian_1` / ButtonBlueBig 的 `img_bm_anniu_jianding_1`（Sliced，尺寸不变） |
| Img_Caption 253×45 / Img_Q1~3 / Head / Img_TakerRank / Img_Done | 原件 | 不动（品质色、状态信息都保留） |
| Img_ScrollFade | img_regatta_scroll_fade | 不动 |

## 4. 整页标杆（D 项）
每页先在 X3 现役找一个同类整页：任务页对应活动任务列表页（UIActvTaskTemplate 系），排行对应 ActvRank / UIRankTemplate，奖励对应 UIRankAwardTemplate，船队通行证对应 UIActvBattlePass。这些都在 `原生化排查_20261114/all-prefab-audit.json` 已扫过的 prefab 里。整页三栏：现状｜重做｜标杆。整页标杆截图用 MuMu 拍（不占 Unity）。

## 5. Unity 占用时长（估）
| 段 | 内容 | 时长 |
|---|---|---|
| 准备 | 备份并记 SHA；UnityMCP 连上，确认工程分支 | 10 分钟 |
| 静态档 | 底栏 B1/B2a/B2b/B3 和 5 入口：批量改、Game 视图截图，每方案 1 张 | 40～60 分钟 |
| 运行档 | 起本地服、GM 开远航赛、造公会 15 人和任务数据，截任务页（可接/进行中/他人占用/不可再接/完成 + 详情面板） | 1.5～2.5 小时（主要卡在造数据） |
| 还原 | 逐字节拷回，比对 SHA，出回执 | 10 分钟 |

建议先占 **约 1 小时**做静态档，出底栏 4 方案 + 5 入口。任务页先用 Prefab Mode 截静态版（格子是模板默认态），等用户选定底栏方案后再决定要不要占运行档。
