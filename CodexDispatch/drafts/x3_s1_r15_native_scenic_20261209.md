> ☠ **开工第一件事（必读）**：先通读错题本 `C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md`（8 条跨页铁律）与全量原话台账 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\集卡册×纪念卡_球星卡化_20261118\S1鉴藏册_12-01至今全量用户原话台账_20261209.md`（Q01–Q90）。

# X3 圣诞 S1「圣夜纪念册」R15 派单（Q84–Q90：原生字效/对齐 + P04 黑五整树换皮 + 传说以上 8 张全场景化 + P08 方案 A）

- **日期**：2026-12-09
- **分支确认**：`local/df-20261118`（**严禁 `git commit` / `git push` / 合并 MR / 取消 Draft**）
- **编码模式**：标准模式（禁止快速模式），严禁虚构新 UI 组件，优先整树挂接现役 prefab。
- **范围冻结**：数值、价格、至尊轨获取方式本轮不动；柳柳英雄皮肤本身重画（Q83）本轮不动，留到本版过目后再做。
- **零自评铁律**：代码注释、录屏文字、截图命名里严禁出现 `【通过】`、`验收通过`、`符合预期`、`FINAL` 等字样。

---

## 一、本轮用户原话（Q84–Q90，原样贴出，逐条100%落实，零漏改、零回归 Q01–Q82）

| 编号 | 页面 | 用户原话 | 精确落点 |
|------|------|----------|----------|
| **Q84** | P02 纪念册顶栏 | 「你这个字体和格式明显不是原生的，对齐也是，可以改一下」 | `UICollectCardHost.Festival.cs:470-482` |
| **Q85** | P03 圣夜纪念令 | 「这里为啥你的描述的位置差这么多」 | `UICollectCardHost.Festival.cs:746-751` |
| **Q86** | P04 开卡包 | 「这两处的按钮和UI可以看齐鉴藏册，但是要换圣诞的包装；然后下面这个宝箱选择字体和背板都可以按黑五的来，黑五的这个场景做的也好，直接按这套模板换皮，加个保底部分UI就行」 | `UICollectCardHost.Festival.cs:534-684` + `UICardPackFestival.prefab` |
| **Q87** | P04 / P06 / P07 道具数量字 | 「这里你是不是拼出来的，感觉这些道具数量的字体都不是原生的，但是格式比之前好多了」 | `UICollectCardHost.Festival.cs:1249-1280` (`DrawNativeOfferItem`) |
| **Q88** | P07 圣夜换装 + P10 获取来源 | 「这里最好说明白是圣诞纪念卡特惠，不上皮肤的名字；你把这些问题都再过一下，很多是多个界面都有的，搞个错题本呗」 | `UICollectCardHost.Festival.cs:1174-1176,1245-1246` + `UICollectCardHost.Obtain.cs:39` |
| **Q89** | P11 单卡详情 | 「这里为啥没有场景化，我觉得传说以上都应该做成场景化」 | `UICollectCardHost.Presentation.cs:523-673` |
| **Q90** | P08 回收商店 | 「这个地方可以再看看商店里面如果内容少的话有什么适配方式，这种太奇怪了」→ 用户拍板 **方案 A**（满高圣诞商店大横幅 + 4 条原生横排兑换条） | `UICollectCardHost.Pages.cs:925-1048` + `UICardBookDailyPack.prefab` |

---

## 二、已预装完成的 9 张 R15 美术资产（全部已目检，直接按 Resources 路径加载）

以下 9 张图在派单前已由协调器拷贝进 `C:\x3-project\client\Assets\Resources\CollectCard\`（并同步在 Unity 里完成 Refresh）：
1. `UI/Xmas/xmas_cardpack_arch_bg`（`1080×1920` RGB）：黑五 `UICardPackFestival` 拱门大厅 1:1 圣诞换皮底图（0 枫叶、0 文字、0 宝箱）。
2. `UI/Xmas/xmas_recycle_shop_banner`（`1080×680` RGB）：P08 圣诞皇家收藏兑换阁满高大横幅（左上暗调利字、右侧陈列柜+蜡封卡包+蓝雪花盒+翡翠回收徽章、底缘渐隐至 `#281810`）。
3. `Scenes/scene_2003_liuliu_lucky`（`1080×1620` RGB）：超凡 `2003`（`after_nightrose_lucky` 柳柳-极光灵鹿）无框全屏场景插画。
4. `Scenes/scene_2002_nightrose_top3`（`1080×1620` RGB）：超凡 `2002`（`after_nightrose_top3` 夜玫瑰-星穹王座）无框全屏场景插画。
5. `Scenes/scene_2001_fletcher_top20`（`1080×1620` RGB）：超凡 `2001`（`after_nightrose_top20` 弗莱彻-壁炉秘语）无框全屏场景插画。
6. `Scenes/scene_legend_fletcher`（`1080×1620` RGB）：传说弗莱彻（`p1_fletcher_legend`）无框全屏场景插画。
7. `Scenes/scene_legend_frost`（`1080×1620` RGB）：传说霜刃（`p1_frost_legend`）无框全屏场景插画。
8. `Scenes/scene_legend_hani`（`1080×1620` RGB）：传说哈尼（`p1_hani_legend`）无框全屏场景插画。
9. `Scenes/scene_legend_liuliu`（`1080×1620` RGB）：传说柳柳（`p1_liuliu_legend`）无框全屏场景插画。
*(注：传说夜玫瑰 `after_nightrose_legend` 已有现成 `scene3_rgb_full` + `scene3_depth_full` + 动态视频，保持不变；1 + 7 = **全部 5 张传说 + 3 张超凡共 8 张全场景化**！)*

