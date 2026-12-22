> ☠ **开工第一件事（必读）**：先通读错题本 `C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md`（15 条跨页铁律）与全量原话台账 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\集卡册×纪念卡_球星卡化_20261118\S1鉴藏册_12-01至今全量用户原话台账_20261209.md`（Q01–Q99）。

# X3 圣诞 S1「圣夜纪念册」R16 派单（柳柳新皮肤入包 + 4 条强动效视频 + 触发礼包独立活动页签 + 每日首登/HUD 入口 + P11 原生底栏包装与分色 + 去刷新 + 新积分 ICON + 2 处德语收尾）

- **日期**：2026-12-10
- **分支确认**：`local/df-20261118`（**严禁 `git commit` / `git push` / 合并 MR / 取消 Draft**）
- **编码模式**：标准模式（禁止快速模式），严禁虚构新 UI 组件，优先整树/原件复用现役 Prefab 与 Sprite。
- **范围冻结**：数值、价格、至尊轨获取方式不动；P03 每日礼/升级键、P06 一键全购、P07 染色/价值角标继续保持未开放（已在 Demo 顶部记录待复核）。
- **零自评铁律**：任何代码注释、截图、录屏、文档严禁出现 `【通过】`、`验收通过`、`终版`、`0 缺陷`、`FINAL` 等字样。

---

## 一、已预装完成的 8 件 R16 新美术 & 视频资产（全部已逐件目检，直接按路径加载）

以下 8 件资产在派单前已由协调器写入工程并核验规格：

### A. 柳柳圣诞新皮肤正式 3 件套（Q83 · 锚定官方 `Role_F_14.png` 深红丝绒鎏金高开衩礼服 + 狐毛领大披风）
1. `client\Assets\Resources\CollectCard\UI\Xmas\skin_liuliu_icebell_full.png`（`1024×1536` **RGBA 真透明底全身立绘**，人物占画高 90%，`alpha_min=0` 零白边零方块底）→ 用于 **M02 `Role/UIHeroSkinPreview.prefab`**（`Hero/RoleImg`）！
2. `client\Assets\Resources\CollectCard\UI\Xmas\xmas_skinpack_unified_scene.png`（`1080×1920` RGB 无缝一体化大殿全身场景图）→ 用于 **P07 圣夜换装（圣诞纪念卡特惠）**！
3. `client\Assets\Resources\CollectCard\UI\Xmas\skin_liuliu_icebell_avatar.png`（`512×512` RGB 高清半身头像）→ 用于 **P07 左下圆形头像**、**P10 获取途径礼包图标**、**底栏页签图标**！

### B. 集卡积分新 ICON（Q96）
4. `client\Assets\Resources\CollectCard\UI\icon_score.png`（`256×256` RGBA 真透明底暖金星冠徽章，与绿色循环 `icon_points.png` 同画风、色相完全区隔）→ 替代卡通紫缎带 `img_cm_icon_integral.png`！

### C. 4 条强动效无缝循环动态卡面视频（Q94 · 均 5s 无音轨 H.264 `yuv420p` `+faststart`）
5. `client\Assets\StreamingAssets\CollectCard\dyn_2003_liuliu_lucky.mp4`（超凡 `2003` 柳柳-极光灵鹿，`720×1080`）
6. `client\Assets\StreamingAssets\CollectCard\dyn_2002_nightrose_top3.mp4`（超凡 `2002` 夜玫瑰-星穹王座，`1080×1620`）
7. `client\Assets\StreamingAssets\CollectCard\dyn_2001_fletcher_top20.mp4`（超凡 `2001` 弗莱彻-壁炉秘语，`720×1080`）
8. `client\Assets\StreamingAssets\CollectCard\nightrose_dyn.mp4`（传说 `1013` 夜玫瑰加强版，已原地替换旧弱动效视频，`720×1080`）

---

## 二、本轮 9 项精确需求清单（Q83, Q91, Q92, Q94, Q95, Q96, Q97, Q98, Q99 + 盲审三轮 2 处德语收尾）

### 1. [Q83] 柳柳新皮肤正式入包（P07 + M02 `UIHeroSkinPreview` + P10）
- **贴图导入规范**：确保 `skin_liuliu_icebell_full.png`（Sprite/RGBA32、`alphaIsTransparency: 1`、`nPOTScale: 0`、`enableMipMap: 0`）、`xmas_skinpack_unified_scene.png`、`skin_liuliu_icebell_avatar.png` 导入设置无压缩糊化、无黑边白边。
- **M02 `UIHeroSkinPreview`**（`UICollectCardHost.Festival.cs` `ShowNativeSkinPreview()`）：
  - `Hero/RoleImg` 显示新 **真透明底** `skin_liuliu_icebell_full`（`preserveAspect = true`），纯黑全屏背景 + 人物完整居中大比例站定（对齐原件 `10_UIHeroSkinPreview.png` 视觉占比，不再出现方形贴图硬边！）；
  - 保留中/德统一名称 `柳柳-冰宫星铃` / `Liuliu – Eispalast-Glocken` 与德语标题 `Skin-Vorschau`。
- **P07 圣夜换装（圣诞纪念卡特惠）**：
  - 全屏无缝显示新 `xmas_skinpack_unified_scene.png`（检查王冠与倒计时距离，确认不压冠不压字）；左下圆形头像与 P10 图标同步刷成新红金柳柳头像 `skin_liuliu_icebell_avatar.png`。

### 2. [Q91] 触发礼包双入口闭环：触发瞬间弹窗 + 有效期内独立活动页签
- **用户原话**：「触发礼包，您还需要看看其他的触发是怎么做的，我们触发的时候应该要有一个独立的活动页签，里面就是礼包的UI，这块要做」「触发的时候应该是以弹窗形式」
- **实现要求**：
  1. **触发瞬间保持原生弹窗自动弹出**：保留现有的 `WndMgr.Show<UIPackCommonPop>` 自动弹出逻辑，并扩展为在活动内任意页（不仅限 `Page.BoxShop`，如在纪念册/兑换后达成条件回到活动内）若 `mPendingTriggerPrompt > 0` 均可正常弹出原生 `UIPackCommonPop` 弹窗。
  2. **有效期内动态挂出独立活动页签（`Page.FestivalTrigger`）**：
     - 当 `Meta` 存在任意一个**处于 24h 有效期内且尚未购完**的触发礼包（`IsTriggerAvailable(stage) && OfferBuyCount(stage) == 0`）时，在底部活动页签栏 `FestivalTabs` 中**动态插入一个独立页签**（例如排在「特惠礼包」之前或紧邻「特惠礼包」：`L("限时特惠", "Zeitangebot")`，配清晰圣诞礼盒图标与醒目红点/倒计时感），**未触发或全部领完/过期时该页签自动隐藏**！
     - 点击该独立页签后，在活动主内容安全区内**整树嵌入挂载原生 `Package/UIPackCommonPop.prefab` 的视觉主体**（隐藏弹窗外层黑幕 `Mask` 和右上关窗叉 `Return`，保留完整的原生金色拱顶、标题、24h 实时倒计时、主奖励 `MainItem`、加赠道具格、限购文案、购买按钮；若同时激活多档触发礼包，直接复用 `UIPackCommonPop` 原生顶/侧 `PackTab` 切档，不手画新框！）；
     - 购买成功后自动关闭触发弹窗、同步刷新状态，若已无剩余有效触发礼包，则自动切回 `Page.FestivalOffers` / `Page.BoxShop` 并收起该独立页签！
  3. **实机必验**：截取中/德双语的「① 触发瞬间自动弹出 `UIPackCommonPop` 弹窗」「② 关窗后底栏出现独立触发礼包页签并点进该页签的原生 UI 界面」「③ 购买完成后该独立页签自动收起」三态实机图！

### 3. [Q92] 删掉 P09 跨服收集榜右上角多余「刷新 / Aktualisieren」按钮
- **用户原话**：「这个刷新应该是没有这个按钮的」
- **修改**：删除 `UICollectCardHost.Pages.cs:115` 的 `ReloadRank` 按钮（`L("刷新", "Aktualisieren")`），保持切入跨服收集榜自动拉最新榜单，严格对齐现役 `UIWorldTrendRank`。

### 4. [Q94] 全部 3 张超凡特卡 + 夜玫瑰传说接入强动效无缝循环动态卡面视频
- **用户原话**：「特卡之前的那个动态可以做的再明显一些」「特卡的视频直接出，可做强点动态，就这个权益现在没问题的」
- **修改**：
  - 检查 `CollectCardCatalog`（服务端/共享配置或客户端 `CardDef`）及 `UICollectCardHost.Presentation.cs`：让 **`2003`（`dyn_2003_liuliu_lucky`）**、**`2002`（`dyn_2002_nightrose_top3`）**、**`2001`（`dyn_2001_fletcher_top20`）** 以及 **`1013`（`nightrose_dyn`）** 共 **4 张卡全部启用动态卡面视频**（`HasDynamicVideo = true` / 映射各自对应的 `StreamingAssets/CollectCard/<key>.mp4`）！
  - 在 P11 单卡详情打开这 4 张卡时：
    - 显示「动态卡面 / Animiert」切换按钮（或支持无缝开启循环播放 `VideoPlayer.isLooping = true`）；
    - 视频画面完整 2:3 铺合在场景卡舞台上（与静态全屏场景图 1:1 对齐，不拉伸、不黑屏、点击「动态卡面 / 静态卡面」切换丝滑，录屏与截图中必须实机播到 2003 & 2002 动态视频画面！）；
    - 注意：`1013` 继续保留原有 `scene3_depth_full` 2.5D 深度视差材质，`2001/2002/2003` 静态态展示无框 `1080×1620` 场景图、点开「动态卡面」无缝播放强动效循环视频！

### 5. [Q95] P01 圣夜纪念册曝光弹窗：活动开启后每天首次登录自动弹出 + 主城 HUD 入口
- **用户原话**：「这个肯定是做成活动开启后每天首次登录弹出，后续进入在 HUD 里面」
- **修改**：
  - 调研并严格对齐 X3 现役「活动每日首登弹窗 + 主城 HUD 入口」的官方实现方式（例如 `LoginPopupMgr` / `UIMainView` / `UIActvCardBookFestivalEntry` / `PlayerPrefs` 按账号+活动+UTC/自然日记录当天已弹出）；
  - 实现**活动开启期间每天首次进入主城自动弹出 P01 圣夜纪念册曝光弹窗**（同账号同一自然日二次进主城不再重复弹，避免打扰；同时兼容 3080 实机可触发验真）；
  - 实现**主城 HUD 入口图标**（复用现役主城活动 HUD 挂点/样式，配圣诞纪念册图标与清晰入口名「圣夜纪念册」，点击直接打开活动界面），并截取主城 HUD 入口 + 自动首登弹窗的实机截图！

### 6. [Q96] 替换「集卡积分」ICON 为新出的暖金星冠徽章 `UI/icon_score`
- **用户原话**：「这个积分 ICON 不对」
- **修改**：
  - `UICollectCardHost.cs` 中不再用旧卡通紫缎带 `Assets/Res/UI/Spirits/Rank/img_cm_icon_integral.png` 作为 `mRankScoreIcon`，改为加载新预装的 **`UI/icon_score`**（`client\Assets\Resources\CollectCard\UI\icon_score.png`，设置 Sprite/RGBA32 无 mipmap）；
  - 确保 **P05 开包结果底部积分条**、**P09 跨服收集榜积分列/领奖台**、以及所有出现「集卡积分」图标的地方全部统一使用新暖金星冠徽章 `icon_score`，彻底与绿色循环「回收分」`icon_points` 区分且画风 100% 同源！

### 7. [Q97 + Q98 + Q99] P11 单卡详情底栏彻底按现役 `UIMemoryCardDetail` 原生 UI 包装 + 紧贴卡图下缘分割线不遮图 + 底部按钮主次分色
- **用户原话**：
  - Q97：「这两个按钮肯定不可能是一样的颜色，找个模板复用一下呢」
  - Q98：「这些地方做点UI包装下，目前太粗糙了，可以找找其他界面的参考」
  - Q99：「然后尽量在卡图最下面做分割线，不要遮挡图片」
- **精确实现（直接对标系统现役「新酒馆」单卡详情 `21b_UIMemoryCardDetail_orig.png` 所属 Prefab 的现成 Sprite/结构！）**：
  1. **严禁遮挡卡图（Q99）**：
     - 将全屏场景卡图主体视觉安全区上提/紧凑，底部信息坞整体收紧高度，**第一条装饰分割线紧贴卡图最下缘起画**（约 `y >= 1340` 以下，绝不往上漫延遮挡柳柳双脚/裙摆、夜玫瑰高跟鞋/水晶雪橇、或普通卡底框！）。
  2. **原生 UI 底栏包装（Q98）**：
     - 彻底撤掉现在浮在黑底上的裸字 + 单根细褐线 `InfoRule`；
     - 在 `client/Assets/Res/UI/` 中直接取现役纪念卡详情（`UIMemoryCardDetail` / `UIMemoryDetail`）的**带四角金卷花暗棕底框 + 深色半透金边圆角胶囊框 + 双细金分隔线深木属性带 + 原生战力图标**来承托：
       - 上行紧凑金边圆角胶囊条：左侧暖金粗体编号（`No. 0025` / 德语 `Nr. 0025` / 特卡 `No. 001 · 1 OF 1`）+ 右侧紧凑收录信息（`全服第 25 张 · 2026.12.09`）；
       - 中行双细金分隔线深木属性带：左侧配原生战力小图标显示 `战力 4,500`，右侧高亮清晰显示 `所有水手攻击（固定） +1.5%`；
       - 全套信息严格收拢在紧凑精致的底栏框体里，质感对齐 `21b_UIMemoryCardDetail_orig.png`，零裸字漂浮感！
  3. **底部按钮主次分色（Q97）**：
     - 直接复用现役胶囊/原生双色按钮贴图（如 `mResultPrimary` 金黄 + `mResultSecondary` 蔚蓝 + `mNativeOfferButtonGreen` 翠绿，或 `21b_UIMemoryCardDetail_orig.png` 同套带两侧金菱角饰的蓝/金/绿按钮）：
       - **2 键态**（`分享卡片` + `前往`）：左键次操作用**蓝色或暖金色**（`分享卡片`），右键主操作用**绿色**（`前往`），**绝对禁止两颗同色绿按钮并排**！
       - **3 键态**（`动态卡面` + `分享卡片` + `前往`）：三键分明主次（如 `动态卡面` 金色 + `分享卡片` 蓝色 + `前往` 绿色），中/德单行清晰留足内边距！

### 8. [盲审三轮余留 2 处 1 行德语细节顺手清 0]
1. `UICollectCardHost.Presentation.cs:621`：德语编号改用 `CollectCardUGUI.Serial(card.Id, record.serialNo).Replace("No.", "Nr.")`，确保德语 `de_11_2002_star_throne.png` 完整保留 `Nr. 001 · 1 OF 1` 后缀与位数（不再丢失 `· 1 OF 1`）。
2. `UICollectCardHost.Obtain.cs:137`：德语 `Recyclingpunkte` 改为 `Recycling-Punkte`（与全站其余 5 处 100% 统一）。

---

## 三、编译、单测、硬指标与 3080 实机交付要求

1. **编译 & 单测**：Unity **0 CS 错误**，`Tests.CollectCard` 全套通过（如改动共享 Catalog 请确保服务端+客户端单测均绿）。
2. **硬指标**：
   - `UICollectCardHost*.cs` 手画函数数保持 **`<= 74`**（只降不升）；
   - 禁用自创弹窗 `0`；旧包装词（`鉴藏 / 深度榜 / 舰长 / Kapitän / 航海代币`）`0`；`amountText` 人工覆写 `0`。
3. **3080 中德双语实机截图 + 连续录屏**：
   - 统一落盘到 **`E:\KB_录屏过程稿_fromD\产出-数值设计\X3_12月圣诞节\集卡册×纪念卡_球星卡化_20261118\s1_xmas_r16\`**（`shots\` + 唯一顶层干净录屏 `S1_圣诞包装与通用UI_R16实机记录_20261210.mp4`，严禁任何自评词）。
   - **必含新增/重点实机截图（中/德双语）**：
     - P01 每日首登自动弹出弹窗 + 主城 HUD 圣诞纪念册入口图（Q95）
     - P07 新柳柳深红丝绒鎏金圣诞场景图（可购 + 已领灰态）& M02 真透明底全身立绘预览图（Q83）
     - M03 触发瞬间自动弹出 `UIPackCommonPop` + **独立触发礼包活动页签（点开内嵌原生礼包 UI）** + 购买后页签自动收起图（Q91）
     - P09 跨服收集榜（确认已无「刷新 / Aktualisieren」按钮，新暖金积分 ICON 生效，Q92 + Q96）
     - P05 开包结果（确认新暖金星冠积分 ICON `icon_score` 生效，Q96）
     - P11 单卡详情（`2003`、`2002`、`1023`、`1013`、`1011` + **`2003` & `2002` 动态卡面视频实机播放帧**，重点验 Q94 动态视频播放 + Q97 按钮主次分色 + Q98 原生底栏包装 + Q99 分割线紧贴卡图下缘不遮图 + `de_11_2002` `Nr. 001 · 1 OF 1`）
     - 其余主页面与弹窗（P02/P03/P04/P06/P08/P10/M01/M04–M10/C01）全量回归中德截图，确保零回归！
4. **保持锁归属**：三锁归协调器 `agy-s1-r16`，子任务不代释放；**严禁 `git commit` / `git push` / 合并 MR**。