---

## 三、7 项精确改动清单

### 1. [Q84] P02 纪念册顶栏标题与收集进度 — 克隆原生标题节点（严禁手拼 `FestivalText`）
- **现状问题**：`UICollectCardHost.Festival.cs:474-481` 用 `FestivalText` 硬画 `雪夜童话 · S1`（平涂金字+手写描边）和 `收集 X/15`，与系统原生 `酒馆回忆`（带暖金垂直渐变 `UIGradient`、厚实原生字重与投影、严格左对齐+垂直居中）明显违和。
- **改法**：
  - 优先从 `UIActvMainPanel` / `UICardBookDailyPack`（`Top/Title`）/ `UICardBookFestival` / `UIMemoryList` 的现役标题 `TFWText` 原件克隆标题节点（完整保留原生字体、字号、`UIGradient`、原生 `Outline`/`Shadow` 样式），只替换文本为 `L("雪夜童话 · S1", "Schneemärchen · S1")`。
  - 标题与右侧 `收集 {owned}/{SeriesTotal}` 严格水平同中线对齐（同一个容器水平垂直居中，左边距和纵坐标与现役 `UIMemoryList` / 顶栏返回区对齐），德语 `Schneemärchen · S1` + `Sammlung X/15` 绝不重叠、不裁切。
  - 同时扫查同页和全站其他顶栏标题，确认无同类手写假原生字。

### 2. [Q85] P03 圣夜纪念令顶部描述位置还原
- **现状问题**：`UICollectCardHost.Festival.cs:749` 有一行多手加上的 `desc.alignment = TextAnchor.LowerLeft;`，把 1 行描述生生压到多行文本框最底部，离倒计时空出一大截。
- **改法**：
  - 删除 `desc.alignment = TextAnchor.LowerLeft;`（如 prefab 默认非 `UpperLeft`，显式恢复为 prefab 原生 `TextAnchor.UpperLeft`，紧贴倒计时 `Time` 下方，位置与 P06 特惠礼包及原生 `UIActvBattlePassFund` 100% 一致）。
  - 不要擅自改 `txt_desc` 的 RectTransform 坐标（除非德语折行需要微调高度）；确保 ZH/DE 均清晰紧贴倒计时下方、不撞圣诞树或「一键领取」。

### 3. [Q86] P04 开卡包 — 1:1 整树挂接黑五 `UICardPackFestival.prefab` 换圣诞皮 + 加保底 UI
- **现状问题**：`DrawFestivalStage()` 目前只偷了 `UICardPackFestival.prefab` 的两个文本节点，场景、标题牌、概率按钮、宝箱槽位背板与底部按钮全都是手画的，与黑五原件（`04_UICardPackFestival.png`）差距极大。
- **改法**：
  - **整树实例化** `mFestivalStageTemplate`（`Assets/Res/UI/Prefab/CardBook/UICardPackFestival.prefab`，挂进 host 安全区、保留顶栏资源条和底栏导航不被遮挡）。
  - **1:1 圣诞换皮**：
    - 背景换成我们已目检的 **`UI/Xmas/xmas_cardpack_arch_bg`**（1:1 对齐黑五拱门大厅、暖金圣诞松枝雪花灯串，0 枫叶），隐藏黑五自带的底栏/返回键与残余秋叶挂件（若 prefab 子节点含黑五枫叶图标/秋叶装饰一并替换或隐藏）。
    - **顶部拱门区**：沿用黑五 `UICardPackFestival` 原生顶部标题字效（`开启卡包` / `Pakete öffnen`）和原生左上 `% 概率` 图标按钮风格（换圣诞红金配色或保留原生金框高对比，点击走 `OpenProbability`）。
    - **新增保底部分 UI（右上拱门安全区内）**：挂载 `StagePityPanel`（柳柳极光灵鹿小卡 + `累计积分保底必得` + `214 / 1,150 积分` + 原生进度条，点击走 `OpenStagePityPreview`），尺寸精致紧凑、不压拱门标题、不压中央宝箱、ZH/DE 零裁切。
    - **中央主展示台**：保留黑五原生光晕+宝箱主位、`PackName`（`L4 · 至尊盒`）与 `PackOwned`（`持有 ×1`，确保零 `OutlineEx` 伪影、字体字号严格按原件）+ 1 行清晰卡盒说明 + 居中的 `跳过动画` 勾选框。
    - **底部托盘与宝箱选择区**：100% 沿用黑五 `UICardPackFestival` 原生水平金线分割线 + 深色大理石托盘 + 4 档卡盒槽位（L1/L2/L3/L4）原生背板/高亮选中框/原生道具数量字（**严禁覆盖 `amountText` 样式**）+ 槽位名原生字体与选中态清晰区分。
    - **底部双主按钮**：100% 沿用黑五 `UICardPackFestival` 原生圆润胶囊双按钮（左 `开启 1 个` / 右 `开启 5 个`，圣诞红金/绿金高质感，保有 0 盒时切换单颗原生 `前往` 按钮，且保持按钮名 `OpenOne_{tier}` / `OpenFive_{tier}` / `GetBox_{tier}` 和 `StageTier_{tier}` 不变，确保测试与点击链路 100% 兼容）。
  - **顺带减债**：清掉不再需要的手画残余辅助函数，确保 `UICollectCardHost*.cs` 手画函数总数 **`<= 78`**（只降不升！）。

### 4. [Q87] 根治 P04 / P06 / P07 道具数量非原生字体（跨页错题本 #3）
- **现状问题**：`UICollectCardHost.Festival.cs:1257-1269` 的 `DrawNativeOfferItem` 强行覆写了 `item.amountText` 的 `rectTransform`、`FontStyle.Bold`、2.5px 黑 `Outline` 和 `FitTextSingleLine`，导致 P04/P06/P07 里的 `×1` / `×5` / `×300` / `×25,000` 全部变成拼装假粗体，而 BP 和 Obtain 没覆写所以是纯正原生字！
- **改法**：
  - 删除 `DrawNativeOfferItem` 中对 `item.amountText` 的 rect、color、fontStyle、Outline 和 `FitTextSingleLine` 的人工覆写！
  - 只通过 `BindFestivalItem(item, id, count, info)` 与原生 `item.SetAmountLabelText(...)`（如需千分位或 `×` 前缀，核对原生 `UIItemTemplate` / `ItemUnitView` 的格式，如 `SetAmountLabelText($"×{count:N0}")` 或原生 `SetData`，**绝不改字体/字重/描边/坐标**；如 `UIItemTemplate` 原生自带数量格式和位置，直接保持 100% 原厂 prefab 样貌，只确保 `side` 缩放到和 `UIItemTemplate` 原生比例一致，避免用 `sizeDelta` 硬压歪内部子节点——用 `localScale = Vector3.one * (side / nativeSide)` 是最保真的 X3 原生做法！）。
  - 核查 P04 槽位、P06 特惠礼包 6 档行、P07 圣夜换装 3 格奖励、P08 回收商店 4 行，确认**所有页面道具格的数量字体与 BP/原生商店 100% 统一原生**！

### 5. [Q88] P07 标题改「圣诞纪念卡特惠」（不上皮肤名）+ 清理左上「赛季限 1」杂乱小牌
- **改法**：
  - **P07 顶部卷轴标题**（`UICollectCardHost.Festival.cs:1174`）：由 `SkinOfferName()` 改为 **`L("圣诞纪念卡特惠", "Weihnachtskarten-Angebot")`**（卷轴内完整单行居中，零溢出）。
  - **P10 获取来源里的联名礼标题**（`UICollectCardHost.Obtain.cs:39`）：同步改为 **`L("圣诞纪念卡特惠", "Weihnachtskarten-Angebot")`**（保持多页一致，避免同类残留！）。
  - **保留**：点开 `UIHeroSkinPreview` 全屏皮肤预览弹窗（`Festival.cs:1337`）时，依然保留皮肤名 `SkinOfferName()`（`柳柳 · 冰宫星铃`），因为那里是英雄皮肤预览本体。
  - **清理左上「赛季限 1」黑五残留小牌**（`Festival.cs:1176, 1245-1246`）：黑五原件的 `DyeBg/DyeLabel` 原本是「染色」标签，压在冰宫柱子上显脏且文字偏暗看不清。请隐藏 `DyeBg/DyeLabel`，改把 `赛季限 1` / `Saisonlimit 1` 放到 `$49.99` 购买按钮正上方居中（严格对齐现役 `UIPackCommonPop` 的「本期限 1」原生呈现方式：清晰浅金/白字带柔和投影，零杂乱深色黑五遗留牌）。

### 6. [Q89] 传说以上（全部 5 张传说 + 3 张超凡 = 8 张）单卡详情全面场景化
- **现状问题**：`UICollectCardHost.Presentation.cs:550-566` 仅对 `card.HasDynamicVideo`（夜玫瑰传说 1 张）加载了无边框全屏场景图 `scene3_rgb_full`，其余 4 张传说卡和 3 张超凡卡在 P11 单卡详情里仍显示带边框的小卡面浮在酒馆木墙上。
- **改法**：
  - 建立 `TryGetScenicTexture(CollectCardCatalog.CardDef card)` 映射表，覆盖**全部 8 张传说 & 超凡卡**：
    - `after_nightrose_legend` → `scene3_rgb_full`（继续保留原有的 `scene3_depth_full` 2.5D 深度材质 + `动态卡面` 视频按钮）
    - `p1_fletcher_legend` → `Scenes/scene_legend_fletcher`
    - `p1_frost_legend` → `Scenes/scene_legend_frost`
    - `p1_hani_legend` → `Scenes/scene_legend_hani`
    - `p1_liuliu_legend` → `Scenes/scene_legend_liuliu`
    - `after_nightrose_top20` (2001 弗莱彻-壁炉秘语) → `Scenes/scene_2001_fletcher_top20`
    - `after_nightrose_top3` (2002 夜玫瑰-星穹王座) → `Scenes/scene_2002_nightrose_top3`
    - `after_nightrose_lucky` (2003 柳柳-极光灵鹿) → `Scenes/scene_2003_liuliu_lucky`
  - **布局分流（`DrawDetail` + `FitDetailCard`）**：
    - **场景化卡（`hasScenicArt == true`，全部 8 张传说 + 超凡）**：
      - `mDetailArt.texture = scenicTex`（整张 `1080×1620` 无框全出血场景图）；
      - 在非纯净预览态（`!mPure`）下，使用**全幅满屏场景构图**（按 `fullScale` 满宽顶齐铺满屏幕主体，底部由 `mDetailStageFeather` / `mDetailStageFloor` + `mDetailFloorShade` 平滑暗化过渡，承托 `No. 0100` / 属性 / 战力 / `分享卡片` / `前往`，让人物面部清晰处于顶栏下方、绝不出现木酒馆夹着一张小卡框的割裂感！）；
      - 切换 `纯净预览`（`mPure == true`）时隐藏顶底栏，完整展示 2:3 沉浸式无框场景大图。
    - **普通 / 稀有卡（`hasScenicArt == false`）**：
      - 保持 R14 已修好的安全区完整展示（`safeCardWidth = 720f` 居中在顶栏与底部分割线之间），确保卡框四边与签名 100% 不裁切。
  - **C01 分享海报（`Page.Share`）保持不变**：分享海报仍展示带卡框、签名、编号的实体收藏卡卡面（`CardArt`），不要把海报页改成无框图。

### 7. [Q90] P08 回收商店重构为「方案 A」：满高圣诞商店大横幅 + 4 条原生横排兑换条
- **现状问题**：`UIActvExchange.prefab` 3 列网格只放 4 个商品导致 3+1 孤卡 + 下半屏 70% 巨型空洞。
- **改法（用户已拍板方案 A）**：
  - `DrawExchange()` 改为整树挂接现役 **`mFestivalDailyTemplate`（`CardBook/UICardBookDailyPack.prefab`）** 原生横排结构（保留非节日模式兼容或统一走该结构）：
    - **顶部满高横幅（`1080×680` 等比铺满顶部约 38%）**：显示已目检的 **`UI/Xmas/xmas_recycle_shop_banner`**（底缘无缝渐隐至容器背景 `#281810`）。
    - **左上原生高位信息区**：原生标题 `L("雪夜童话 · 回收商店", "Schneemärchen · Tauschshop")` + 原生回收分余额条（Candidate C `UI/icon_points` + `回收分余额 86`）+ 清晰 1 行副标题，**右上挂接原生 `!` 按钮**（`ShopRulesInfo` → 仍开原 M08 `OpenExchangeRules`，保留用户已认可的 M08 弹窗）。
    - **下方原生金框容器（`Middle/LoopScroll`）**：严格按 4 条原生横排兑换条（复用 `UICardBookDailyPack` 原生 `Item` 行模板）铺满容器（4 行高度自动撑满容器、零孤卡、零大块空白）：
      - 左侧：100% 未覆写原厂字体的 `1.0×` 原生 `UIItemTemplate`（L1×1 / L1×5 / L2×1 / L4×1），点开仍弹原生道具详情；
      - 中间：原生行标题（`补给包 ×1` 等）+ 简洁 1 行实用说明（如 `随机获得系列卡，补齐普通/稀有` / `必得传说卡 · 附 50 积分`，配自然德语短句，单行不截断）；
      - 右侧：原生高质感兑换按钮（复用 `UIBtnPurchase/UIBtnCurrency` 结构，左侧嵌 Candidate C `UI/icon_points` + 所需分值 `10` / `50` / `40` / `80`；余额充足用原生绿/金亮态，不足用置灰+淡红字并点击弹 `UIHelper.PopTips` 中德双语提示）；按钮名保留 `Exchange_{offer.Id}`，点击走真实 `Meta.RequestExchange(offer.Id, 1)` 协议。

---

## 四、验收标准与实机产物要求（缺一不可）

1. **编译 & 单测**：
   - Unity 编译 **0 CS 错误**；
   - `Tests.CollectCard` 全套单测 **39/39 通过**（如新增场景映射单测请一起跑过）。
2. **硬指标核算（请在回报中逐项写出真实数字）**：
   - `UICollectCardHost*.cs` 手画函数数（必须 `<= 78`，只降不升）；
   - 5 个 `CardBook` 核心 prefab 状态（`UICardPackFestival` 须变为整树原生挂接）；
   - 禁用自创弹窗数 `= 0`；
   - 玩家可见 `鉴藏` 残留 `= 0`；
   - `DrawNativeOfferItem` 零 `amountText` 人工覆写确认。
3. **3080 真实联调 + 中德双语实机截图 + 干净新录屏**：
   - 产物统一落盘到 **`E:\KB_录屏过程稿_fromD\产出-数值设计\X3_12月圣诞节\集卡册×纪念卡_球星卡化_20261118\s1_xmas_r15\`**（`shots\` + 1 条完整 R15 干净录屏 `.mp4`，严禁在录屏文字中写 `【通过】` 等自评词）。
   - **必须覆盖的实机截图（ZH + DE 均需）**：
     - P01 入口、P02 纪念册（重点验 Q84 原生顶栏标题与对齐）、P03 纪念令（重点验 Q85 描述紧贴倒计时）、P04 开卡包（重点验 Q86 黑五整树圣诞换皮 + 保底 + 槽位原生字 + 按钮）、P05 开包结果、P06a/b 特惠礼包（重点验 Q87 原生道具数量字）、P07 圣夜换装（重点验 Q88 标题「圣诞纪念卡特惠」+ 清理左上牌 + Q87 原生数量字）、P08 回收商店（重点验 Q90 方案 A 横幅 + 4 行原生横排）、P09 跨服榜、P10 获取来源（重点验 Q88 同步改名）、**P11 单卡详情须至少截 5 张**：
       1. `2003` 柳柳-极光灵鹿（超凡全屏场景化）
       2. `2002` 夜玫瑰-星穹王座（超凡全屏场景化）
       3. `2001` 弗莱彻-壁炉秘语（超凡全屏场景化）
       4. 至少 1 张新传说卡（如弗莱彻传说或霜刃传说全屏场景化）
       5. 1 张普通/稀有卡（确认非传说卡仍保持完整卡框不裁切）
       - 以及 P11 纯净预览态（超凡场景化全图）、C01 典藏分享海报（确认仍保留实体卡框+分享到聊天）、M03 触发礼包、M08 回收说明。
4. **回报格式**：给出修改文件清单、硬指标数值、单测/编译结果、截图清单与录屏路径。**严禁 `git commit` / `git push`**。
