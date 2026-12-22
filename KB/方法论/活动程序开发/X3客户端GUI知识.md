---
tags: [kind/方法论, domain/前端, proj/X3, year/2026-06]
---

# X3 客户端 GUI 知识

> X3 客户端 UI 的可复用做法与控件模式集合。技术栈 = **纯 UGUI + prefab + 代码生成绑定**（无 UI Toolkit / FairyGUI；X2 试过 UI Builder 没落地，别引入）。
> 配套：新增一个完整活动界面的链路（4 件套 / 路由分流 / 暗坑）见 memory `reference_x3_client_new_ui_workflow`；本文专收**控件级模式**。

---

> 所有 GUI 实现/修复先走 [通用开发与验收SOP](../GUI开发与验收SOP.md)，本文继续作为 X3 控件模式真源；不要从单个控件技巧直接跳过布局排查和整页验收。

> 节日资源预载、旧包和减包审查见 [X3 客户端预载与包体复审](X3客户端预载与包体复审.md)，包含双目标分支预检命令和圣夜号失败用例。

## 控件模式库

### 仅测试号录屏清场：Hidden 引导也可能挡射线（2026-11-25）

- 小额转盘R7新QA实证：`UIGuide.IsActive=false`不保证残留根/箭头不参与显示与射线；Hub进出后逻辑Hidden根可重新激活，Poco明确报`occluded_by:UIGuide:content/GuideArrow/GuideEvent`。只在入场前`SetActive(false)`一次不能保证正式入口后的画面。
- **仅获授权的新QA录屏准备**：先完成新手/升级领奖与自动弹窗清场，再预热Hub进出；调用现役`UI.UIGuide.CloseGuide(true)`复位箭头、文字、目标排序和边缘光，而非只藏根。需要临时防残留时只能清逻辑Hidden根，不能隐藏正常引导/支付或活动窗口；回调finally卸载、退出Play并恢复原偏好/场景。不要把QA清场当生产引导BUG已经修复。
- `UIGuideMgr.SkipAllGuide()`还会调用NPC对话关闭；已销毁/清空Data的旧对话可能抛NRE。按真实关闭按钮清完队列后核可点控件与无箭头截图，不靠焦点名推断最上层（Floats/首充独立Canvas也可挡住Window）。不要反复对同一被遮挡按钮盲点。
- 当前可复用入口：[R7实机与还原](C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/小额随机转盘_开发_20261124/R7_实机录屏与还原_20261125.md)。六图和连续片为FINAL；R7过程脚本硬编码QA/实例，下一轮须新授权、新QA并现查API，不能直接重放交易。


### 复用卡片模板：组件存在还须核点击引用（2026-11-20）

- 鉴赏家手册的 `Slot/Card` 复用 `Common/Item/MiniGameCard.prefab`。同节点虽有启用的 `EventTriggerListener`，`MiniGameCardItem.TriggerListener` 仍可能为空；其 `Start()` 只在字段非空时注册详情回调，不能靠组件存在判“已绑点击”。
- **实机推翻旧OnLoad修法**：模板本身也作为首格使用，其`Start()`可能早于窗口`OnLoad()`；现场9格字段均非空，但首模板Click listeners=0、8克隆各1。只补字段/只查非空/编译0错都不能证明回调已注册。优先在手册自身嵌套prefab预先绑定引用，避免扩大到共享prefab；初始化与原生点击都须逐格验，禁止Refresh时反复AddListener。旧3行方案不得复用。
- 最终实测：手册自身prefab预绑定17行，普通9格、黑金首格、切章/切回均通过，9个回调各1；旧OnLoad3行已撤。master后续!5944、df!5941，Unity现场已还原。精确源SHA、55.53秒连续MP4与边界见[手册卡位点击修复](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/README.md)。

### 网页原型品质色：先取功能自己的映射，再核真实底图（2026-11-12）

- 不按通用RPG印象改色。钓鱼f6的FishingGameQualityArt明确普通/稀有/史诗/传奇对应Bg_CM_Item2/3/4/5，标签色#91CFFF/#E5B2FF/#FFE5A3/#FFC7ED；本功能是蓝/紫/金/粉，不套绿蓝紫金。深底/halo可为网页可读性派生，但要区分现役真源与辅助色。
- 仅在用户授权范围内共用色表：可驱动DOM、Canvas标题/混合渔获列表、离线原子卡框；混合十连按每条鱼自己的品质着框。金币奖励框、NEW、选中态不等于鱼品质，不能无差别染色。本案23:32明确限定“钓到后的结果弹窗”，故图鉴/纪录/目标等全页改色已撤回，不能把方法建议扩成额外改动授权。
- 浅色品质字不直接压浅色原子卡面。结算鱼名保留中性深字与原羊皮纸；理论“标签色/深底”对比不证明实际卡面，需另取字形覆盖处真实底图像素，说明编码/旋转/抗锯齿阶段，并目视最终手机截图。本案先被Claude指出浅字浅底P1，修后32鱼实际底条最低4.819:1，仍如实说明余量有限。
- 当前可接管例：[仅结果弹窗品质色](C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/result-quality-only/仅结果品质色_交付.md)，色表、制作、恢复证明、四档独立前后对照和Claude报告均由此进入。原quality-colors全页方案是已撤回历史。

### HTML 皮肤比选：图集列数、等比预览与语种切换（2026-11-06）

- 等宽图集的源图从三列变四列时，预览 img 宽必须同步从 300% 改为 400%，列偏移仍以视窗宽计 0/-100%/-200%/-300%。容器裁溢出；仅验证图片加载和选中索引会漏掉人物压窄、相邻列露出，补验源图横纵缩放系数相同并目视每个候选。母图可保留废弃列，主预览与图库只暴露当前有效索引。
- 自动语种按传入玩家语言→已保存手动偏好→浏览器语言→英文；项目大写 ZH 与通用浏览器小写 zh 的含义分开处理。稳定选项 ID 与显示文案解耦，换语言不清选择、不翻译玩家原话。
- 当前可接管示例：`KB/产出-交互原型/Tap4fun_皮肤社区调研_20261106/README.md`；X3 游戏素材背景/按钮、十语种与图集预览均已在独立网页验收，不代表 Unity 功能上线。

### ☠ 按钮文字 Editor 正常、iOS/Mac 包里整行消失 = 固定字号 + 垂直截断（2026-09-24 养成手册「购买」实证）

- 现象：包里按钮是空的，Editor 正常；多语言 key 在、text 也在，但真机上 `cachedTextGenerator.lineCount=0`、`vertexCount=0`，一个字都没画。
- 根因：prefab 字体是内置 Arial，Editor 里跑出来是 LegacyRuntime；包里运行时换成了 **AlibabaPuHuiTi**，行高更大（60 号字：Editor 行高 67，包里 82.8）。框高 69.6 + `m_VerticalOverflow: 0`（截断）+ BestFit 关闭 ⇒ 一行都放不下，整行被截掉。
- 修法：该 Text 改 `m_VerticalOverflow: 1`（溢出，居中对齐时上下对称），或者开 BestFit / 把框加高到 ≥ 字号×1.4。案例 `UIActvLogin.prefab` 的 `Top/choice/txt `（注意节点名末尾带空格）。
- 判据：真机上用 feval 读 `preferredHeight` 和 `rect.height`，前者大于后者 + Truncate ⇒ 就是这个问题（见 memory `reference_x3_feval_device_probe`）。别拿 Editor 的数判断，两边字体不一样。
- 新拼的按钮默认别用「固定大字号 + 贴字高的框 + 垂直截断」。

### 海妖特殊检查：入口、独立扫描页与程序化图框（2026-09-01 提亚马特实证）

- 皮肤页只放入口：克隆同组“剧情”按钮以继承尺寸、字体和文本排版，特殊检查放在“行军预览”下一格；图标换为单独的探测仪徽章，标签继续使用现有 `TFWText + LC Key`，不要把图标和文字烤在一张图里。
- 未拥有皮肤仍显示入口，但叠锁 UI；点击后只弹遮罩 + 结果视频 3 秒帧预览 + 解锁提示。拥有后才打开独立扫描界面，避免把扫描状态塞进皮肤详情页生命周期。
- 独立页复用检疫玩法现役探测仪、按住滑动引导和拖拽状态；业务层只配置扫描前人类图、扫描后海妖图、结果视频、点位坐标。找齐全部点位后先关扫描 UI，再播全屏视频。
- 角色图框不要再接位图花框：以角色图真实 RectTransform 为基准外扩约 `8px`，程序化画双层青蓝细线，并用短线节点做四角装饰；框与背景壳分层，框必须完整包住图片。
- 换皮骨/皮：骨=`入口/锁态/遮罩/探测仪/4点扫描/完成播片`；皮=`扫描前图/扫描后图/3秒预览图/视频/点位`。客户端接管文件见仓内 `client/AIDocs/tiamat-special-inspect/README.md`。

### 1. 可滑动 + 居中的列表（奖励 / 道具列表）

**场景**：一列奖励/道具，数量不定——多了要能滑动看，少了要居中不靠边。
**反面教材**：把整列 `localScale` 死缩硬塞进框（静态、多了挤、少了靠左堆）——❌ 别这么做。
**专业做法**（2026-06-15 莫琪 GUI 做世界杯竞猜界面 `UIActvWorldCupGuess` 验证）= **三件套**：

| 件 | 挂在哪 | 关键设置 | 作用 |
|----|--------|----------|------|
| **① 滑动** | `RewardList` 节点挂 `ScrollRect` | `m_Horizontal:1` `m_Vertical:0`（只横滑锁竖滑）；`m_MovementType:1`(Elastic 弹性回弹) + Elasticity 0.1 / Inertia 1 / DecelerationRate 0.135（手感）；连 `m_Viewport` + `m_Content` | 物品多能滑 |
| **② 居中** | `Content` 节点挂 `GridLayoutGroup` | **`m_ChildAlignment: 4`（=MiddleCenter，命门！）** 物品没填满时整体居中不靠左；配 `m_CellSize`(如 180×180) / `m_Spacing`(如 12×4) / `m_Constraint:1`(FixedColumnCount) + `m_ConstraintCount` 控行列 | 物品少则居中 |
| **③ 内容自适应** | `Content` 节点同时挂 `ContentSizeFitter` | `m_HorizontalFit: 2`(PreferredSize) | 内容宽度随物品数自动撑开，**ScrollRect 才知道能滑多远**（漏了=滑不动/滑过头） |

**节点层级**：`RewardList(ScrollRect)` → `Viewport(Mask/RectMask2D 裁溢出)` → `Content(GridLayoutGroup + ContentSizeFitter)` → 各物品格。
**多列**：左右两列（`ColumnL` / `ColumnR`）各自独立一套同样结构。

**一句话心法**：**滑动容器(ScrollRect) + 居中布局(GridLayout MiddleCenter) + 内容自适应(ContentSizeFitter)，永远别用缩放硬塞。**

**枚举速查**（手编 prefab YAML 时对照）：
- `ChildAlignment`(TextAnchor)：0 UpperLeft / 1 UpperCenter / 2 UpperRight / 3 MiddleLeft / **4 MiddleCenter** / 5 MiddleRight / 6 LowerLeft …
- `Constraint`(GridLayoutGroup)：0 Flexible / 1 FixedColumnCount / 2 FixedRowCount
- `MovementType`(ScrollRect)：0 Unrestricted / 1 Elastic / 2 Clamped
- `ContentSizeFitter.Fit`：0 Unconstrained / 1 MinSize / 2 PreferredSize

---

### 2. 从 prefab 反查真实 sprite → 纯真素材还原界面模板（零AI拼装·2026-06-18 养成手册案）
要"还原某个现有界面的真实模板"做交互原型/效果图（保真=prefab本身、且每块=独立真实组件，天然好拆）：
1. **抽 GUID**：`grep -oE "m_Sprite: \{fileID: [0-9]+, guid: [a-f0-9]{32}" <prefab> | grep -oE "[a-f0-9]{32}" | sort -u`
2. **GUID→PNG 反查**：扫 `Assets/` 下 .meta 文件头部 `guid:`，命中即 `路径[:-5]`（py: os.walk + 读前400字节正则 `guid:\s*([a-f0-9]{32})`）。
3. **拷进原型同目录 `_assets/`**（素材化自包含，零绝对路径），HTML 用 `background:url(./_assets/x.png) center/100% 100%` 拼，9-patch 框用 `100% 100%` 拉伸。
4. **截图自检**：`chrome --headless --disable-gpu --screenshot="<绝对路径>" --window-size=W,H --hide-scrollbars file:///<url编码路径>`（⚠️ 截图输出必须**绝对路径**否则"拒绝访问"；中文路径要 URL 编码）。
> 命名线索：sprite 名常带活动语义（养成手册=`*_nourish*`，nourish=养成）；一套活动美术通常同前缀邻近放（Activity/ 下 nourish/_1/_2/_3 = 主视觉/锁格/解锁格/大面板）。新页签等原界面没有的件，复用同风格真实件(如金按钮 `img_cm_anniu1_gold`)拼，或去带该控件的 prefab(BP/Tab类)抠。范例：`KB\产出-交互原型\X3_英雄养成手册\*_真素材拼装_v1.html`。

### 3. 活DOM元素叠"烤死的图槽"对齐痛点 → 测槽坐标精准贴(2026-06-18 养成手册案)
**症状**：把活控件(切换按钮/页签)叠在一张"已画好凹槽/槽位"的底图上时，控件总跟画死的槽对不齐(box-in-box、留白不均、偏上/偏下)。**根因**：活元素位置靠手调、烤死的槽靠像素，两套坐标系，手调必飘。**反例参照**：纯CSS自洽原型(无烤死槽)永远不会有此问题——所以能全CSS就别烤槽。
**若必须用烤槽底图，解法=测量槽的真实像素坐标再贴**：
1. PIL沿底图中线竖扫每行亮度，找"亮带(凹槽)"上下edge + "暗线(金线分隔)"y → 算出槽的 y%/高度%（横向同理扫一行找左右edge）。
2. 活元素按**百分比**定位贴进槽中心(`top/height` 用算出的%；底图 `background-size:100% 100%` 时 x/y% 直接对应)。
3. **去掉活元素自身的背景框**(border/bg)——否则槽里再套一个框=box-in-box；让活元素"住进"画好的槽，不自带容器。
> 养成手册实测：切换按钮原 top:78(掉到分隔线上)→错位；竖扫测出凹槽在 y5.3%~14.6%(中心~10%)→改 top:28/height:52 居中贴入 + 去掉 .switch 背景 → 对齐。范例 `KB\产出-交互原型\X3_英雄养成手册\*_真素材拼装_v1.html`。

- **★动 AI 生成"新美术"前先查 `_assets`/主界面切图清单（2026-07-01 养成手册踩坑）**：X3 活动界面惯例是**结构件 100% 复用游戏真实 sprite**，别一看设计稿有个"书本徽章/丝带"就派 GRFal 生成——项目 `_assets` 里真素材通常已齐（书本有 `icon_Skill_Book_1_3`、角标有 `img_gift_bg_Discount`、面板/框/按钮/关闭全现成）。先查再决定出不出新图，多数是 0 新美术全 copy-and-swap。字号+金渐变规格照世界杯：米色羊皮纸面板上的字 `Gradient2` 两端改深棕 `7A4F1D→5A3A12`+保描边，深色底字保模板金渐变，Best Fit 勾着填 Max Size。

- **英雄至尊皮肤必须作为独立页签（2026-08-26 凌霜案）**：传说与至尊是两个并存层级，禁止在 `UIHeroName` 中根据 `AdvanceFromSkinID` 把英雄原品质“传奇”覆盖为“至尊”，也不要为此篡改原有 LC 别名；应在英雄皮肤界面的 `AdvanceTab` 新增至尊页签，由页签分别切换基础皮肤 ID 与进阶皮肤 ID。至尊页签、收藏标题框和人物资源均使用独立 UI/DK，保留传说资产不动。
- **英雄立绘“资源存在但人物空白”先查 DKVideo 对位（2026-08-26 凌霜 104303）**：`UIHelper.ShowHeroSpine` 有 `DKVideo` 时优先走视频并关闭静态 `DKFullbody`；因此视频 key 误绑、文件名绑错或播放器链路失败时，不会自动看到静态立绘，表象就是人物区空白。验收必须同时反查 `HeroSkin.DKVideo → Display_Video GUID → Path_Video objPath → 实际 mp4`，且 `*_idle` key 必须指向 `*_idle_sbs.mp4`，不能误指 `greet`。

### 3.1 已确认 UI → HTML 交互 Demo：HTML 只做状态机，禁止重绘美术（2026-08-11 英雄品质案）

> 适用：已有 UI 效果图/完整状态图，需要转成可点击、可切页、可验收的 HTML Demo。这里的目标是**无损装配交互**，不是让前端重新设计 UI。

**章节路由**：只要已有用户确认的完整效果图/完整状态图，本节优先级高于 §2“真实 sprite 拼模板”和 §3“DOM 贴烤死槽”。§2 用于“没有完整效果图、需要从 prefab 真素材还原模板”；§3 只用于“没有完整状态图、且业务明确要求某个 DOM 数据件动态贴入既有槽位”。禁止因为 §2/§3 能实现，就拆掉已经确认的完整 UI 重拼。

#### 一句话架构

**完整 UI 图负责视觉，HTML 只负责状态切换和透明点击热区。** 已确认的按钮、ICON、弹窗、整屏状态都是原子资源；原图的小瑕疵可以保留，缺状态就生成一张新的完整资源，禁止在 HTML 内补字、补框、补锁、补图标。

#### 拆图后必须多一道“组件定义确认闸门”

原流程“参考图 → 拆元素 → 拼 HTML”会稳定制造错用、叠图和模糊。正确流程：

1. 对照原界面，明确本次新增/变化范围。
2. 拆出候选 UI 资产。
3. **逐件定义确认**：所属界面、正式名称、交互职责、明确不承担的职责、状态、原生像素、设计展示尺寸、允许缩放范围、是否已烤入基底、最终装配文件。
4. 确认状态只允许 `待定义 → 待确认 → 已确认 → 已装配`；未到“已确认”不得进入正式 Demo。
5. 再建立“状态 → 完整 UI 图”映射并装配透明热区。
6. 单文件化、运行态验收、独立守门。

这道闸门同时解决三类问题：

- **角色错用**：抽奖页原生横向形态切换按钮，不会被英雄主页分段钮替代。
- **重复叠层**：基底已经画好的入口只留热区，不再叠第二张 ICON。
- **清晰度失控**：先确认原生像素与展示尺寸，不再靠 CSS `scale()` 把低像素裁片强拉到“看起来够大”。

#### 资产分三级，装配策略不能混

| 资产级别 | 例子 | HTML 的职责 |
|---|---|---|
| 完整界面状态 | 普通首界面、耳语锁态、亲昵锁态 | 按状态整图切换，只叠透明热区 |
| 完整 UI 模块 | 套装弹窗、形态按钮、圆形入口 | 整张原图使用；内部禁止 DOM 重画 |
| 真正独立元素 | 原设计明确要求动态替换的单个新 ICON | 原图原样放置，不拆内部文案/边框/小标 |

**判断优先级**：已有完整状态图 > 已有完整模块 > 独立元素。只要上一级存在，就不走下一级散件重拼。

再做一次“是否已烤入当前基底”分支：

- **已烤入**：不再装配该模块的视觉图，只放透明热区；例如英雄主页基底已含至尊套装/专属互动圆形入口。
- **未烤入**：才把完整模块图整体放入，仍禁止拆内部元素；例如独立弹出的至尊套装完整弹窗。
- **无法确认**：回到组件定义表与原图逐像素对照，禁止凭文件名继续装配。

#### 两个高频反例

1. **“把完整 UI 当底板，再用 DOM 重画”**：低透明度放一张已完成弹窗，前端重新画标题、三张卡、锁、进度和按钮——结果一定变成另一套网页风格。正确做法是完整弹窗图 + 关闭热区。
2. **“为了动态文案在按钮图上盖字”**：原按钮写“传说形态”，为了切换态在上面盖一块 CSS 底色和“至尊形态”——这仍是重做 UI。正确做法是接受原图，或补生成另一张完整按钮图。

#### 透明热区坐标：必须从原图像素换算

完整 PNG 常带透明留白，`object-fit: contain` 还会产生居中偏移。直接按外层容器百分比目测，点击区必偏。

下式适用前提：图片使用 `object-fit: contain`、`object-position: center center`，没有额外 `transform/scale/translate`，`Wc/Hc` 取图片实际内容盒（不含 border；padding 单独计算）。设原图为 `Wi × Hi`，原图目标热区像素框为 `(x, y, w, h)`：

```text
s  = min(Wc / Wi, Hc / Hi)
ox = (Wc - Wi × s) / 2
oy = (Hc - Hi × s) / 2

页面热区：
left   = ox + x × s
top    = oy + y × s
width  = w × s
height = h × s
```

若外层还有 padding，再把 padding 加到 `left/top`。热区可适度向四周扩 20%~50% 提升易点性，但中心必须与实际按钮一致，扩张后不得越出可视界面、不得覆盖相邻按钮热区；相邻区发生重叠时以原按钮可见边界为上限。若使用非居中 `object-position` 或任何 transform，必须把对应位移/缩放继续写入公式，不能套本式。**透明热区默认 `border:0; background:transparent; outline:0`，不得在 hover/focus 时额外发光或描边，避免污染已确认 UI。**

英雄品质案实证：套装弹窗 PNG 为 2018×3003，实际叉号亮色框约 `(1610,338)-(1670,399)`；若忽略透明留白与 contain 偏移，热区会飘到右上。按上式换算后才准确覆盖。

#### 清晰度不是“转 HTML”造成的，通常是这四件事

- 用了缩略版/裁片，而不是最终高清资源。
- 资源真实像素小于 CSS 展示尺寸，被浏览器放大。
- PNG 自带大面积透明边，视觉主体小，却继续按画布尺寸缩放。
- 把整图里已画好的模块再次叠一份，双层边缘产生糊、重影或压暗。

交付前逐图记录 `原生尺寸 / alpha bbox / CSS 展示尺寸 / 实际放大倍率`。正式展示尽量不超过 1×；必须高清适配时，先补 2× 完整资产，再装配。

#### 交付验收清单

- [ ] 每个装配资产都有“已确认”的组件定义，不以文件名猜职责。
- [ ] 完整状态图只做整图切换，没有被散件重拼。
- [ ] 完整 UI 模块内部没有 CSS/DOM 补字、补框、补 ICON。
- [ ] 基底已含视觉的入口只剩透明热区，没有第二份视觉层。
- [ ] 透明热区按原图像素与 contain 偏移换算，中心对齐实际按钮。
- [ ] 所有透明热区 hover/focus 无新增描边、阴影、发光。
- [ ] 无跨界面误用素材；抽奖、英雄主页、互动各自引用本界面正式资产。
- [ ] 先列状态矩阵（入口 × 前置拥有态 × 选中态 × 锁/解锁态），每格绑定唯一完整 UI 图或明确的无视觉变化。
- [ ] 用浏览器实际点击状态矩阵中的每个状态，并验证正向、逆向、关闭、返回、重置路径，不只跑静态 DOM 检查。
- [ ] 不同业务域状态独立保存（如套装拥有态 / 互动解锁态 / 消耗道具数量分开），切页、解锁、重置后无串状态或非法计数。
- [ ] 单文件 HTML 中图片全部 `data:image/...;base64` 内嵌，隔离复制后仍可运行。
- [ ] 独立 checker 复核：资源职责、叠层、点击热区、脚本语法、自包含均无 blocker。

范例：`KB\产出-交互原型\X3_英雄系统\周年限定品质方案\至尊获取与晋升Demo\X3_9月英雄品质三功能_真元素拼装Demo_v5_单文件.html`；该案组件定义见同目录上级 `三界面元素拆分\_三界面元素与Demo装配说明.md`。

### 4. 两栏 / N选一购买弹窗 = 复制世界杯 UIActvWorldCupGuess 改名（2026-06-30 养成手册双版本案）
- 任何「两栏 / 多选一购买」弹窗（二选一档位 / 竞猜 / 对比礼包）别从零搭：**复制 `UIActvWorldCupGuess.prefab` 改名**，删竞猜专属（Match 对阵 / ApprovalRating / BonusTips / LockTips / 装饰 TicketHero·GiftBox·BonusBar），两栏 ColumnL/R 改名重绑即可。它自带「每栏 RewardList 道具格 + UIBtnPurchase 购买键 + txt_state 已购态 + 客户端互斥」= 直接复用的内脏。
- **RewardList / UIBtnPurchase 是"内脏"**（前者 LoopScrollRect+道具模板，后者价格/支付/限购总成），删了要去别 prefab 偷，复制整栏连带保留最省。
- **★RewardList 横排↔竖排切换（2026-07-01 养成手册实证）**：世界杯那套 RewardList 是 **SG `LoopScrollRect` 单行 loop**（`ItemUnitLoopLine` 只喂数据、真正排布靠它包的 LoopScrollRect），**不是** 上面「三件套」的 GridLayoutGroup 静态网格——两套并存别混。改方向 = 每栏 prefab 改两处：① 该 `RewardList` 节点的 **`ScrollRect`**：`m_Horizontal`/`m_Vertical` 对调（横=1/0，竖=0/1）；② 同节点的 **`LoopScrollRect`**：`direction` 字段（**0=横 1=竖**）。`ScrollRectFilter.bVertical` 会在 OnEnable 自动 `= scrollRect.vertical`，**不用手改**。Content 锚点 top-center(0.5,1)+pivot top(0.5,1) 即竖排从顶往下排（世界杯原始 content 已是这锚点，切竖无需再调）。**portrait 竖栏必竖排**——横排单行填不满高栏子。
  - **★★改 prefab 文本前先确认 Unity 没开着这个 prefab（2026-07-01 血泪）**：Unity 打开着某 prefab 时，它持有内存版；一旦保存/切焦点/reimport 就用**内存版覆盖磁盘**——你在文本里改的 direction/anchor 全被静默还原（实测竖排改完被打回横排）。**规避**：① 要么关掉 Unity 里那个 prefab 再改文本；② 要么直接在 **Inspector 里改**（Unity 开着时 Inspector 才是权威）。方向/尺寸这种在 Inspector 点几下就好，别跟开着的 Unity 抢文本。
  - **★UI 显示空/旧 = 先看 Console 有没有编译错误（2026-07-01）**：有 CS error 时 Unity 进 play 跑的是**上一次成功编译的旧程序集**，你的新代码（如奖励合并）根本没生效 → 界面空白或还是旧样子，容易误判成布局 bug。**排查第一步永远是确认 Console 全绿**，再谈布局。
  - **★奖励只有几种道具时横排就够，别硬上竖排（2026-07-01）**：合并后 icon 数 = distinct ItemID 数；养成手册只 4 种 → 4 个 icon 横排一行正好，不用竖排。**先看合并后到底几个 icon 再决定横竖**，别为想象中的"很多"提前改竖排。
  - **★横→竖后必查 RewardList 框尺寸 + Viewport 溢出残留（2026-07-01 血泪，改完 direction 只是第一步）**：世界杯横排的 RewardList 是**又矮又宽的横条**（实测 sizeDelta 611×403 + `LocalScale 0.6` 缩到视觉 ~242 高），直接切竖排 → 只露 1-2 行、下面全裁掉，用户报"显示不全"。**两处必改**：① **RewardList RectTransform 加高**（sizeDelta.y 403→~1000，注意有 scale 0.6 要除回来算视觉高；宽度 ×scale 别超栏宽，611×0.6=366<栏500 才不溢）；② **Viewport 的 sizeDelta 归零**——横排残留常给 Viewport 叠一个诡异的 `sizeDelta.y:1150`（stretch 锚点下 = 比框高 1150，遮罩范围溢出框外，item 渲染到弹窗外被上层裁），改成 `{x:0,y:0}` 让遮罩=框本身。改完 Pos Y 可能顶到栏里 BookIcon/名字/购买键，Inspector 拖 Pos Y 落中段空档。图标偏小的根源常是那个 `LocalScale 0.6`，想放大把 scale 调回接近 1（守住 宽×scale<栏宽）。
- **★奖励预览：合并 vs 铺全 = 看横竖排 + 道具品类数（2026-07-01 养成手册实证，含踩坑）**：`EndowHelper.GetPreviewEndowItemsAndMerge(gids, itemIDs, needMergeNum:true)`（签名在 `EndowHelper.Client.cs`）会**按 ItemID 把相同道具跨条目合并累加**。**关键坑**：合并后 icon 数 = **distinct ItemID 数**，不是天数！养成手册 30 天翻花样其实只用 4 种 ItemID（52003/7001/19003/165905，每天数量不同），一 merge 就**塌成 4 个 icon**，用户嫌"少了/没匹配全"。**正确判据**：① **横排单行放不下** → 用 merge 折叠成几类（省地方）；② **竖排 loop 能滚** → 直接 `GetPreviewEndowItems(gids)` **铺全**（30 天 30 条、豪华 60+满勤），滚动看全才有"奖励很多"的观感。翻倍档铺全 = 把同 rewardId 塞两遍（60 条成对出现）；翻倍档要显 ×2 数量又只想 30 条则用 merge（但会塌成品类数，二选一）。范例 `UIActvLoginChoice.RefreshPreview`（竖排=铺全）+ `UIActvLogin.UIActvLoginSlotItem.BindData` isLuxury 分支（单天=doubled+merge 显 ×2 数量）。
  - **★★合并数量走 loop 会丢失(2026-07-01 硬核坑·排查1h)**：`GetPreviewEndowItemsAndMerge` 把累加总量写在 **`showNum`**(非 num)；`ItemUnitView.Refresh(EndowItemData)` 显示时**优先读 showNum**——所以**直接调 `ItemUnitView.Refresh(mergedData)` 的路径(如日历 slot `mItemUnitViewXxx.Refresh(...)`)合并数量正常**。但**走 `ItemUnitHelper.RefreshLoopReward(go, list)` 循环渲染的路径会丢 showNum**：中间 `ItemUnitLoopLine.Refresh<T>`→`TypIdValHelper.Create` 把每个道具重包成 `new IDValView(cur)`，IDValView 只按 `IIDVal` 接口拷 type/id/**num(Val)**，**拷不到 showNum**(不在接口上)→ 格子退回显示**首日单量**，看着像"没合并"(其实 icon 已去重、只是数字没累加)。**修法**：合并后把 showNum 落回 num——`foreach(it in merged) if(it.showNum>0) it.num=(int)it.showNum;` 再传给 RefreshLoopReward(EndowItemData.num 是 `int` 可写；showNum 是 long)。范例 `UIActvLoginChoice.CarryMergedNumToVal`。**判据**：合并数量对不对 = 看该界面走的是 ItemUnitView.Refresh 直连(OK) 还是 RefreshLoopReward 循环(要落 num)。
  - **附**：Reward 表(`Reward__Reward.tsv`)每行 = RewardID(col2)+seq(col3)+**ItemID(col4)**+名字(col5)+数量(col6)。**名字列是非权威显示标签**，克隆残留常与 ItemID 对不上（同一 165905 写"传奇技能书/钻石/蓝图"多种名）——**客户端预览按 ItemID 查真 Item 表显示，不受错名影响**；诊断"奖励种类少"要看 distinct ItemID(col4)，别被 col5 花名骗。
- **互斥范式**：服务端存各档购买态（权威），客户端 `RefreshSideState`（买一档 → 另一档购买键 `Hide`）。代码见 `UIActvWorldCupGuess.cs`；养成手册 `UIActvLoginChoice.cs` 照此写。
- **★不开 Unity 也能验编译：离线 Roslyn（2026-10-22 黑五海妖榜 RankShow 实证）**：按 `GameMainLogic.csproj` 的源文件清单，用 dotnet 自带 Roslyn（csc）编 worktree 里全部源文件（当时 7204 个），引用主仓 `client/Library/ScriptAssemblies/*.dll` + Unity 引擎 dll；exit 0 = 0 error。**必做反证**：故意塞一个带错的 .cs，确认编译器真的报错（防「没编到方法体」的假绿）。适用：Unity 被占用/Play 中不能写 .cs（F:no_cs_edit_during_play）时先验语法与签名；不替代 Editor 实机（prefab 布局、运行时 Find 路径照样要看）。⚠️ 具体命令当时没固化成脚本，下次用到时顺手写进 `KB\方法论	ools\`。
- **绑定字段名是硬约定**：`Auto_*.cs` 由 prefab 绑定配置生成，字段名必须与业务 `.cs` 一字不差，对不上 = 编译失败。出拼装指南必给「节点路径 → 绑定字段名 → 类型」表（同路径在不同 prefab 字段名可不同，作者手设）。
- **交互式拼装指南范式**（给 Unity 人手把手）：带勾选进度条 + localStorage 的 HTML，每步「复制现成 → 改名 → 换图」+ why/warn/翻车点 + 名字终检 path 清单。范式 = `世界杯竞猜界面\prefab拼装指南.html`、`英雄养成手册\客户端prefab拼装指南.html`。
- **★UI 生成器命名约定（2026-06-30 实证，拼 prefab 必懂）**：`Auto_*.cs` 由 prefab 绑定生成，两类绑定命名规则不同——① **点击监听**：方法名与字段名**按节点名自动派生** = 方法 `OnBtn{节点名PascalCase}Trigger`、字段 `mBtn{节点名}`（证据：节点 `Info`→`OnBtnInfoTrigger`/`mBtnInfo`；节点 `btn_info`→`OnBtnBtnInfoTrigger`/`mBtnBtnInfo`）→ 想要业务代码里的 `OnBtnCloseTrigger` 就把节点命名为 `close`（不是 btn_close，否则多一截 Btn）。② **GameObject/组件绑定**（mTextXxx/mGoXxx）：字段名在绑定面板**手动设**，可不随节点名（如 `txt_state`@ColumnL 设成 `mTextStateL`）。**结论**：业务 .cs 先定字段/方法名 → 反推「监听节点取名、组件字段手填」，出拼装指南务必给「节点→字段名/方法名」对照表。
  - **★没有/不该自己跑 UI 生成器时（数值/策划手里没那套客户端构建工具）= 手写 `Auto_*.cs` 救急让代码先编译**（世界杯当初的 Auto 也是手写的，后续客户端跑生成器覆盖无碍）。手写模板：`namespace UI { [GameCommon.Identifier(任意唯一int)] [UIDescribe(assetPath:"…prefab", layer:nameof(UILayer.Window), label:UILabel.Stack)] public partial class UIXxx { private void OnAutoLoad(){ mGoX=GameObject.FindByFullPath("路径"); mTextY=GameObject.GetComponent<TFWText>("路径"); UIHelper.AddListener(EventTriggerType.Click, GameObject, "路径", OnBtnZTrigger, out mBtnZ);} protected GameObject mGoX; protected TFWText mTextY; protected GameObject mBtnZ; } }`。`[UIDescribe]` 的 assetPath 即 WndMgr.Show 加载 prefab 的依据，prefab 必须存到该路径。**手写 Auto 后路径对不上=运行时 Find 返 null(控件点不动/不显)，不是编译错**——故拼装指南要把「prefab 必须有的确切节点路径」单列清单。范例：`Auto_UIActvLoginChoice.cs`（养成手册二选一弹窗，手写）。
  - **☠手写 Auto 漏 `[GameCommon.Identifier(N)]` = 编译照过，但游戏启动 Boot 直接抛 `type UI.Xxx has no IdentifierAttribute`、弹「重启游戏」、整个 Play 进不去，同一 Unity 的所有会话一起被挡（2026-10-28 节日集卡册入口面板实撞）**。照抄已有 Auto（如 UIActvPreview）时别把 Identifier 行漏掉；取值后 `grep -r "Identifier(N)"` 确认唯一。收口自检：新 UI 类编完先进一次 Play 过 Boot，再报「编译通过」。
  - **★点了正规生成器(UIGeneratorSaveWnd「保存并生成」)但 prefab 节点没配"绑定标记"→生成空 Auto(OnAutoLoad空/无字段)+ 在生成器窗口路径处新建一个空 logic stub(2026-07-01养成手册实证)**。空 stub 有 OnLoad/OnShown/... 且 base 写成 `UIBase`(非你的 `UIBase<TData>`)→ 与你手写 logic **同名 partial 类方法/base 冲突→编译报错**。**解**：① `git checkout HEAD -- Auto_xxx.cs` 恢复手写 Auto(按路径找·不吃标记) ② **删掉生成器新建的空 stub**(它在生成器"窗口路径"对应的目录·非你 logic 目录) ③ 把手写 Auto 的 `[Identifier]` 改成生成器注册的那个 ID(SaveWnd 里显示·如 2039220338)对齐注册。**正规生成器要真产出必须先给 prefab 节点配绑定标记(客户端框架的事·问负责程序)**;策划/美术侧走手写 Auto 即可。生成器的 SaveData(`Editor/UITools/SaveData/<窗口>.asset`)记录窗口 ID/模板,可一并提交。
- **★X3 UI 逻辑代码 3 个常见编译坑(2026-07-01 养成手册弹窗实证)**：① **弹窗自关闭用 `CloseSelf()`,不是 `Hide()`**(`Hide` 不存在于 UIBase<T>;`WndMgr.Show<T>` 打开的窗自关也用 CloseSelf;范例 HeroChampionReward/UIIdleDefeat)。② **`EndowHelper` 在 `using GameCommon.Endow`**(奖励预览 GetPreviewEndowItems 靠它)。③ **手写 Auto 里别加 `using UnityEngine.EventSystems`**——会和 `TFW.EventTriggerType` 歧义(CS0104);`UIHelper.AddListener` 用的是 `TFW.EventTriggerType`(由 `using TFW` 提供),官方生成的 Auto 都不加 EventSystems using(logic 文件为 PointerEventData 可加,不冲突因不引用 EventTriggerType)。④ **`EndowItemData` 在 `cspb` 命名空间，裸名不可见(CS0246/CS0266)**——`EndowHelper.GetPreviewEndowItems*` 返回 `IReadOnlyList<cspb.EndowItemData>`。**内联传参没事**(`Refresh(GetPreviewEndowItems(...)[0])`)，一旦想**显式声明变量**(如 ×2 分支要 if/else 赋值)就得写全限定 `IReadOnlyList<cspb.EndowItemData> x;` 或加 `using cspb;`（`using GameCommon.Endow` 只给 EndowHelper 不给 EndowItemData）。
- **★多档活动 giftId≠activityId 的两个坑（2026-06-30 养成手册审代码实证）**：单档活动惯例 giftId==activityId，但「一活动挂多礼包」时副档 giftId 由服务端 IdGenerater 生成 ≠ activityId，连带两处必处理：① **客户端购买成功事件**（OnBuyGiftSuccess）默认 `if(giftID!=activityId)return` 会漏掉副档购买→主界面不刷新（购买键不消失/不可领），必须额外比对副档 giftId（`GetGiftIdByPackCfgId(activityId, 副Pack)`）；② **服务端购买标记/退款清标记** `SetActivityGiftPurchased`/`ClearActivityGiftPurchasedOnRefund` 入参是 giftId、内部 `GetActivityData(giftId)` 只认 activityId，副档要先 `GetActivityIdByGiftId` 反查再设；③ 服务端二选一拦截按 ContentID 找配置时要带 `ActvType==目标类型` 闸门，防 ContentID 跨表撞号误伤别的活动礼包。

### 4.4 开箱活动(ActvType=15/UIActvCrafting) prefab 结构图（2026-07-21）
- prefab=`Prefab/Activity/UIActvCrafting.prefab`，**嵌套 prefab 风格**（370 个 PrefabInstance，与马戏扭蛋机的全拍平相反；双击子节点会跳子 prefab）。绑定路径全表=`Auto_UIActvCrafting.cs:34-83`。
- `Root/Animation` 四大区：**Top**（txt_title/txt_desc/Time + Info规则/Prob概率 + UIBtnGift链式礼包 + DailyGift + UIBtnProperty + ActvRank×2跨服本服）｜**Middle**（Temp消耗展示/txt_cost + FlyRoot开箱动画(FlyItem/Box1/Box2+AnimRoot) + Log跑马灯(MarqueeText)+BtnLogList记录 + Jump来源跳转）｜**OtherReward**（Slider进度+BoxGroup里程碑宝箱,模板类 UIActvCraftingBoxSlotItem）｜**Bottom**（BtnCraft单开/BtnOpenAll全开）；外加 Root/BG+BottomBg+Role立绘、BtnRandomReward、Sp_Mask。
- 节日开箱全是此骨架换皮：元旦101513/情人节101514/春节101515/世界杯101516（ActvOnline ActvType=15，历史 const 名 CRAFTING）。

### 4.5 活动礼包入口=通用挂件 UIBtnGift（2026-07-21 开箱案查明）
- **⚠️先查再挂：同一「链式礼包入口」逻辑有两套壳，接一套就够**——①`UIBtnGift` 挂件（prefab=`Prefab/Button/UIBtnGift.prefab`，`WidgetContainer.AddSingle<UIBtnGift>(节点)`+`ShowGift(activityId)`，零子节点绑定，开箱 UIActvCrafting 挂点=`Root/Animation/Top/UIBtnGift`）；②`UIHelper.SetActivityBaseInfo(goGiftEntry: 节点)` 通用参数（内部 ShowActivityGiftEntry，马戏扭蛋机走这条）。两者同读 `ActvOnline.ChainPackID`（=0 永不显示）、同样自动显隐/红点/OpenChainPack 弹窗。窗口若已调 SetActivityBaseInfo，直接传 goGiftEntry 最省；孤立场景（HUD/非活动窗）才用挂件。同顶栏另有 `DailyGift` 挂件（每日礼包，`Show(activityId)`）。
- **阶梯礼包“入口有、点开无窗口”按四层验收（2026-09-01 装饰阶梯礼包实证）**：依次查运行时 `CActvOnline.ChainPackID` → `CChainPack.PackList` → `CPack.I(PackList[0])` → `GiftMeta.GetGiftInfoByID(activityId)`，四层任一缺失都会让 `UIHelper.OpenChainPack` 静默返回或无法绑定数据；只看到 ActvOnline/ChainPack 已导出不能判“能显示”。本案 QA TSV 已有 `211145|211146|211147`，但本地 `CPack.I(211145)==null`，故与 `TimeController=0` 无关，须先保证 Pack 表产物进入客户端和服务端运行时，再验 `UITieredPack`。
- 顺带：开箱抽奖活动 ActvType=15，const 历史名 TRIGGER_TYPE_CRAFTING「制作活动」，客户端类=UIActvCrafting——搜"Box/Chest"找不到它。

### 5. UIWidget 挂件模式 + 纯手写 prefab YAML 加节点组（2026-07-07 储蓄罐HUD案·全流程无Unity验证通过）
**适用**：给现有界面加一个小挂件（入口按钮/角标/状态牌），不想动界面主逻辑、无 Unity 在手也能落代码。
- **UIWidget 挂件范式**（范例 `UI/Public/UIBtnGift.cs` + 本案 `UI/Gacha/UIPiggyBankHudEntry.cs`）：类继承 `UIWidget`（TFWCore/Script/UIBase/UIWidget.cs，**非 MonoBehaviour**，prefab 不引用脚本 guid，但 .cs 仍要 .meta——手写=抄同目录 meta 换 uuid4 guid）；宿主 prefab 里放一个节点组，宿主 OnLoad `mUIXxx = WidgetContainer.AddSingle<UIXxx>(mGoXxx)`（**AddSingle 对 null GO 会抛 ArgumentNullException，节点可能缺就先判空**）；挂件内 `mGo` = 被挂节点，子节点 `mGo.transform.Find("名字")` 拿（找不到 `D.I?.Error` 报警别静默）。
- **挂件生命周期 4 坑**：① 事件只在 Shown 态注册 → Refresh 首行 `if(!IsActive) Show()`（UIBtnGift 同款）；② `TimeUpdateText` 被禁用**不停表**（FrameUpdateRegistry 跑到 endTime，onEnd 会在隐藏态触发）→ **必须 override `OnHide()` 兜底 `UIHelper.StopTiming`**（Hide/Destroy/Show重入三路径全覆盖）；③ 宿主接线四件套 = OnLoad挂载/OnShown转发(去重标记先重置)/RefreshView转发(含判空分支 Refresh(null))/OnHidden转发；④ "每登录一次"判定 = `static object` 与 `G.Player` ReferenceEquals（ClientPlayer 每登录 new、登出置 null，已核实）。
- **手写 prefab YAML 加节点组方法论**（本案 235 行纯增、12 项结构审查全绿）：① 模板块**从同 prefab 内抄**（GameObject/RectTransform/CanvasRenderer/TFWImage/TFWText 整块，字段集不脑补，TFWText 连字体材质抄现成倒计时文本）；② 新 fileID 用统一前缀大数（如 88990011223344550xx），写前 grep 全文件零碰撞；③ **父子接线三处缺一不可**：新 GO 的 m_Component 表 / 新 RT 的 m_Father+m_Children / **父节点 RT 的 m_Children 追加**；④ sprite 引用 `{fileID: 21300000, guid: <png.meta的guid>, type: 3}`（单 sprite 默认 21300000，meta textureType:8 确认）；⑤ 新块全放文件末尾（YAML 文档顺序无关），保持原行尾（X3 prefab 纯 LF）；⑥ 自检 = `python C:\ADHD_agent\scripts\unity_prefab_tree.py <prefab> 5` 看到新节点 + fileID 引用闭合 + `git diff --numstat` 纯增。改前备份；**Unity 开着该 prefab 时禁改文本**（内存版覆盖磁盘，见 §4 血泪）。
- **审查清单可复用**（给审查 agent 的 8 条：组件表回指/父子闭环/fileID唯一/sprite guid对meta/m_Script guid同文件一致/classID匹配(1=GO,224=RT,222=CR,114=Mono)/行尾BOM文件尾/惯例字段齐）——本案审查 prompt 见 memory `project_x3_piggybank_hud` 关联会话。

## 控件模式：活动界面标准顶部信息区 `Top`（X2→X3 搬运必补，2026-08-03 从 UIActvCircusGacha 实扒）

X2 的活动 prefab **没有**这一组（X2 顶部骨架样式不对，playbook 明写「别复用，会被打回」）。每次 X2→X3 搬活动界面都要从 X3 现成活动整棵移植。

**标准结构**（源 = `Res/UI/Prefab/Activity/UIActvCircusGacha.prefab` 的 **根级** `Top`）：

```
Top
 ├─ txt_title      [TFWText]  活动标题
 ├─ ActvDesc       [TFWText]  活动一句话说明
 ├─ Time                      倒计时组
 │   ├─ Icon
 │   ├─ bg
 │   └─ txt        [TFWText]  「距结束 HH:mm:ss」
 ├─ btn_info                  右上角「i」规则说明入口
 │   └─ bg
 └─ GiftEntry                 礼包入口（**按活动需要，多数可删**）
     └─ icon
```

**🪤 同一个 prefab 里常有两个叫 `Top` 的节点，别拿错**：
- **根级 `<Root>/Top`** ＝ 上面这个标准顶部信息区 ← **要搬的是这个**
- **`<Root>/Cont/Top`** ＝ 该活动自己的业务条（扭蛋机那个是任务标题+进度 `ContTop/LayoutTitle/BtnInfo` + `Layout/ContDes`），跟标准区无关，搬了是错的

**为什么必须补**（缺一条验收就挂）：① X3 全节日活动样式统一，缺了会被打回 ② `btn_info` 是玩法规则入口，玩家看不到规则 ③ 活动窗口几十天，倒计时是刚需。

**🔑 与代码的关系**：X3 各活动的 `Auto_UIXxx.cs` 就是照这套标准路径预绑的（`Top/txt_title`、`Top/ActvDesc`、`Top/Time`、`Top/Time/txt`、`Top/btn_info`）。**实证反面教材**：限时抢购老实现的 `Auto_` 绑了这 5 条，但 prefab 里从没加过 `Top` 组 —— 框架 `FindByFullPath` 返回 null 静默容错，界面顶部一片空白且**零报错**。所以「`Auto_` 里有 `Top/*` 绑定 + prefab 里没有 `Top` 节点」是个高频组合坑，搬运时先 grep 一遍节点名。

**搬法**：Unity 里直接复制粘贴节点（自动处理 fileID 重映射 + 嵌套 prefab 引用），**优于手写 YAML**。文案 key 不用管，业务代码用 `LocalizationMgr` 覆盖成本活动自己的。

## 控件模式：X2 搬来的"商品格"里常有**多个互斥态按钮**，只绑一个会让某些档位点了走错逻辑（2026-08-03 限时抢购实证）

X2 的货架/商品格 prefab，`BoxNormal` 下常同时挂**三个按钮**，靠**默认 `m_IsActive` + 运行时互斥切换**表达不同购买态。实测限时抢购 `Item1/BoxNormal`：

| 节点 | 默认 `m_IsActive` | 组件 | 用途 |
|---|---|---|---|
| `Price` | **1**（默认显） | TFWImage + **EventTriggerListener** | 软货币档（`Layout/{Bk,icon,txt}` = 图标+数量） |
| `BtnBuy` | 0（默认隐） | TFWImage + **EventTriggerListener** | **IAP 直购档**（`txt_price` + `txt_get`） |
| `BtnBuyCd` | 0（默认隐） | TFWImage + **EventTriggerListener** | CD/冷却态 |

**三个都自带 `EventTriggerListener`** ⇒ 三个都要单独挂监听（嵌套钮自带 Button 会吞点击、不冒泡到父节点，这条另见本文「嵌套 prefab 实例」段）。

**🔴 实证反面教材**：老实现只绑了 `Price` 一个，且把 `txt_price`/`txt_get` **猜**在 `BoxNormal/Price/` 下（真实位置是 `BoxNormal/BtnBuy/`）⇒ **IAP 档那几个包点下去走的是软货币逻辑** ⇒ 报「礼包不存在」。服务端数据本身是对的（8 个包里前 4 个 `giftId=0`＝软货币、后 4 个带 gift 实例＝IAP）。

**搬运时的自查动作**：
1. 把商品格容器（如 `BoxNormal`）**整棵子树 dump 出来**，别只看老代码绑了哪几个 —— 老代码可能本身就漏
2. 逐个查 `m_IsActive` + 组件表：**带 `EventTriggerListener` 的都是可点钮，都要接**
3. 对着**服务端下发的数据字段**（如 `giftId` 是否为 0）确认"哪个态显哪个钮"，别凭节点名猜

## 控件模式：属性展示一律走 affix 管线 `UIHelper.GetAffixInfo`，禁自造文案（2026-09-03 女仆俱乐部专属互动案）

要在界面上显示「某个东西给多少属性」时，**别写 i18n 文案拼「攻击力+20%」**，调这一个函数：

```csharp
UIHelper.GetAffixInfo(affixId, affixVal, needShowAddPlus: true)
// → "所有水手攻击 <color=#82b03d>+20.00%</color>"
```

`UIHelper.Numeric.cs:168`，内部 = `LocalizationMgr.Format(CBuffTemplate.I(affixId).AffixFormat, GetAffixShowVal(...))`。
一次拿到三样东西，全部与游戏内其他属性展示同源：

| | 从哪来 |
|---|---|
| **词条名** | `BuffTemplate.AffixFormat`（如 220000 = `所有水手攻击 <color=#82b03d>{0}</color>`），天然 16 语 |
| **数值格式** | 按 `AffixCalcType` 分派：`2`=PctType → `GetAttrPctShowVal` → 万分比 2000 出 `+20.00%` |
| **数值配色** | `AffixFormat` 里自带的 `<color=#82b03d>`。**配色在配置表里，不在代码里** |

属性名的颜色由承载它的 Text 节点自己的 `m_Color` 决定（本案用金 `#FFD96A`）⇒ 「属性名黄 + 数值绿」这种需求**零硬编码**即可满足。

**☠ 自造文案会踩的坑（本案实证，是过 ux-checklist「用词是否一致及准确」时抓到的）**：
自造写「攻击力+20%」，而游戏统一词条名是「**所有水手攻击**」——玩家在属性面板与你的界面会看到
同一个东西的两种叫法。这类不一致 code review 和自测都很难发现，只有横比属性面板才暴露。
改走管线后自造的那条 i18n key 直接变零引用（该删，别留孤儿行）。

**⚠️ 用管线的两个前置**：
1. **承载节点必须开 `m_RichText`**。不开的话 `AffixFormat` 里的 `<color>` 标签会被当**字面量**显示成一堆尖括号。
2. **affix 必须在 `Property__BuffTemplate.tsv` 里配了 `AffixFormat`**。先 `awk -F'	' '$1==<affixId>'` 查一眼；
   注意它**不是** `Property__Property.tsv`（那张表 ID 只到 6011，22 万段的 affix 不在里面）。

常用 affix ID（`NumericConst.cs:141`）：`ATK_PCT_ALL_AFFIX_ID = 220000` 全部攻击万分比 /
`DEF_PCT_ALL_AFFIX_ID = 220010` 全部防御万分比 / `220001~3`、`220011~13` 分兵种 / `POWER_CAP_AFFIX_ID = 11007` 虚战力。

### 配套：要「带个 UI 框体」时克隆同 prefab 内现成的行，别新建 Image
本案要给属性文案加框，做法 = 克隆 `InteractLockPanel/ItemRow`（它自带深色胶囊 `Image`，
就是同浮层「万能互动信物 0/1」那行的底）→ 改名 → 删掉里面的图标/名字/数量、**留一个带 `TFWText`
的子节点改名复用**（省掉新建 Text 要配字体材质描边）→ 只改 rect 与文本属性。
零新资源 + 同一浮层内视觉自然一致；比自己挑 DK 底图稳得多。

加框会挤掉垂直空间 ⇒ 装配脚本里顺手把下方节点下移（本案 `ItemRow` -81→-96、`Btn_Obtain` -192→-200），
并且**这一步要幂等**（重跑只是再设成同一坐标，不叠加偏移）。

### ⚠️ `SerializedObject` 改 Text 属性：`m_FontSize` 设不进去
本案 `SetInt(so, "m_FontSize", 30)` 无效，最终落的是模板原值 28（`languageKey` / `m_Text` /
`m_Alignment` / `m_RichText` / `m_Color` 都正常生效）。要精确控字号就得换别的途径，
或者干脆挑一个字号已合适的模板节点来克隆。

相关：memory `reference_x3_unity_mcp`（Editor 程序集引用不到 UI 类型 → 只能 `GetType().Name` + SerializedObject；
克隆 Text 模板必须清 `languageKey`）· `project_x3_hero_interact_affix`（本案决策记录）

---

## 控件模式：做视觉决策前先**扫同类场景的 prefab**，别自己挑通用框/通用色（2026-09-03 属性区实战）

要给界面加一块新内容（属性区 / 提示条 / 数值行…）时，最容易犯的错是**自己挑一个"通用框"或"看着好看的色"**。

**本次实战的完整弯路**（值得记住代价）：给专属互动浮层的属性区找框，
① 先克隆同浮层 `ItemRow` 的深色胶囊 → 被否（胶囊是"一件道具"的语义，且与下方信物行同底，两块信息看着像一块）
② 换通用九宫格 `img_hs_bg_kuang` → 被否（亮金实心底把金色属性名和绿色数值一起压住）
③ 出 5 个现成框 + 3 个纯 CSS 方案让人选 → **全被否，一句"都丑"**
④ 最后跑 `x3_prefab_visual_pattern_scan.py` 扫了 **1521 个 prefab** 才拿到真相：

| 扫出来的事实 | 我原先的做法 |
|---|---|
| 「属性名 + 绿色数值」命中 22 处，**19 处完全没有背景框** ⇒ X3 属性行范式是**不套框** | 一直在挑框 |
| 属性名一律暗金/褐金：`#90734D`（装备附魔）/ `#D39348`（推币机套装 Buff）/ `#D7A74A`（卡册回收）/ `#EFD376`（演习 Buff） | 用了 `#FFD96A`，亮一档 |

⇒ **「丑」的根因是范式没摸清，不是审美问题。** 挑框之前先问工程：这类信息别人怎么做的。

**工具**：`KB\方法论\tools\x3_prefab_visual_pattern_scan.py`
（纯文本解析 prefab YAML，不开 Unity；`--grep` 收窄、`--a-hue/--b-hue` 换颜色判据；
输出里「无背景框占比」直接告诉你该不该加框）。用法与坑见脚本头部 docstring。

**定稿做法（属性区 = 上下两条 1px 细金线，不闭合）**：既跟住「不套框」的范式，
又满足「属性区要能看出是独立一块」的诉求；两条线的视觉重量远小于闭合框。
**零美术资源** —— `m_Sprite` 留空的 Image 就是纯色矩形，线色 `#4A3A1E`（比 `#C9A24B` 暗，
免得线比字还抢眼）。同级信息用**分隔**而非**嵌套**，这条在 ux 上通用。

⚠️ 顺带一条：扫出来的颜色是 prefab 静态值；运行时代码改的颜色（`txt.color = ...`）扫不到，要另外 grep 代码。

---

## 控件模式：英雄立绘/视频展示槽 —— 全线统一 1024×1536，视频走 ScaleToFit（2026-09-15 至尊皮肤获得界面案实测）

**要做「角色展示类」视频或立绘之前，先看这一节定规格，别拿素材去试。**

### 槽位：三个界面完全一致
| 界面 | 容器路径 | 尺寸 | pivot | 备注 |
|---|---|---|---|---|
| 获得展示 `UIGetHeroShow` | `Root/Hero/HeroSpine` | **1024×1536** | 0.5,**0** | 底边 y=-790、顶边 y=+746 |
| 皮肤预览 `UIHeroSkinPreview` | `Root/Hero/HeroSpine` | **1024×1536** | 0.5,0.5 | pos(0,-85) |
| 英雄预览 `UIHeroPreview` | `Root/HeroSpine` | **1024×1536** | 0.5,0.5 | pos(0,20) |

⇒ **1024×1536 = 2:3 是 X3 英雄立绘的标准槽**，一份素材三处复用，不必分别做。
画布参考分辨率 `1080×1920`（CanvasScaler，9:16）；`Root`/`Root/Hero`/`Root/BackGround` 都是全屏 stretch。

### 视频怎么进槽
`ApplyHeroRoleDisplay`（`UIHelper.Hero.cs:687`）优先级 **DK_Spine > DK_Video > DK_Fullbody**，视频走
`EffectDisplay.VideoDisplayKey` → 挂点下的子节点 **`VideoRoot`**（`Assets/Res/Video/Prefab/VideoRoot.prefab`）。
- `VideoRoot` 里 RawImage 是 stretch 填满父容器、**没有 AspectRatioFitter**，
  但 `EffectDisplay.cs:448` 传的是 **`ScaleMode.ScaleToFit`** ⇒ **保持原比例、不会拉变形**，比例不符就留空。
- ☠ 别被 prefab 里 Unity 原生 `VideoPlayer` 的 `m_AspectRatio: 2` 误导：`m_RenderMode: 2`(RenderTexture)
  模式下那个字段根本不生效，真正起作用的是上面的 ScaleMode。

**比例对照（槽 1024×1536）**：
| 素材单边比例 | 结果 |
|---|---|
| **2:3（1024×1536）** | ✅ 完美填满，零浪费 |
| 9:16（720×1280，现役足球宝贝皮肤） | 按高撑满，实宽 864 → 左右各空 80px |
| 3:4（810×1080，海妖规格） | 按宽撑满，实高 1365 → 上下各空 85px |

### 透明视频 = SBS，判定靠文件名
左半彩色 / 右半 alpha，`UIVideoPlayer.cs:274` 用 `EndsWith("sbs.mp4")` 硬判
⇒ **文件名必须以 `_sbs.mp4` 结尾**，否则当不透明播。2:3 的 SBS 成品尺寸 = **2048×1536**。
DK 注册走专表 `Assets/Res/Config/DisplayKey/Path_Video.asset`（不是各模块 Path_*）。

### 包体：量一上来就得走下载
海妖是现成先例，两批分得很清：
- **内置** `Res/Video/VideoRes/siren_*`：早期 1:1 为主（1080×1080 / 1440×1440），后期议价视频转 3:4（810×1080、864×1152）；单条 4~12s、0.5~8MB。
- **下载不进包** `Res/Video/DownloadVideo/SirenDungeonVideo/`：**333 个 / 245MB**，规格高度统一 ——
  `1620×1080` ×228（SBS，单边 810×1080=3:4）+ `720×960` ×104（不透明 CG）+ `1080×1920` ×1。

⇒ 判断依据不是「这条视频大不大」，而是「这类视频会不会按期持续新增」。会 → 从第一条就走 DownloadVideo。

### ⚠️ 透明立绘 ≠ 整屏带景，是两条路
现槽（`HeroSpine`）吃的是**抠好的透明立绘**，背景由 UI 的 `Root/BackGround/WhiteBg`(1080×1850) 出。
竞品那种「人物+场景铺满全屏、UI 浮在上面」的卡面是**整屏不透明视频**，得在 `BackGround` 层另加全屏视频节点，
且只能用在那一个界面（不能三处复用）。海妖两种都做了：`_sbs` 是前者，`720×960`/`1080×1920` 的 CG 是后者。
**接这类需求先把岔路问清楚**，两者的素材规格、包体、改动量都不是一个量级。

### 量 prefab 的工具
`python KB\方法论\tools\x3_prefab_rect_dump.py --prefab <a.prefab> --grep <节点名>`
☠ **必看 pivot 列**（2026-09-15 补的）：`pos` 量的是 pivot 那个点、不是中心。
把 `HeroSpine` 的 pivot(0.5,0) 当中心算，会得出「立绘超出屏幕底 598px」这种不存在的结论。

## 控件模式：奖励小格是 prefab 写死的固定槽位时，按实际个数在代码里居中（2026-10-19 万圣预购免费卡）

- **现象**：卡片设计成「大格 + 下方 3 个小格（-132/0/+132）」，配置只给 1~2 个小奖励时，小格掉在最左边、右边空一大块。
- **做法**：构造时读 `Item1.x - Item0.x` 当槽距，刷新后对前 `count` 个可见格设 `x = (i - (count-1)/2) * 槽距`；3 个时位置不变，付费卡/满格不受影响。代码见 `UIActvPreorderPack.cs` `Card.CenterItems`。
- **为什么不改 prefab**：槽数随配置变，写死位置迟早再错；代码按个数排一次性解决，也不撞别人开着的 Prefab 模式。
- 同类排查口诀：**截图里奖励「偏一边」先看父节点有没有 LayoutGroup**——没有就是固定槽位，按本条处理。

## 控件模式：3D 模型展示（ModelDisplayConfig）在活动页上「像贴上去的」——别硬裁剪，做边缘羽化（2026-10-19 万圣星际挚礼）

- **现象**：城堡/船类模型展示节点 `needWater: 1`（CityModel/ShipModel 默认开），渲染出一整块不透明蓝海 RawImage；放进暖色节日页、再用 RectMask2D 裁到橱窗框 ⇒ 上下一刀切的冷色矩形，和页面不融合。
- **关水面不行**：`needWater=false` 后展示相机底层会留一块白底（另一会话 10-19 实测放弃），别再试。
- **推荐**：橱窗用项目已有的 `Coffee.UISoftMask`（四边渐隐遮罩图）代替 RectMask2D，让海面边缘淡进页面底图；需要时再叠一层节日色调的上下深、中间透的渐变压色。家具类 `FurnitureModel` 本来 `needWater: 0`，无此问题。

## 控件模式：镂空边框盖不住内容时，收内容不改图；拉伸 Image 要收就套裁切父节点（2026-11-11 俱乐部互动边框案，!5441）
- 场景：`Root/Cg` 下 `FirstFrame`(拉伸 Image) / `VideoRoot`(ScaleAndCrop 视频) / `FrameOverlay`(镂空边框) 同尺寸叠放，边框外沿透明时内容会从花饰外露出。
- 被否做法：给边框图垫实心边带（花饰外多一圈色块，用户判 BUG）。
- 现行做法：按皮肤建内缩表（`HeroClubInteractFrameInset`，数值由 `KB\方法论\tools\x3_heroclub_frame_edge_check.py --table` 对原图算），代码里只改锚点。
  - 视频容器：直接改锚点即可，ScaleAndCrop 自己等比裁，不变形。
  - 拉伸 Image：直接改锚点会变形（宽高内缩比例不同）。运行时建一个带 `RectMask2D` 的父节点按内缩摆，Image 在里面用 `AspectRatioFitter(EnvelopeParent)` 等比盖满；父节点只在第一次遇到需要内缩的皮肤时创建，表外皮肤摆回铺满、fitter 关闭。
- 新皮肤加边框：先跑 edge_check，FAIL 就把 `--table` 的结果补进内缩表。
- 离线并排图：`KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\边框贴边修复_20261110\方案对比_v3_内缩实现_20261111\compose.py`（与代码同一套锚点/裁切算法，容器 750×1127）。

## 控件模式：手势提示 / 字幕 / 触摸层的现役可复用件盘点（2026-11-11 俱乐部互动 QTE 案）
- 点击 / 长按提示：`UIQuarantineGameGuide`（`UI/Quarantine/UIQuarantineGameGuide.cs`，prefab `Quarantine/UIQuarantineGameGuide.prefab`）：`ShowClickGuide(rect)` / `ShowLongPressGuideAsync`；图 = `Sprite/Quarantine/finger.png`、`xjbd_q01.png`，动画 `guide_click / guide_quan / guide_Long`。
- 方向箭头：`Spirits/Common/img_cm_guide_arrow.png`（新手引导 `GuideArrow`，原图朝右，按方向旋转）。**带方向的滑动提示现役没有独立件**（检疫 `ContGuide` 是原地来回擦，没有方向）。
- 长按进度环：**没有独立件**，照检疫体温枪 `ProgressBar/TemperatureProgress` 的结构搭：`HUDMap/img_bg_circle.png` 底 #442616 + 同图 Radial360 填充 #48DEA3 + 中心盖片。
- 字幕：`VideoRoot.prefab` 里现成 `SubtitlesText`（60 号白字黑描边、底部居中、无底条），直接赋 `.text` 即可；它背后的 SRT 管线没有任何调用方。带底条 / 带说话人名的字幕条现役没有。
- 玩家气泡：`Club/images/img_hero_chat_bubble_rect.png` 九宫格（`UIHeroChat` 的 `BubbleMe`，字 34 号 #493015）。
- 全屏触摸层：`UIQuarantineHudInput`（IPointerDown/IDrag/IPointerUp → `Pressed/Dragged/Released`），铺一张透明度 0.001 的 Image 后 AddComponent，范例 `UIMechaSpecialInspect.cs:248`。☠ 不要用 `Input.GetMouseButton`（TouchScript 把 simulateMouseWithTouches 关了，真机不跟手指）。
- 视频暂停 / 续播 / 跳转：`RVideoPlayer.PauseEmbedVideo / ResumeEmbedVideo / SeekEmbedVideo / GetEmbedVideoTime`（QTE 分支新增，未合入前先看分支 `feature/heroclub-qte-player-df-20261111`）。
- 效果图拼装脚本范例：`KB\产出-数值设计\X3_11月黑五节日\互动QTE_20261106\效果图_QTE界面_20261111\mock.py`。

## 控件模式：页签栏里「点了只开窗口、不切内容」的直达页签，要把选中态还回去（2026-11-12 !5483 复核四6）

- 现象：活动中心点「钓鱼图鉴」这类直达页签，弹窗开了但高亮停在图鉴；关窗后再点它没反应。
- 根因：`ButtonGroupController.TriggerEvent` 先 `CancelEvent(旧)` + `ActiveIndex=新` + 刷高亮，**再**调点击回调；`bRepeatClick=false` 时点「当前选中」的页签直接 return。回调里只开窗不切内容，选中态就被直达页签占住了。
- 做法：回调开窗后调 `ButtonGroupController.RestoreSelectWithoutNotify(原页签index)`（11-12 新增，只改 ActiveIndex+高亮，不触发点击/取消回调，不会重开子面板）。原页签 = `Data.selectedActivityId` 所在下标。
- 别用 `AddAnyButtonCheckEvent` 返回 false 拦点击：`TabGroupController` 把 CanTriggerEvent 也接到锁定样式（`AddStyleEvent(defaultLockStyle, base.CanTriggerEvent)`），页签会被画成锁定灰。
- 也别 `SwitchTab(原index)` 切回：会再走一遍回调把当前子面板重开（状态丢失）。

## 模式：活动界面「互动预览」入口复用到新宿主（11-12，星璃老虎机 !5512）
- **做法**：用共用类 `UI/Club/HeroClubQtePreviewEntry`，在宿主刷新时调 `Refresh(宣传CG按钮, 皮肤ID, 相对位置)`，在宿主隐藏时调 `Close()`。范本是 `UISlotMachine.InteractPreview.cs`（约 40 行）。前提：宿主 prefab 里有 `FeatureEntries/BtnPlayCG`（复制源）和 `SetEntry/Text`（字体样式源）。
- **为什么抽成共用**：福箱最早是整段写在 partial 里；第二个宿主如果再复制一份，图标、iOS 审核服屏蔽、关窗清场就要改两处。
- **位置先看实机截图再定**：福箱放在 ▶ 正下方 130；老虎机 ▶ 下方紧贴机身顶沿放不下，改放右侧同排 +170。小窗按钮文案按宿主传 `goTextKey`，「去开福箱」不能带到别的宿主。
- **坑**：
  1. 新建的 .cs 要同时提交 .meta（第一次 push 漏了 `UISlotMachine.InteractPreview.cs.meta`，又补了一个 commit）。
  2. 稀疏 worktree 检出后，`.githooks/*` 会被 LFS 改写。commit 前先跑 `git checkout -- .githooks`，只 add 自己改的文件。

## 待补（这里随项目积累继续加控件模式）
- 价格购买按钮 / 倒计时 / 道具格 等**业务级可复用组件**清单已在 memory `reference_x3_client_new_ui_workflow`。
### 界面元素「显示不出来」三层排查（2026-09-14 挖孔主界面活动名丢失案）
- 顺序固定：①配置字段有没有值（如 `ActvOnline.ActvName`）→ ②代码绑定路径对不对（`Auto_*.cs` 的 GetComponent 路径）→ ③**prefab 节点 `m_IsActive`**。挖孔案三层前两层全对，是 prefab 把 `Root/TopBar/Title` 关了。
- 标准活动顶栏契约（`Activity/UIActvScoreTemplate`）：`txt_title(23,-65,700×80) → Time(23,-105) → txt_desc(23,-165,700×206)` 左对齐一列，右侧留立绘。新活动页顶栏照这个位。
- 解析 prefab 节点树/RT 用 `KB\产出-数值设计\X3_挖孔搬运\05_界面重做静态图\_src2\prefab_parse.py`。

### 活动页文本口径（字体/字号/描边）+ 扒法（2026-09-14 挖孔主界面对齐案）
- **口径（扫 Activity+Public 43 个 prefab 统计得出）**：内置字体（fileID 10102）· 粗体 · 米白 (1,0.96,0.91) · BetterOutline 深棕 (0.27,0.157,0.075,0.78) 距 2~3。数量文本=36 粗 (0.976,0.933,0.843) 描边 3（范本 `Public/UIItemTemplate/txt_count`）；标题=52 粗白+描边 3+金渐变（`UIActvScoreTemplate/Top/txt_title`）；倒计时=32 粗金 (0.937,0.827,0.463) 描边 2。图标下标签按盒宽降到 30。
- **P2 搬来的 prefab 一律要洗**：P2 口径是 25~28 号细字浅蓝无描边，和 X3 页面并排立刻违和。
- **扒法**：遍历 prefab 的 TFWText 组件按节点名分类（label/num）统计 (font,size,style,color,outline) 组合取众数；对齐时**整块克隆组件**（TFWText+BetterOutline+渐变）而不是只抄字号。
- **不开 Unity 改 prefab**：`KB/方法论/tools/x3_prefab_yaml_edit.py`（按 fileID 改字段/重挂父子/换布局组件/新建 Image 节点/加描边，含一致性 check）；改完编译验证 `x3_client_csc_check.py`。
- **布局组件坑**：HorizontalLayoutGroup↔VerticalLayoutGroup 字段集一致，只换 script guid 即可切向；子节点尺寸由子级 LayoutElement 的 Preferred 决定（ChildControl=1、ForceExpand=0 时无 LayoutElement 的子高度=0）；六个入口塞一行先算总宽（RankHud 414+5×132+间距）再定行宽。

### 标准公共入口件速查（别自造）（2026-09-14 起累积）
- **礼包入口** = 嵌套 prefab `Button/UIBtnGift`（170×170，单 Image 168 用 `Activity/img_turntable_icon4.png` 金礼盒圆盘，无文字），标准活动页 `UIActvScoreTemplate/Top/UIBtnGift`。
- **奖励预览按钮**（≠礼包入口，2026-09-14 认错过一次）= `BlackMarket/img_bm_anniu_jiangli.png`（124×124 深棕圆盘+浅棕礼盒）+ 下方 Text `Text_Explore_Troop_Reward_Show` 28 粗描边；范本 `Activity/UIActvExercise.prefab` Root/Animation/Top/Reward，`UIActvIdle` BtnReward 同图。只要图标时引这张 sprite。
- **橙色小标签底板** = `CommonNew/img_cm_anniu3_orange.png`（296×100 橙色按钮板，原 meta 无切片，已补 spriteBorder 30/22 可 Sliced 拉成 180×48 角标）；蓝绿标签底板 = `MechaMain/img_mecha_window_button4.png`。
- **列表分组标题** 口径 = builtin 32 粗 米白(1,0.96,0.91) 描边3（范本 `UIActvHeroSecretList/title`）；右侧计数/说明 = 28 常规 米黄(0.96,0.92,0.81) 描边3（BattlePass txt_desc 同色系）。
- **计数角标（红点数字）** = `CommonNew/img_cm_hongdian.png`（40×40 红圆点）放 46 贴图标右上 + 白色 24 粗居中数字、不描边；用户 2026-09-14 拍板挖孔铲子计数照此，「胶囊+小图标+数字」那种自造样式不要。
- **道具不足→获取途径** = `UIHelper.ShowItemObtain(ItemUtils.NewItemID(cfgId,(int)ItemQualityType.White), needCount)`（先活动窗内礼包 PackType=30，再 Item.ObtainID，再 tips）；接之前**查 Item.ObtainID 指的 ItemObtain 行备注是否本道具**——新道具常抄别人的行当占位（挖孔铲子抄了扭蛋币）。ItemUtils 在 GameCommon 命名空间。
- **查某活动页某按钮用什么图**：ActvOnline.ActvName → ActvType → `ActivityConst` 里的常量名 → grep UI 脚本拿类名 → 同名 prefab → dump 节点 sprite（guid 反查 .png.meta）。别凭图形相似猜。
- **排行入口** = `Activity/ActvRank`（嵌套 prefab，自带榜名+榜首奖励+跳榜）；**属性按钮** = `Button/UIBtnProperty`；**每日礼包** = `Activity/DailyGift`。
- 查法：在标准页 prefab 里 grep `m_SourcePrefab` 的 guid 反查 `*.prefab.meta`，就能列出它用了哪些公共件。

### 现有底图要横向拉宽但没九宫格（2026-09-14 挖孔关卡匾加图标案）
- Simple 类型的底图直接改 sizeDelta 会整体变形。做法：开图确认四边是均匀边框（如 `ActvDigKeys/img_Activity_digkey_title_bg` 336×120 蓝框）→ 改它的 `.png.meta` 的 `spriteBorder: {x:左, y:下, z:右, w:上}`（本次 40/20/40/20）→ Image `m_Type` 改 1（Sliced）→ 再改尺寸。meta 改动要 Unity 重导入那张图才生效；同一张图别处若在用 Simple 拉伸，切片后观感会变，改前 grep guid 看引用。
- 把小按钮塞进匾框：按钮 reparent 为匾子节点、锚右中 (1,0.5)，文字 RT 用 stretch 负 sizeDelta 让出右侧（本次 -110/-55），代码绑定路径跟着改。

### 首次引导 / 按路径换图 两个现成件（2026-09-14 挖孔首关引导 + 特殊地形换皮案）
- **强制点击引导**：直接复用 `Quarantine/UIQuarantineGameGuide.prefab` + 类 `UIQuarantineGameGuide`（`ResourceMgr.LoadGameObjectAsync` 挂到本面板根、SetAsLastSibling、`Init(go)`；`ShowForcedClickGuide(RectTransform)` = 全屏遮罩只放行目标格 + 手指；`HideForcedClickGuide()`；`Destroy()`）。UIMechaSpecialInspect / UIDigKeys.Guide.cs 都这么用，不要再建引导 prefab。首次判定用 `PlayerPrefs` 按活动 id 记。
- **图没登记 DK 想换 sprite**：`ResourceMgr.LoadSpriteAsync(this, "Assets/Res/UI/Spirits/.../x.png", GetCancellationTokenOnHide())`（UniTask，UIIPOAuctionHouse/UICardOpenEffect 同法）；要点=状态缓存不重复加载、序号防慢加载覆盖新状态、OnHidden 重置缓存（面板缓存复用会重建节点）。九宫坑图换皮时两张图的 spriteBorder 必须一致。
- **看 P2 录屏对标**：`ffmpeg -i 录屏.mp4 -vf "fps=1/2,crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=-1:640,tile=7x2" sheet.jpg` 一张接触表看全流程（横屏模拟器录竖屏游戏时裁中间 9:16）。

### 列表行密度口径 + 嵌套公共模板放大法（2026-09-14 挖孔奖励预览案，用户实机拍板）
- **竖屏弹窗列表一屏 6 行左右**是用户认可的密度：1330 高列表区 → 行高 190（含 12 间距）。10 行/屏（行高 86~120）被判「条数太多」。行高定了再等比放大行内元素（本案 ×1.6），弹窗尺寸不动。
- 行里嵌的公共件（UIItemTemplate 等）自身尺寸固定、不吃父级 LayoutElement，要放大**直接给它的容器 RT 设 localScale**（本案 RwRow 1.5），别去改公共模板。
- 角标（当前/特殊状态）贴行的右上/右下角，别放行中段，会和奖励图标抢位。

### 同形换色底板 = 由现役件派生（2026-09-14 挖孔「特殊地形整行橙底」案）
- 要「同一形状换颜色」的行底板/角标底板，别找美术重出，用 `KB/方法论/tools/x3_sprite_recolor.py` 从现役 sprite 派生（保 alpha/细节/九宫边距，meta 克隆换 guid）。青绿深底转橙要 `--hue 0.075 --sat 0.78 --vmul 1.75 --vadd 0.08`，纯 hue 旋转会变褪色棕。
- 行内「状态换底」做法：行首子节点放一张铺满的九宫 Image（Img_RowSpecial）默认隐藏，代码按状态开关；比换行 bg 的 sprite 更不会打扰其它状态。
- 多个角标同挂一角：建一个 HLayout 容器（MiddleRight、ChildControl 关）把角标都挂进去，出现几个自动排几个，不要各自写死坐标。
- ☠沟通歧义：用户说「换个底板」时，「角标的底板」和「整行的底板」是两回事，本案理解反了一次——先指着图确认是哪一层再动手。

### 放大容器后连带自检：代码里写死的子元素尺寸（2026-09-14 挖孔目标槽「两个小红点」案）
- prefab 里把槽/行/卡放大后，**代码运行时生成的子元素**（点阵、角标、进度点）若用了 const 像素值，不会跟着变，表现为「多出两个小点/小方块」。挖孔的 ApplyShapeHint 就是按老 105×70 槽写死 TILE=10。
- 修法：从父布局取真实尺寸（GridLayoutGroup.cellSize / rect）按比例算，夹上下限；别再写 const。
- 自检口令：改完容器尺寸，grep 该界面代码里的 `const float` 与 `new Vector2(` 字面量，逐个问「它依赖容器尺寸吗」。

- 后续遇到新控件模式（弹窗 / 红点 / Tab 页签 / LoopScroll 大列表虚拟化 等）往本文「控件模式库」追加。

## 控件模式：购买按钮点击热区比可见按钮大——先查子节点锚点错位，再考虑收缩透明层（2026-07-09 复盘修正）
- **真根因（大哥定位·养成手册案）**：热区异常大多不是通用按钮固有结构，而是**实例内子节点锚点/中心错位**——本案 UIActvLogin 购买按钮下两个带 raycast 的子节点一个 stretch 锚定 anchoredPosition 飘到(-115,-390)、一个左上锚飘到(-83,-417)，可点区域跟着飘出可见按钮外。**修法=把错位子节点重新居中锚定(0.5,0.5锚+pos归零)**，dev_festival `8cb850ee390`。排查顺序：先解析实例内所有 raycastTarget=1 节点的实际世界矩形，找飘出可见区的，再谈别的。
- 结构知识（仍有效）：`Prefab/Button/UIBtnPurchase.prefab` 根(默认296×100) > `UIBtnCurrency`(0×0拉伸铺满,click监听挂这,UIBtnPurchase.cs L34) > `bg`(0×0拉伸铺满,raycastTarget=1透明层) + `Integral/Bg`(可见金按钮234×68)。正常态热区=296×100 vs 可见234×68(宽26%高47%边距)——这是全游戏一致的设计余量,**别当BUG修**。
- （已回退的临时方案备查）曾给实例 `UIBtnCurrency/bg`(fileID `3227258876961698653`,guid `025111334bf68a74193e621ab963db8a`)加 override sizeDelta(-62,-32)收缩到可见区——治标未中真因,已被居中修复取代(弹窗UIActvLoginChoice两键的同款override仍留在dev_festival,无害)。
- ⚠️连带教训：`C:\x3-project` 是多会话共用仓,**commit前必须现查 `git branch --show-current`**（这次editing与commit间隔中分支被另一会话切到 feature/wc-sf-emote-chest-icon,提交落错分支,靠 `git reset --keep HEAD~1` 摘回+worktree移植）。

### X3 活动入口路由三级机制（2026-07-14 手册推广案沉淀·纯配置定入口）
活动「出现在哪个 HUD」由 ActvOnline 两个字段决定，**不用改客户端代码**：
1. **默认（c15 MainEntrance 空/0 + c38 GroupId 空）**：只进酒馆活动队列（UIActivityNewQueue）。
2. **c15 MainEntrance=1/2**：主城左侧独立入口（UIMainLeftPart.cs:579-599）。1=进入口列表（有红点才显示项）；2=常驻入口（要求活动可打开，如武道挑战 104401/许愿池 102601）。
3. **c38 GroupId=组号**：聚合进 ActvGroup 组入口（表 `ActvOnline__ActvGroup.tsv`：组名 TXT_ActvGroup_MainEntranceName_{ID} + 入口图标 + 顶底边框/页签/退出键全套 DK，现有 100 酒馆福利~143 马戏巡游 40+ 组）——组内活动成页签，一个主城图标承载多活动。
- 选型经验：常驻单活动→MainEntrance=2；同主题多活动→挂现成组或建新组（建组=一行配置+一套 DK）；组入口在「任一组内活动开启」期间显示。
- 🔑**第四种情况：「旁挂数据源活动」——要活动实例存在、但完全不露入口（2026-07-29 马戏庆功宴 101028 实战定型）**。场景=宿主界面（扭蛋机 101027）底部的积分轨道，数据来自一个**独立 AO**（101028），玩家不该把它当独立活动看见。三级机制里**没有"隐藏"这一档**（两个字段都空 = 兜底进活动集合界面），所以要**四件事配齐**：
  1. **`IsOn=1` 必须保住**——🔴 千万别用 `IsOn=0` 来"藏"它：IsOn=0 → 该行不导出 → `CActvOnline.I()` 返 null → `ActivityMgr.OnLoadActivity` 判 cfg==null 直接 `DeleteActivity` 清实例 → 宿主界面 `InitScoreTrack` 拿不到实例 → **整条轨道隐藏**（`UIActvCircusGacha.ScoreTrack.cs` 注释原文："找不到积分活动实例则整条隐藏"）。我为此绕了一圈：先 IsOn=0 防误开 → 进度条没了 → 撤回。
  2. **活动集合界面**（`UIActvMainPanel.cs` ~line 242）：加 cfgID 排除。该文件已有两个同款先例可照抄（NewQueue 活动、三选一礼包）。**按 cfgID 不按 ActvType**——这类活动常复用通用类型（101028 用 ActvType=7 最佳酒馆），按 type 排会误伤同类正常活动（马戏酒馆 10071705 等）。已建可扩展常量 `ActivityConst.DataSourceOnlyActivityCfgIds`，新增旁挂活动往里加 cfgID 即可。
  3. **活动日历**（`UIActvCalendar.cs:87/101/117` 三处 `!cfg.Calendar` 即 skip）：配置 `ActvOnline.Calendar=0`。**这是独立于 ②的第二条链路，最容易漏**。
  4. **主城左侧入口**（`UIMainLeftPart.cs` ~585 `cfg.MainEntrance==0 → continue`）：`MainEntrance` 留空即可，通常无需处理。
  - **配套：让它随宿主活动一起开** = `ActvOnline__ActvGroupSchedule.tsv` 加绑定行（Main=宿主AO / Sub=数据源AO / StartTime=0 / DurationType=2 同窗），服务端 `CreateGroupActivityIds` 在主活动实例创建时自动拉起，**iGame 只需部署宿主活动**。⚠️前提：宿主活动**不能是跨服全局**（CrossServerRank 非空则不触发子活动创建）；且绑定只在**主活动实例创建那一刻**生效，已在跑的实例不会追溯拉起——验证必须 remove 主活动再 add。
  - **旁挂任务直接并入宿主任务列表（2026-09-01 通用化定型；首例=周年寻宝 100602 + 每日豪礼 103902）**：关系统一配在 `ActvOnline__ActvEmbeddedTask.tsv`（`HostActvID / ChildActvID / SortOrder / HideChildEntry`），客户端禁止再写活动 ID 字典；以后任意节日累充只增关系行，不改代码。宿主模板初始化时同时取两边既有活动实例，子行仍绑定自己的 `ActivityId` 与任务 meta（Type39=`CActvKvkTask`，普通任务活动=`CActvTask`），这样进度和领奖请求不会误发给宿主。入口隐藏和宿主红点都读同一关系表；红点递归必须带 `visitedActivityIds` 防自环/互环配置导致栈溢出。刷新必须同时监听 `OnRefreshSubActivityUI` 与整包更新用的 `OnRefreshActivityData`，handler 同时命中宿主/子 ActivityId 后 `RefreshView()`；只监听前者会漏跨日每日重置。子活动必须继续独立部署并保留实例（`IsOn=1`），`Calendar=0` 只负责日历隐藏；本表只是 UI 关系，不能误用 `ActvGroupSchedule` 自动拉起子活动。
- ⚠️ 冒烟点：非常见 ActvType 首次走 MainEntrance=2 或新组，dev 起服点一次验路由（type27+MainEntrance=2 无先例）。
- ⚠️挂新活动进**现有组**前，先查组内活动的生命周期：若组内全是一次性/限时活动（组图标随之消失=设计意图），常驻新活动进组会让组图标复活——老玩家进来看到一堆「已结束」死入口；且专属界面（如 UIMechaActiEntrance）入口 resolve 严格锁 cfgId 不回退，循环替代版活动（如 106005 老服循环转盘,不挂组）不会出现在界面里。评估=①要不要给死入口加循环版 cfgId 备选 ②知会原活动策划（2026-07-14 手册挂海妖猎场组 137 实案）。

### 共享 prefab 多主题换皮 = 视觉件 DK 化 + 空值 fallback（2026-07-14 手册家族案）
一个活动类型多期/多主题共用同一 prefab 时（如 ActvType27 三本养成手册共用 UIActvLogin），别复制 prefab——把**主题视觉件改成运行时读 ActvOnline 的 DK 字段**：
- 排查法：grep 界面 .cs 有无 `SetImageWithDisplayKey`/DK 读取——全无 = 视觉件 prefab 焊死，共用必撞脸（UIActvLogin 实例：banner/面板/宝箱/日历格全焊死）。
- 改法：能复用现成字段先复用（c22 ActvImg=背景、c21 ActvIcon=页签图标、c30 CalendarBg），缺的加新 DK 列（proto 尾部加 tag，Pack2/FinalReward 先例）；OnShown 里 `SetImageWithDisplayKey(img, cfg.XXX)`，**空值 fallback 保留 prefab 原 sprite**（老活动不配新字段=零回归）。
- ⚠️ **prefab 图若只是编辑器预览占位，不属于正式 fallback，刷新前必须先 `sprite=null`**：否则 DK 漏配/失效会把绿幕残边或错误比例的临时图带进正式界面。2026-08-26 至尊套装弹窗实证：3 个 Item 的 `DK_Icon` 为空时，皮肤/头像框直接露绿边占位，横向头衔展示图被塞进方形槽；修法是补齐 Item DK（头衔使用 256×256 道具图标）并在加载 DK 前清占位。是否保留 prefab sprite 的判据只有一个：它是不是产品定义的正式默认态。
- 取舍：中性小件（日历格/按钮）不换省美术；只 DK 化「定调三大件」（banner/主面板/主视觉）。
- ⚠️接线取组件前先看 prefab 该节点挂的是 TFWImage 还是原生 Image（YAML 里 m_Script guid：`fe87c0e1cc204ed48ad3b37840f39efc`=UGUI 内置 Image）——`GetComponent<TFWImage>` 对原生 Image 节点返回 null **静默跳过**（2026-07-14 手册面板实踩：同界面宝箱 TFWImage 生效、面板原生 Image 哑火）；SetImageWithDisplayKey 收 Image 基类，按实际类型取即可。
- ⚠️换图前查目标 Image 的 `m_Type`（prefab YAML）：**1=Sliced 九宫格**——新图必须满幅正置且 meta `spriteBorder` 与图匹配；复制模板 meta 的 border 套在异构图（斜置/大透明边）上=中心切到透明区,渲染成"底板消失"（2026-07-14 手册面板实踩）。快修=trim+resize 满幅+border 清零（等效 Simple 拉伸）；正解=按原图构图出正置满幅新图。
- 换皮件需要**独立于子件调尺寸**时（如底板放大但奖励格不动）：别动共享节点 rect（锚点拉伸的子件会连坐）——**运行时插独立背板节点**：`new GameObject(名,RectTransform,Image)` 挂原节点下 `SetAsFirstSibling()`（画在子件后面），锚满四角+sizeDelta 外扩定尺寸，`raycastTarget=false`，原 Image `enabled=false`；按名字 Find 防重入。零 prefab 改动（2026-07-14 手册面板实用）。
- **🔴运行时换 sprite 的界面若多活动复用同一实例，必须写"还原默认"分支**：只写"有 DK 就换"=切到无 DK 活动时残留上一个活动的皮（2026-07-14 实踩：开过海妖手册再开老英雄手册，宝箱串成深渊皮）。范式=首次进时缓存原 sprite 到字段；`cfg.DK 非空→换新皮`，`空→sprite=缓存原图 + 附加节点 SetActive(false) + 原 Image enabled=true`。DK 化换皮三分支缺一不可：换新/还原/防重入。
- **换皮件美术必须与被替换节点同构（否则多分辨率翻车）**：底板/面板类被 `m_Type=Sliced` 拉伸填 rect，新图若做成「满出血重装饰框」，不同宽高比机型一拉伸=装饰超框/偏移（2026-07-14 手册面板连翻三版）。正解=**照被换图（如 nourish_3 羊皮纸）img2img,保持形状/边距/浅色中心区不变,只换配色+角落纹样**（中性浅底最百搭,跟深色 banner 对比也清楚）；别自造满幅重框。代码侧对应=直接换原节点 sprite（rect 是美术调好的多分辨率安全值），别用"独立背板节点+外扩"去救格式不对的图——那是给错图打补丁,越补越歪。
- 收益：代码只写一次替换逻辑，之后每期新主题=纯配置填 DK key。

### 纯 YAML 克隆 prefab 大子树（无 Unity·2026-07-14 猎场 BtnHandbook 案·97+4 块实证）
给现有界面复制一个同构入口/卡片（如克隆 BtnGrowth→BtnHandbook），比储蓄罐挂件案深一档的做法：
1. **收集子树全部 fileID**：从根 GO 的 transform 递归（transform→GO→m_Component 列表→children），本案 97 个。
2. **fileID 重映射**：全部生成新随机 int64（`random.getrandbits(63)`，查重全文件），复制块文本后正则替换 `fileID: 旧`→新；映射表外的引用天然保留（父 transform、sprite guid 外部资产）。
3. **挂载**：新根 transform 的 m_Father 不动（指向同一父）；父 transform 的 m_Children 列表追加新根；改新根 m_Name 与 m_AnchoredPosition。
4. **⚠️三连坑（本案全踩全解）**：①块头有 `stripped` 后缀与**负数 fileID**，解析正则要 `&(-?\d+)( stripped)?`；②子树内**嵌套子 prefab**（如 RedPointTips 红点）= stripped transform/GO + !u!1001 PrefabInstance 三件套，须整套克隆（PI 的 m_TransformParent 换成映射后的新父），否则新节点 children 引用原实例=双父冲突；③嵌套实例上的 **addedObject**（m_AddedGameObjects/Components 里的 MonoBehaviour）也要克隆一份重指向新 stripped GO，否则两 PI 共享同一附加组件。
5. **完整性校验（收敛判据）**：收集新增块内全部 fileID 引用，悬空集=不在本文件块集∧不带 guid（带 guid=外部资产合法）∧非0——必须为空；外部引用应只剩挂载父 transform。
6. Unity 首开该 prefab 目检一次无 broken（git 可回退）。

## 克隆整套活动界面（UIActvLaborGacha→UIActvCircusGacha 实证，2026-07-17）
- **X3 UI 框架 prefab 不挂 MonoBehaviour**：UI 类运行时 FindByFullPath 按路径绑节点 → 克隆界面 prefab **无需脚本 guid 重映射**（prefab 里没有业务脚本引用），只需：克隆 prefab+meta（新 guid）+根节点 m_Name 改新类名。
- 五件套=主 cs + Item 子类 cs + Auto_ 生成 cs×2（只改类名，字段/节点路径保留=prefab 节点名不动）+ prefab。
- **Identifier 属性值 = CRC32(类名)&0x7FFFFFFF**（生成脚本 Tools/x2-to-x3-migration/scripts/add_identifier_attr.py）；UITypeAutoRegisterGen.cs 不用手加——Editor 反射扫描，真机 build 自动重生成。
- 活动入口显示开关 = Condition 的 GetActivityUIType() 返回 UI 类型（null=hub 不渲染入口）。
- 配套 Entity 层四件：ActivityMeta.<Actv>.cs（Req/Ack/Check/红点）+ TEventType.Activity.cs 事件 + RedPointConfig 枚举 + RedPointEventConfig handler。

## 控件模式：拉伸锚定节点在 prefab 编辑模式下"错位"是正常的（2026-07-17 马戏扭蛋机案）
- **现象**：prefab 里某块内容（如顶部标题栏 Top：标题/倒计时/描述）在编辑视图里跑到画面中下方压住别的元素，运行时位置却正确。
- **原因**：该节点是**上下拉伸锚定**（anchorY 0→1）+ 负 sizeDelta（如 -1317）+ 固定像素偏移——它的实际矩形 = 父节点当时的高度减去固定值。prefab 编辑模式下根节点没有被真实 UIRoot 撑满（隔离模式无 UI 环境画布 / Game 视图分辨率≠设计分辨率），拉伸节点被压扁折叠 → 子元素看似掉到中间；固定尺寸+中心/角锚定的兄弟节点不受影响，所以只有这一块"错位"。运行时根被全屏画布(1640×2560)撑开，偏移量按设计展开 → 位置正确。
- **判定法**：选中该节点看 Rect Transform——若显示 Top/Bottom/Left/Right（拉伸模式）而非 PosX/PosY，就是这个模式，编辑器里的视觉位置不可信，以 Game 视图真实分辨率为准。
- **配套工具**：`C:\ADHD_agent\skills\unity-prefab-tools\prefab_rect_tree.py`——不开 Unity 直接打印 prefab 节点锚定参数/父链/按 languageKey 定位节点（--node / --chain / --key 三模式）。
- **让 prefab 模式显示和真机统一（零改动，2026-07-21 实测有效）**：prefab 隔离画布尺寸跟随 **Game 视图分辨率**——Game 视图分辨率下拉 `+` 新建 **Type=Fixed Resolution** 的 1080×1920，选中后**停掉 Play、重开 prefab** 即正确展开。⚠️两个坑：①**Aspect 比例条目（`1080:1920` 冒号）不管用**——只锁比例、实际像素跟 Game 窗口物理大小走，小窗口高度仍<1317 照样折叠；必须选带 `x` 的固定分辨率条目（`1080x1920`）。②改完分辨率必须退出再重开 prefab（隔离画布在打开时取尺寸）。横屏/小 Game 视图（高<1317）会让 Top 这类负 sizeDelta 节点翻折到画面中间。对照实证：UIActvLaborGacha（克隆源）Top 参数与马戏版完全一致，整个活动界面家族在 prefab 模式下同样表现。工程已配 PrefabUIEnvironment=UIScene.unity 但该场景只有 Camera+EventSystem 无 Canvas，别指望它。
- **别去"修"它**：手动把它拖回"看起来对"的位置反而会把运行时位置改坏。
- **改 UI 元素颜色的正确姿势**：Image 的 Color 是**乘法染色**——白图随便上色，彩图只会越乘越暗/发脏，变不出亮色。要换色=先换 **`NewSprite/Common/WhiteImg/`** 目录的白底图（该目录专为染色设计，如 `Common_frame_QuestionMark_` 白问号、`Common_WhiteImg_TickMark` 白勾；⚠️**没有白图感叹号**，感叹号只有彩色版如 `Spirits/Alliance/icon_notice`）再用 Color 上任意色。马戏案实证：棕金问号钮换白图+染 355B82/986D2E 与标题成套。
- **姊妹现象——节点拖不动**：子节点被父节点的 LayoutGroup/ContentSizeFitter 接管（Inspector 灰字 "driven by ..."），拖了会被吹回。挪整块=拖父节点；调块内间距=改 LayoutGroup 的 Padding/Spacing/Alignment；要脱管=子节点加 LayoutElement 勾 Ignore Layout（少用）。实例：马戏扭蛋机 AutoTrain（自动抽条，HLayoutGroup+CSF）下的 Toggle。
- **通用道具格模板结构（马戏扭蛋机实证，X3 活动界面通用）**：格子=`ItemTemplate/ItemMid/Scale/{Icon(图标本体·代码按道具ID填图)、frameList/Frame1-5(品质框)、HeroIconMask+heroFrameList(英雄专用)、fx(可领取发光)}`+`ItemMid/{Count,Lv}`。改显示哪张图=改配置不改 prefab（代码覆盖 sprite 不覆盖 rect）；调大小动 `Scale` 整体缩。**调格子大小的正确层级（马戏案三轮踩坑定论）**：只动 **ItemMid 的 localScale**（图标+品质框+**数量标 Count+等级标 Lv** 一起等比缩，Count/Lv 是 ItemMid 直属子节点、但不在 Scale 下）；**别动 Scale 节点**——它只套图标+框，动它会让图标单独变大而 Count/Lv 不跟→数字偏小、脱离右下角（本案 Scale 0.8→1.0 就是这个洋相，已退回 0.8）。格子密度另调 GridLayout 的 CellSize。三个约束联动：①CellSize×行数 ≤ 面板可视高（超了第二行探出框，本案 cell120×2=240 超蓝面板~210）②图标视觉尺寸(202×0.8×ItemMid) ≤ CellSize 否则邻格重叠 ③列数用 Constraint=1(FixedColumnCount)+ConstraintCount 锁死，否则按宽度自动塞列（cell 缩小会从 3 列变 4 列）。马戏终值=cell105/ItemMid0.64/Scale0.8/3列居中/列表区488×210。
**编辑器预览多格排版**：Ctrl+D 复制 ItemTemplate 拖进 `Viewport/Content`（挂 GridLayoutGroup，Cell/Spacing/Padding 全在它身上），看完**必删复制品再保存**（运行时按真数据克隆，留着出双份）。**调运行时填充的 Icon 大小**：先给 Icon 塞一张真实道具图当占位（Source Image ⊙ 搜 `icon_global_*`，X3 道具图标库在 `Res/UI/Spirits/ItemIcons/`）+ 眼睛藏掉英雄专用层（HeroIconMask/heroFrameList），按真实观感调；占位图可保存——代码只覆盖 sprite 不覆盖 rect。模板里的 Lv99 头像/555 数量都是占位假数据，别据此判断资产归属（判 X2/X3=查引用面）。**外部改用户在编辑的 prefab（agent 直改磁盘文件）三件套**：①改前 `git diff --stat` 对账，区分用户已保存改动和自己的；②改后比对 HEAD↔当前的 `m_Name` Counter 差集——能抓出用户在 Unity 里**误删的节点**（马戏案实证：用户清视野误删 Cont/BtnBlue 积分入口+Top/GiftEntry 礼包入口，都是代码注册了点击事件的活按钮，靠这招发现）；**误删恢复=子树级 YAML 手术**（马戏案全流程实证）：从 git HEAD 收集目标 transform 子树全部 docs（GO+全组件）→ 追加回当前文件（fileID 引用制，文档顺序无关紧要）→ 父 RT 的 m_Children 按原 sibling index 插回；⚠️fileID 冲突≠一定是坏事——先查冲突 doc 的 RT `m_Father` 是否漂移：用户拖出子节点再删父会留下**孤儿节点**（本案 BtnBlue/icon 被拖挂到 Cont），孤儿=整块回写 HEAD 版并从现父 children 摘除。收尾验证三件：对象总数=HEAD、m_Name 差集空、自己此前的改动仍在；范例实现=`skills\unity-prefab-tools\examples\circus_prefab_batch.py`（三批打包：换图+关层+子树接回）；脚本断言写**目标态**（"最终6层关"）别写动作数（"本次关6层"）——重跑/半程状态下动作数必误报；③**铁律：必须等用户「Ctrl+S 存完 + 退出 prefab 编辑模式」之后才动文件**——只提醒"回去选 Reload"没用（马戏案血案实证：用户 Unity 全程没重载过磁盘，prefab stage 一直拿内存旧态覆盖保存，agent 的换图+子树手术两批改动全被 19:22 一次保存清零）。正确时序=用户存好退出→agent 改文件→用户重新双击打开（现读磁盘）。改完立即回查文件（对象数/关键 guid 计数），发现被盖就别再改，先把用户拉出编辑态。
- **姊妹现象——编辑器里飘着孤立特效/白块**：多半是 ItemTemplate（格子模板）里的功能特效（如 Fx_UI_JiangLiKeLingQu_Glow=奖励可领取发光），代码按路径绑定（如 `ItemMid/Scale/fx`）、运行时克隆到每个格子并控制显隐——**别删别挪**；编辑时嫌碍眼用 Hierarchy 行首的**眼睛图标**（快捷键 H；搜索框搜 `Fx_`/`Particle` 全选批量藏），⚠️两个限制：①别用 Inspector 的 active 勾选框关（会存进 prefab）；②眼睛/H **只影响 Scene 视图**——Game 视图和 Play 运行画面不受它管。另：Scene 里"白色小方块"若不是粒子，先怀疑没指 Sprite 的 Image（渲染成纯白块），可用 prefab_rect_tree 同目录思路搜 `m_Sprite: {fileID: 0}` 反查。
- 顺带：克隆界面的 Top 栏 languageKey 常是源界面遗留（如 Text_HeroUpRoute_Title 编辑器预览显示"天下第一武道挑戰"），运行时代码 mTFWTextTopTitle 等会填真文案，占位文本不用管、节点名别改（Auto_ 按路径绑定）。

- **YAML 手术给现有节点外包一层（如 ScrollRect 包 LayoutGroup 条）必查 Auto_ 全路径绑定（大富翁存钱罐奖励条案实证）**：`Auto_<UI>.cs` 的 `FindByFullPath/GetComponent<T>("A/B/C节点全路径")` 是按**层级路径**绑定的——reparent 插入一层（`Detailed/BoxGroup` → `Detailed/BoxScroll/BoxGroup`）后这些绑定静默返 null → OnLoad 里 `null.AddRefreshBarEvent(...)` NRE → **整个 OnLoad 中断，界面半初始化**（症状分散且看似无关：锁图标不刷新、动态列表一个不生成、事件没注册——其实是同一个 NRE 根因）。修=手术同时把 Auto_ 文件里所有经过该节点的路径补上新层级（生成文件手改与重跑生成器等价）。排查口诀：改完 prefab 层级后 `grep 旧路径 Auto_*.cs`；运行期"多个不相干功能同时失灵"先怀疑 OnLoad NRE。
- **横向滑动条改造·开工工序（大富翁奖励条案 6 轮返工换来的,先于下面配方读）**：①**找参照要"同用途"不是"形似"**——同工程里找一个和你场景一样(静态条 vs 循环列表)且在线上真实工作的实现整块参照;要抄的每个组件先 guid 反查类名读源码确认用途(本案血债:整块抄了 HeroChampionReward 的滚动块,实为 LoopScrollRect 虚拟化列表,裸配完全拖不动,返工 3 轮) ②**事件类功能先画完事件链再动手**——UGUI 拖拽链=raycast命中最上层Graphic→向上找第一个IDragHandler(会被格子 Listener 截胡)→转发只认显式SRFilter;三个相关类(TFWScrollRect/ScrollRectFilter/EventTriggerListener)源码合计20分钟读完,比边猜边试省一晚上 ③改不动时**换思路找最小改动点**(张力终解=关格子图形raycast让事件穿透,根本不碰转发链)。
- **横向滑动条改造配方（挤压→可滑）**：均摊式 HorizontalLayoutGroup（ChildForceExpandWidth=1+子项 0 宽）项多必挤压。改滑动=①子项模板给真实宽(如120) ②HLG 改 ChildAlignment=MiddleLeft+ForceExpandWidth=0 ③外包 BoxScroll 节点(**普通滚动用 TFWScrollRect guid `93998fea94671024680976c492306d00`**,ScrollRect 基类字段+`handleDrag: 1`+`scrollable: 1`;+RectMask2D `3312d7739989d2b4e91e6319e9a96d76`+隐形 raycast Image 当拖拽热区,viewport=自身)。⚠️**别抄 `0f4296fa`=LoopScrollRect(循环列表虚拟化,要 totalCount/数据源初始化,裸配=完全拖不动)**——参照 prefab(HeroChampionReward等)带 m_Horizontal 的多是 loop 列表,盲抄必翻车;`ca6dfd03`=ScrollRectFilter(点击/滑动区分器,配 ClickHelper 的 enableScrollRectFilter 用) ④content 加 ContentSizeFitter(`3245ec927659c4140ac4f8d17403cc18`,HorizontalFit=Preferred) ⑤别忘上一条的 Auto_ 路径同步 ⑥**头号暗坑=拖拽事件被格子吞掉（"完全拖不动"的真因,大富翁奖励条案代码铁证）**：`EventTriggerListener`(ClickHelper,guid 1da2a900) 实现了 IBeginDrag/IDrag 接口——EventSystem 把拖拽发给最近的 handler(=格子)就停,它的转发**只认显式 `SRFilter` 字段**(`if (SRFilter != null) SRFilter.FilterEvent(...)`,无 GetComponentInParent 兜底);格子的监听器可能是模板 prefab 自带(序列化 SRFilter={fileID:0})或运行时挂载(天生 null),两种都中招→事件到格子为止,ScrollRect 永远收不到。**修=克隆/绑定完后代码遍历 content `GetComponentsInChildren<EventTriggerListener>(true)` 把 SRFilter 统一指到滚动节点上的 ScrollRectFilter**(幂等,每次刷新跑);prefab 手术改不了运行时挂载的组件。症状鉴别:完全没反应=事件层(本条)/跟手但回弹=content尺寸/单向=方向或初始位置。**⑦终局定案(张力 3cca315 大富翁滑动正修,两方案对比)**:让滚动区能拖有两条路——a)转发链(给每个格子 Listener 接 SRFilter,运行时遍历接线)b)**穿透方案(张力选型,更干净)=把格子内会挡事件的图形 raycastTarget 关掉(Bg/Receive 等),指针直接命中滚动节点热区,ScrollRect 原生收拖拽,整条转发链不再依赖**;代价=格子自身点击失效(有格子点击需求时只能走 a)。**⑧ChildGroupController 深坑**:它把 gridRoot 容器下**所有子节点**按索引当"项"处理(改名/隐藏),容器里混任何非项节点(Slider/特效)都会被它糟蹋——列表容器要么纯净只放项,要么弃用它改 `WidgetContainer.AddList<T>(模板,容器)` (UIWidgetList) 手动管理;克隆序=**先一次性 Add 够再逐个 BindData**(边绑边克隆会把已绑定的运行时状态深拷贝进新项);UIWidget 子项 BindData 首行 Show()(生命周期)。

## 控件模式：分档积分轨道的"段内进度"填充（2026-07-28 马戏扭蛋机积分条案）
- **症状**：横向档位轨道（一排奖励格 + 门槛数字 + 底部条）的进度条**只在跨档时整段跳一格**，档内加分条不动（总积分数字却是实时的）。
- **根因不是刷新链路，是"段内比例填充压根没实现"**。先排除刷新：阶段积分活动（ActvType=7 单阶段，读 `stageItems[stage].progress`）的加分走 `ActivityMeta.OnUpdateStageSubActivityProgressNtf`（ActivityMeta.cs:2167）→ 末尾 fire `OnRefreshSubActivityUI` → 界面监听它就会每次刷新。**鉴别口诀：数字实时、条不动 = 视觉层没做插值；数字也不动 = 才去查事件监听**（顶层 `progressScore` 走的是另一条 `OnUpdateActivityProgressScoreNtf`:2290，与 stage 分数是两套字段，别混）。
- **X3 标准段内口径（照抄源 = `UIActvBattlePass.BattlePassItem.cs:89-116`）**：`ratio = clamp01((当前分 − 上档门槛) / (本档门槛 − 上档门槛))`。一档一节点的轨道里，把上一档门槛 `prevAim` 沿列表往下传（首档传 0），列表须先按门槛升序排。
- 🪤**X2 搬来的 BlackSlider 模板双层填充语义**：`Img2`(anchor 全拉伸)=**完成段整段亮条**；`Img1`=**进行中段的部分填充**。⚠️**两张都是 Sliced(m_Type=1) 不是 Filled，`fillAmount` 对它们无效**——想当然写 `fillAmount = ratio` 不会报错但毫无效果。
- **查 Image 类型的工具**：`python C:\ADHD_agent\skills\unity-prefab-tools\prefab_rect_tree.py <prefab> --img <父节点名>` 一条命令打出子节点的 Image type/fillMethod/sprite guid + 真实渲染顺序（后者盖前者），不用开 Unity。
- **填充实现选锚点、别选像素宽**：`rt.anchorMin=(0,0); rt.anchorMax=(ratio,1)` 即可，layout 自动按父宽换算，**不依赖运行时 `rect.width`**（首帧 layout 未 rebuild 时宽度可能为 0）。前提=该节点的 pivot/sizeDelta/anchoredPosition 与整段条一致（马戏案 Img1 与 Img2 在 prefab 里本就一致，只差锚点），否则要一并对齐。y 方向也要从 (0,0)-(0,0) 改成 (0,0)-(*,1) 才有高度，不然 sizeDelta.y 是负值 = 高度为负不可见。
- **节点复用池不用清理残留**：`UIWidgetList` 复用时 anchorMax 会留上次的值，但每次 Refresh 要么重设、要么整个 SetActive(false)，幂等安全。
- **视觉尾巴**：Img1/Img2 是两张不同 sprite——马戏案 Img1=`NewSprite/Common/ProgressBar/Common_Bar_Commonly2.png`、Img2=`Sprite/UIMonopolyPigBanck/Images/Common_Bar_Commonly4.png`（同 `Common_Bar_Commonly` 系列的不同色号）。若"已完成段"与"进行中段"色差突兀，把 Img1 的 Source Image 换成 Img2 那张即可，不用改代码。

## 控件模式：**跨 prefab** 搬一整棵子树进「布局组格子」（2026-09-20 挖孔本期大奖 HUD 入口案·纯 YAML 全绿）

§「纯 YAML 克隆 prefab 大子树」讲的是**同 prefab 内**克隆。**跨 prefab**（A 的子树搬进 B）多两类活，都不能省：

**① fileID 发号必须跨两个文件查重。** 只在目标文件里查重不够——源文件的 id 会随克隆块整体带过来，
若新号撞上**源文件**里某个 id，remap 表就会把不该换的引用也换掉。做法 = 把 A、B 两个文件的全部 fileID
先并成一个 used 集合再发号（`set(re.findall("fileID: (\d+)", 两文件))`）。
自检判据两条：**克隆出来的 doc 里不能有任何一个 id 还属于源文件**；**克隆子树内的引用不能逃出子树**
（例外只有根节点的 `m_Father` 指向新父）。

**② 源节点的几何值基本作废，要按目标容器重排。** 典型落差（本案实测）：
源（大富翁 `UIActvVoyage`）是**自由摆位**的 250×242 节点、根节点还带 `localScale 1.1`；
目标（挖孔 `HudRow`）是 **HorizontalLayoutGroup 驱动的 132×169 格**。⇒ 三步归一：
- 根 rect **拍平**成布局组家族形状：`localScale 1` / anchorMin=anchorMax=(0,0) / pos (0,0) / **size (0,0)**；
- **加 `LayoutElement`**（guid `306cc8c2b49d7114eaa3623786fc2126`）填 preferred = 格子尺寸 —— 布局组只认它，
  **子节点自己的 `sizeDelta` 完全不生效**（见 §布局组件坑）；
- 子节点逐个重排进新格；根节点被 scale 过的话，`ButtonScale` 的 `normal/pressed` 也要跟着归一
  （本案 Voyage 的 `1.1→1.045` 改成兄弟口径 `1→0.95`，否则按下去的相对幅度不一样）。

**③ 顺手清掉源节点里的死重和脏值。** 本案三处：源 `CardFrame` 挂的 `LayoutElement` 在两边都是死的
（父节点没布局组）⇒ **不克隆**；所有节点 `m_Layer` 5→**0**（对齐目标 HUD 全部节点）；
源图片里烤着上一个活动的卡面 sprite ⇒ 清成 `{fileID: 0}`，运行时按配置塞。
**「照搬」不等于逐字节照搬** —— 搬之前先问每个字段在新家还成不成立。

**④ 收工必跑独立复核脚本（重新解析写完的文件，不复用写入脚本）。** 本案 10 类 41 项，判据清单可直接复用：
文件完整性（UTF-8 / 无 BOM / 无 CR / 单个尾换行）· 无重复 fileID · 无悬空引用 ·
**`m_Children` 与 `m_Father` 双向一致**（单向查会漏）· 两个容器的成员**与序号** ·
新子树与源**逐节点同构**（class + script guid + 子节点名，扣掉①②③的有意差异）· 无 id 沿用源文件 ·
引用不逃出子树 · 尺寸值逐个对期望 · **代码手绑的每条路径都解析得到** · sprite guid 对得上真实资源 ·
`languageKey` 没丢 · **`git diff --numstat` 的删除行数要能逐条解释**（本案 8 = 1 父级 children + 1 m_Father + 3×2 尺寸）。
范例 = `tmpwork/tiamat_card/audit_prefab_hud.py`（逻辑可抄，常量按案子换）。

**🪤 两个本案踩到的解析坑**：
- **`stripped` doc**：嵌套 PrefabInstance 的成员在宿主文件里长这样 `--- !u!224 &<id> stripped`，
  **没有配套的 GameObject doc**。天真地建 `rect → GameObject` 映射会 KeyError（本案是 `RankHud` 的第 7 个子节点）。
  ⇒ 建映射时按 doc 头是否含 `stripped` 排除，当不透明引用处理，别试图解析它的名字。
- **写入脚本若会 strip 每个 doc 尾部空行**，文件**最后一个 doc** 必然多出一条「只差一个空行」的 diff。
  无语义、但会让「只有预期的 doc 变了」这条断言误报 ⇒ 复核脚本对尾 doc 要按 **strip 空白后比对**。

## Auto_UIXxx.cs 代码生成机制（2026-07-29 摸清，手加节点后必走）

X3 的 UI 绑定是**全路径字符串**（`GameObject.FindByFullPath("Root/Animation/BtnXxx")`），由生成器从 SaveData 产出 `Auto_UIXxx.cs`。**手工在 prefab 加了节点，不重新生成就绑不上**。

**三件套**：
| 件 | 位置 | 内容 |
|---|---|---|
| prefab 节点 | `Res/UI/Prefab/.../UIXxx.prefab` | 节点名决定一切，见下"命名约定" |
| 导出清单 | `Assets/Editor/UITools/SaveData/UIXxx.asset` | `AllData[]` = `{Path, LocalID, CmpData[]}` |
| 生成物 | `Assets/Scripts/UI/Gen/Auto_UIXxx.cs` | 字段 + FindByFullPath + AddListener |

- **`LocalID` = 该节点 RectTransform 的 fileID**（⚠️不是 GameObject 的，填错绑不上）
- `Path` 格式 = `UIXxx/Root/Animation/BtnMarket`（带 UI 名前缀的全路径）
- **重新生成 = `UISaveData.Save()`**（＝校验+模板变量+TrimNodeData+GeneCode）。**别直接调 `Runner.GeneCode`**，会缺模板变量 `${ID}`。
- 一键菜单已固化：`Assets/Editor/UITools/RegenUIAutoCode.cs` → `Tools/X3/重新生成UI代码 (UIActvVoyage/UIActvCrafting)`；换 UI 加一个 MenuItem 即可。

🔑**命名约定（生成器全靠它，理解了就能零改 Auto 文件加按钮）**：
节点叫 `BtnXxx` + `CmpData.Type=EventTriggerListener` → 自动产出 `protected GameObject mBtnXxx;` + `AddListener(..., OnBtnXxxTrigger, out mBtnXxx)`。
**所以流程是：先在业务 .cs 里写好 `OnBtnXxxTrigger` handler → prefab 加名为 `BtnXxx` 的节点 → SaveData 追加条目 → 生成 → 自动接上。** 业务代码先行、生成器后补，中间态想编译过可以手补一行 `protected GameObject mBtnXxx;`（生成时会被覆盖，正常）。

### 🔑 **挪** codegen 节点不用手改 Auto —— 生成器按 `LocalID` 自己修路径（2026-09-20 挖孔图鉴下移案实证）

上面讲的是「加」节点。**「挪」节点（改父级、改路径）是另一回事，而且更省事**：
`Packages/com.tfw.ui-code-generator@0.1.9/Editor/UISaveData.cs` 的 `CheckAndFixData(GameObject newGo)`
**先按 `LocalID` 反查节点**（不是按 Path）；LocalID 找得到但存下来的 `Path` 不一致时，它**直接改写 `nodeData.Path`**，
并弹一个 `EditorUtility.DisplayDialog("提示", "fix node path from [...] to [...]", "OK", "Cancel")`。

⇒ 在 prefab 里把一个 codegen 节点搬到别的父级下面，**`SaveData/UIXxx.asset` 和 `Auto_UIXxx.cs` 都不用手动编辑**，
只要跑一次 UI 代码生成、**弹窗点 OK**，两处一起自动跟上。

- **点了 Cancel / 压根没跑生成** = 那个按钮**点不动**，且只有一条 Error 日志：
  `AddListener child is null! childPath:<旧路径>`（`UIHelper.AddListener` 找不到节点时返回 false + 打日志，**不抛异常**）。
  ⇒ 排查「某个按钮突然没反应、其他都正常」先 grep 这条，它直接把旧路径告诉你。
- 前提是 **`LocalID` 没变**。`LocalID` = 该节点 **RectTransform 的 fileID**，纯 YAML 挪节点（只改 `m_Father` + 两边 `m_Children`）
  天然不动它 ⇒ 这条成立。反之若你是「删掉重建」而不是「挪」，LocalID 变了，就退回按 Path 匹配的老路，得手动对清单。

**推论（新增 vs 移动的选型）**：新增入口节点若不想碰 `SaveData`（例如 Unity 正开着、或想让代码先行落地），
**手绑**即可（`UIHelper.AddListener(type, GameObject, "全路径", handler, out go)`），先例 = `UIActvVoyage` 的纪念卡入口
整套都不在自己的 Auto 文件里。**移动**已有 codegen 节点则反过来——别手绑，交给生成器修路径最省。

### 🔑 改完客户端 .cs 不用等用户点 Unity —— 自己验编译（2026-08-04 限时抢购案实操）

改客户端代码后**别问用户"编译过没"**，两条路自己拿结果：

**① 主动触发重编译并等结果**（不进 Play、不开第二个 Editor）：
```bash
cd /c/x3-project/client
python "../.claude/skills/DebugUtils/scripts/client.py" editors     # 先确认桥连的是哪个工程（多开时必做）
python "../.claude/skills/DebugUtils/scripts/client.py" recompile --timeout 300
# 返回 {success, hasErrors, compilationTime, message}；hasErrors:false = 编译过
```
⚠️ hotfix 程序集重编译 ~120s，**会超单次前台超时 ⇒ 跑后台等通知**。

**② 直接读 Unity 日志拿错误**（用户已经点过编译时最快）：
```bash
grep -aE "error CS[0-9]+" /c/Users/linkang/AppData/Local/Unity/Editor/Editor.log | tail -30 | sed 's/^.*Assets/Assets/' | sort -u
```
本案两次都是这么自己拿到错误的，全程没让用户贴过一行报错。

**🪤 中间态的错误要能认出来**：重写一批文件时，改完 `Auto_` 但业务文件还是旧的 ⇒ 必然报一堆 `CS0103 名称不存在`（旧业务引用了改名/删掉的字段 + `Auto_` 引用了还没写的 handler）。**这是预期，不是写错了**——判据＝报错的符号是否正好落在"我改名/新增的那批"上。别看到红字就回滚。

路由（出自 [[reference_x3_unity_mcp]]）：编辑器批处理→Unity CLI；场景/prefab 操作→CoplayDev Unity MCP；**编译验证/Play 运行时/截图→DebugUtils 桥**。

### 🔑 AI 其实不需要那个「重新生成」按钮 —— 但必须换成路径断言（2026-08-03 限时抢购案实证）

**实测生成物只按路径字符串绑定**，没有 fileID/GUID/InstanceID 之类手写复现不了的东西：
```csharp
mGoXxx      = GameObject.FindByFullPath("Content/Grid");
mTFWTextXxx = GameObject.GetComponent<TFWText>("Top/txt_title");
AddListener(..., OnBtnXxxTrigger, out mBtnXxx);
```
（`SaveData` 里的 `LocalID`＝RectTransform fileID **只在生成器内部**用于校验清单条目指向哪个节点，运行时不参与。）
⇒ **AI 可以直接手写 `Auto_UIXxx.cs`**，功能等价。

**⚠️ 但"手写"本身不是老实现翻车的原因，"路径是猜的且无任何校验"才是。** 框架**静默容错**：`FindByFullPath` 路径写错返回 null 不报错、`AddListener` 只打日志 ⇒ **界面某块空白 + Console 干净 + 肉眼查不出**。
⇒ **手写/改完 `Auto_` 必跑路径断言**（已固化）：
```
python KB\方法论\活动程序开发\tools\x2x3_asset_port.py paths --prefab FlashSale.prefab --from-cs <Auto_.cs>
python ...\x2x3_asset_port.py paths --prefab X.prefab --rel-base Content/Grid/Item1 --from-cs <子件Auto_.cs>
```
`--from-cs` 直接从 .cs 正则抽路径；`--rel-base` 验"相对某节点"的子路径（子件 `Auto_` 用 `mGo.FindByFullPath(相对路径)`）。缺一条当编译错处理，非零退出码。

**代价：跳过生成器＝没有 `SaveData` 清单**（`Assets/Editor/UITools/SaveData/<UI>.asset`）。X3 全项目 1060 个 UI 都有清单，缺了这个 UI 就脱离标准维护流程——下次别人改 prefab 想跑生成器会发现生成不出来，只能手改 `Auto_`。**属交接债，可后置但要记账。**

**🪤 纠正一处旧表述**：`[GameCommon.Identifier(N)]` **不一定是 `BKDR-131(类名)`**。实测 `BKDR-131("UIActvFlashSale")=588322711`（老代码用的正是这个，对得上），但 `UIActvLaborGacha` 实际用 `1732646954` 而 `BKDR-131` 算出 `2049456798` —— **不一致**。规则只是**全局唯一**（重复会在 `ScanUITypes` throw）。用 BKDR-131 生成只是个省事的取值法，**别当成必须**；取完 `grep -r "Identifier(N)"` 确认无碰撞即可。

🪤**改 Unity YAML 的通用铁律**：必须先按 `^--- !u!\d+ &\d+` **切 doc**、再在单个 doc 内替换字段。用跨行正则 `[\s\S]*?` 从文件级抓字段会**跨过 doc 边界改到上游别的节点**（07-29 实测：改 BoxGroup 的 pivot 改到了一个无关 100×40 节点上）。

### 🪤 新加的 Editor 脚本菜单不出现 → 先查落点目录的 asmdef（2026-07-29 实测）

**症状**：写了个 `[MenuItem("Tools/X3/xxx")]`，Unity 里菜单**根本没这一项**（不是灰的，是不存在），也没有明显报错指向它。

**根因**：Unity 对**编译失败的脚本，其 MenuItem 直接不注册、且不会在菜单上给任何提示**。而编译失败最常见的原因是**落点目录有自己的 `.asmdef`，其 `references` 里没有你 using 的那个程序集**。
- 实例：`Assets/Editor/UITools/UITools.Editor.asmdef` 的 references 只有 4 项，不含 `TFWEditor.UICodeGenerator` → 放这儿的脚本 `using TFWEditor.UICodeGenerator;` 编译不过 → 菜单静默消失。
- 对照：`Assets/Editor/` **根层无 asmdef** → 归默认 `Assembly-CSharp-Editor`，引用面最大，项目里能用的工具脚本（`MemoryCardTierPackTool.cs` 等）都在这层。

**动手前的一步**：往 Unity 工程加 Editor 脚本，**先 `find <目标目录> -name "*.asmdef"`**。有 asmdef → 要么往它 references 加、要么把脚本放到无 asmdef 的根层（省事且够用）。

**排查顺序（菜单没出现时）**：① Console 有没有编译错误（**任何一处编译不过，全工程新 MenuItem 都不注册**，不只你这个）② 落点目录 asmdef ③ 才是菜单路径拼写。

💡菜单名尽量跟同目录现有项同语种（该目录全英文就别用中文），否则中文项排序会跑到列表末尾，看起来像"没生成"。

💡**反向利用：MenuItem 出不出现 = 一个零成本的「工程编译通过」验证信号**（headless 改 Unity 代码时很有用）。
无头环境编译不了 C#，改完一堆 .cs 只能干等用户报错。此时**顺手加一个新的 `[MenuItem]`**（哪怕只是个打日志的空方法），让用户看菜单里有没有它：
- **有** → 全工程编译通过 → 你改的所有 .cs 都编译干净（因为一处不过则全部新 MenuItem 都不注册）
- **没有** → 有编译错误，让用户贴 Console

2026-07-29 实测：靠 `RegenUICode_UIActvVoyage` 出现，一次性确认了同批改的 4 个 .cs（UIActvCrafting/Auto_UIActvCrafting/UIActvVoyage/Auto_UIActvVoyage）全部编译通过，省掉一轮"贴报错→改→再试"。

🔴**改了 prefab 层级 → 必须改 SaveData，光改 `Auto_UIXxx.cs` 是半修（2026-07-29 实测踩到）**：
`Auto_UIXxx.cs` 是**生成物**，SaveData 才是真源。手改 Auto 能骗过编译、界面主体也能跑，但会留两个雷：
1. **内部类（列表项 widget）的 `[UINodeDescribe(path:...)]` 也是生成的，手改 Auto 主文件时容易漏**——它指向旧路径，症状是「格子出来了但**数据是空的**」（外层绑定对、内层模板定位不到）。
2. 任何人后续点一次"重新生成"，SaveData 里的旧路径会把你的手改**全部冲回去**。

**正确顺序**：改 prefab 层级 → **改 SaveData 的 Path**（同一节点 `LocalID` 不变，因为 fileID 没变）→ 重新生成。手改 Auto 只能当"让工程先编译过"的临时垫脚。
**一次要改全**：主文件绑定 + 内部类 path + 组件类型变更（本例 BoxGroup 从 `ChildGroupController` 改挂 → SaveData 条目要从 `Name=ChildGroupControllerBoxGroup/Type=ChildGroupController` 改成 `Name=GoBoxGroup/Type=RectTransform`）。**对照同族已改好的界面逐条比 Path/Name/Type 最省事**（本例照抄 UIActvVoyage 的 6 条）。

- **⑨修正 & 补充（2026-07-29 开箱奖励条移植实证）**：
  - **⑥里"无 GetComponentInParent 兜底"已过时**：`EventTriggerListener.Start()` 里有
    `if (enableScrollRectFilter && SRFilter == null) SRFilter = GetComponentInParent<ScrollRectFilter>();`。
    但**仍要显式接线**——`ItemUnitView` 的点击监听是**运行时 `AddComponent`** 的，叠加克隆时序容易漏掉 Start 兜底；
    显式遍历 `content.GetComponentsInChildren<EventTriggerListener>(true)` 逐个赋 `SRFilter` 幂等且确定。
  - 🔴**换列表机制＝责任也跟着换，只搬调用方必翻车**（本轮最贵的一次返工）：
    `ChildGroupController.RefreshChildCount` **自己** `childGO.SetActive(true)`；换成 `UIWidgetList` 后，
    `Add()`/`Add(go)` 内部一律 `widget.Hide()`，**显示责任转移到 item 的 `BindData` 首行 `Show()`**。
    我把调用方从 RefreshChildCount 换成克隆循环、却没给 `BindData` 补 `Show()` → **11 个格子全建好、全绑好数据、全隐藏**，
    表现是"进度条数字正常但一个格子都不显示"，极易误判成数据/绑定问题。
    ⚠️ ⑧里其实已写了"UIWidget 子项 BindData 首行 Show()"——**我没先读这篇 KB 就动手，白跑一轮**。
    **教训：改这类 UI 机制前先通读本节⑤-⑧，它是 6 轮返工换来的。**
  - **迁移自检清单（照抄同族界面时逐项打勾，只比节点树不够）**：①组件级差异（LayoutElement/IgnoreLayout）
    ②HLG 参数（ForceExpandWidth/ChildAlignment）③content 的 `pivot.x=0` ④SaveData 路径 + 内部类 `UINodeDescribe` path
    ⑤`BindData` 首行 `Show()` ⑥SRFilter 显式接线。**本轮六项漏了四项，一项一轮返工。**

## 排查：Unity「疯狂 importing」怎么定位是谁造成的（2026-07-29 实操）
症状=用户报 Unity 一直在 importing 停不下来。**十有八九是 git 操作把工作区批量改写了**（reset / merge / checkout 一个大目录），不是 Unity 抽风。

**诊断三步（从快到慢）**：
1. **`git reflog -10`** —— 一眼看出是不是 `reset: moving to ...` / `merge` / `pull` 干的，以及发生在什么时候。这步最快且信息量最大。
2. **算改写范围＋看类型分布**（git 侧，秒出）：
   ```bash
   git diff --name-only <改写前> <改写后> | sed 's/.*\.//' | sort | uniq -c | sort -rn | head
   ```
   **重点看 mp3 / mp4 / png / jpg 的数量**——音视频和大图是导入耗时的真正大头（本次 398 mp3 + 127 mp4 + 114 jpg，所以格外久）；`.meta` 数量大不必慌，它跟着资源走。
3. **磁盘侧印证**（可选，大仓很慢必须后台跑）：
   ```bash
   find client/Assets -type f -newermt "-2 hours" -not -path "*/Library/*" | wc -l
   ```
   ⚠️ 这条在 x3-project 上会撞 Bash 2min 超时，必须 `run_in_background`。本次 git 侧算 4385、磁盘侧 4075，两者吻合即可确认结论。

**给用户的处置口径**：**让它导完、别中断、导入期间别再切分支或改文件**——中途打断会留半截 Library 缓存，下次可能触发全量重导，更久。若同时还有"要恢复被 reset 的 commit"这类需求，**别在导入期 reset 工作区**，改用 sparse worktree cherry-pick（见 memory `reference_x3_project_repo`），全程不碰工作区。

---

## 🪤 X3 界面"文字全空"头号陷阱：`TXT_` 前缀缺 key 会**静默返回空串**（2026-08-04 限时抢购实证）

`LocalizationMgr.Get()` 的 miss 分支（`client/Assets/TFWCore/Localization/LocalizationMgr.cs:169-184`）**按 key 前缀分两种行为**：

```csharp
if (sCurLangDict.TryGetValue(key, out var value)) return value;
else {
    if (IsTxtPrefix(key)) {            // key 以 "TXT_" 开头
        sCurLangDict.TryAdd(key, string.Empty);
        return string.Empty;            // ← 静默空串，不报错、不返回 key
    }
    else return key;                    // ← 非 TXT_ 前缀才返回 key 原文
}
```

**判读口诀**：
- 界面上看到**裸 key**（`LC_xxx` / `lc_xxx`）＝ 非 `TXT_` 前缀 + key 没落地 → 一眼可见，好查。
- 界面上看到**空白**＝ `TXT_` 前缀 + key 没落地 → **Console 全干净、肉眼查不出**，极易误判成"绑定错了/配置缺行/UI 坏了"。
  `Format(key, args)` 同样中招（`string.Format("", args)` 还是空）。

**⇒ 排查"界面某块没字"的正确第一步**：先把该处用的 key 逐个 `grep -F` 查 `tsv/i18n/Text__Text.tsv`（按 `|` 展开），**别先去怀疑节点绑定**。
本次教训：我为此把 prefab 节点、client/server 配置 md5、`Pack` 行全查了一遍才想到查 i18n，顺序反了。

## 🪤 X2 搬来的界面：道具图必须刷 `ItemMid`，写 `Card/Icon` 无效（2026-08-04 限时抢购实证）

`Tools ▸ X2 Migration ▸ CommonItemShow → UIItemTemplate` 会把 X2 的 `CommonItemShow` 换成 **X3 通用道具组件**
（嵌套 prefab `Assets/Res/UI/Prefab/Common/Item/ItemMid.prefab`，节点名 `ItemMid`，挂 `ItemUnitView`）。

- **X2 原有的 `Card/Icon`、`Card/Value` 不会被删**，仍在 prefab 里，且 `Card` 是**激活态** ⇒ 看着像"图标槽"，
  往它 `SetItemBasicInfo` 写图**不会显示**，屏幕上是 `ItemMid` 的未刷新默认态 ⇒ 现象＝**多格图标全一样**。
- 正确写法（全仓一致，多处可抄）：
  ```csharp
  var itemView = UIHelper.GetComponent<ItemUnitView>(itemGo, "ItemMid");
  itemView.Refresh(endowItemData);   // 另有 Refresh(int rewardID) / Refresh(long id, long amount)
  ```
  参照：`UiActivityCommonRules.cs:480` · `UISlgMeteorWarSettlement.cs:173` · `UIActivitySLGMeteorWar.IAP.cs:312` · `UICardBookRecycleMain.cs`
- ⚠️ **`ItemMid` 有两种形态，别照抄错的那个**：
  - **已转换**（限时抢购/CardBook/流星战）→ 挂 `ItemUnitView`，走 `Refresh(...)`
  - **未转换**（`UIActvCircusGacha`）→ 还是 X2 `CommonItemShow` 结构，绑 `ItemMid/Scale/Icon` 裸 `TFWImage`
  判别＝运行时打 `go.GetComponents<Component>()` 看有没有 `ItemUnitView`（prefab YAML 里查不到——它在嵌套 PrefabInstance 内）。
- `ItemMid` 自带子节点：`Img_icon` / `Img_quality` / `txt_count` / `txt_limit` / `DescArea` / `EffectRoot` / `Received` …

## X3 标准按钮件库（换掉 X2 按钮美术时直接取）

`Assets/Res/UI/Prefab/Common/Button/`：

| 件 | 内部节点 | 用途 |
|---|---|---|
| `button_Payment` | `txt_price` `txt_get` | **IAP 内购钮**（X2 限时抢购 `BtnBuy` 的子节点名恰好同名 ⇒ 换件后绑定路径不用改） |
| `button_PaymentClaim` | — | 内购已购/领取态 |
| `ButtonYellowBig` / `ButtonOrangeBig` / `ButtonGreenMid` / `ButtonBlueMid` … | `icon` `text` `Text` `icon_text` | 软货币/通用钮（`icon`=货币图标，`icon_text`=数值） |
| `Button_Gray` / `ButtonGray2` | `text` `Text` `icon` `icon_text` | 置灰/不可点态 |

⚠️ **X2 Migration 菜单只有 5 个工具，没有"按钮替换"**（只有 `AllianceFlag` / `CommonItemShow` / `Head1` 三个换件工具
+ 多语言键回填 + RTL 清理）⇒ 按钮换 X3 样式**必须手动换件**，换完记得重跑路径断言（子节点名变了）。

## ✅ 改完客户端 .cs 自己全自动验到底（不用用户点 Unity·2026-08-04 打通）

`python .claude/skills/DebugUtils/scripts/client.py`（注意路径在 **`.claude/skills/DebugUtils/scripts/`**，不是 `client/DebugUtils/`）：

```bash
client.py recompile --timeout 300      # 编译，返回 hasErrors
client.py invoke --type "UnityEditor.EditorApplication, UnityEditor" --member ExitPlaymode  --kind call
client.py invoke --type "UnityEditor.EditorApplication, UnityEditor" --member EnterPlaymode --kind call
client.py eval --code "Logic.G.PlayerID"        # 轮询到非 0 ＝ 已自动登录（本地服约 40s）
client.py invoke --type "UI.UIHelper" --member OpenActivityPanel --kind call --args <activityId> false
grep -a "FSDIAG" ~/AppData/Local/Unity/Editor/Editor.log | tail -30
```

**本地工程会自动登录（PlayerID=28297）⇒ 编译→进游戏→开界面→读日志 全程可无人值守。**

坑：
- `eval` 是**迷你表达式解析器**：不支持赋值 `=`、不支持 `!=`。要改状态用 `invoke`。
- `--type` **别带 `, Assembly-CSharp`**（解析不到），写 `"UI.UIHelper"` 即可；Unity 内置类型要带 `, UnityEditor`。
- **`recompile` 不一定退出 Play**：可能在 Play 中热重载程序集 ⇒ `isPlaying=true` 但 `PlayerID=0`（登录态丢了、登录流程不会自己重跑），
  且此时 `EnterPlaymode` 返回 `ok:false`。**要拿干净状态必须显式 `ExitPlaymode` → 等 `isPlaying=false` → `EnterPlaymode`**。
- 诊断里用 `static` 计数器限流（防刷屏）时，**只有域重载才归零** ⇒ 想重复取样必须走上面的退出再进。

## 🪤 prefab 里同名节点不止一个 —— `grep m_Name` 会误判（2026-08-04 限时抢购实证）

`FlashSale.prefab` 里有**两个** `Btn`：根级 `FlashSale/Btn`（幸运抽奖入口，子节点
`icon_text`/`Text`/`Red`）和另一个深层的 `Btn`（只有 `TFWText`）。

- `grep -c "m_Name: Btn"` 只能证明"这个名字存在于文件某处"，**证不了它在你要的那条父子链上**。
- `FindByFullPath("Btn")` 是从界面根按路径走的，取的是根的直接子节点 ⇒ 本例绑对了；
  但**如果你要的节点在深层，光靠名字 grep 就会绑到错的那个**，而且框架静默容错、不报错。
- ✅ **正确姿势**：写绑定前先跑 `tools/prefab_tree.py <prefab> [节点名] [深度]` 解析真实层级
  （它会把**所有同名实例**分别列出来），写完再跑 `x2x3_asset_port.py paths` 逐条断言。
- ⚠️ 嵌套 PrefabInstance 的内部节点**不在父 prefab 文件里**（如 `ItemMid` 的子节点），
  静态解析看不到，只能运行时遍历 `go.transform`。


---

## 坑：人工开着 Prefab 模式时，禁止从磁盘/桥改那个 prefab（2026-08-04 实吃）

**现象**：我用 Editor 工具（`PrefabUtility.LoadPrefabContents` + `SaveAsPrefabAsset`）无头删了 36 个死节点，
用户那边正开着同一个 prefab 的 Prefab 模式且有未存盘改动 ⇒ Unity 弹
`Prefab Has Been Changed on Disk — Keep Changes / Discard Changes`。

**危险在于两个选项都会静默丢东西**：
- `Keep Changes` = 保住编辑器内那份（**不含我的改动**），用户一存盘就把磁盘改动**整个盖回去**
- `Discard Changes` = 重载磁盘（含我的改动），**丢掉用户所有未存盘编辑**

没有"合并"选项。谁的改动更值钱只能人判。

### 铁律（扩展版）
之前那条是「人工操作 Unity 期间禁发 reload 类指令（`recompile`/`AssetDatabase.Refresh`/
`Enter|ExitPlaymode`）」。**这条要扩到资源写入**：

> **人工在 Unity 里编辑某个资源时，AI 不许从任何途径写那个资源** ——
> 桥调 Editor 工具、直接改 YAML、`git checkout` 覆盖，全算。

**正确姿势**：动 prefab 前先让用户**退出 Prefab 模式并存盘**（或明确说"这个我没在编辑"），
再开工。写之前顺手 `cp` 一份到 scratchpad 当安全网——这次靠它才敢让用户放心点 Discard。

---

## 坑：X2 的「换容器切状态」搬到 X3 会切出空白格（2026-08-04 限时抢购实例）

**X2 常见写法**：一个格子里并排放 N 个互斥容器，按状态 `SetActive` 切整块。
限时抢购货架格 = `BoxNormal`（可购）/ `BoxSoldOut`（售罄）/ `BoxClose`（未开启）。

**坑**：这几个容器的**内容并不对等**。`BoxSoldOut` 里**没有道具展示**（没 `ItemMid`）
⇒ 玩家买完切过去，看到一个空格子，连自己买了什么都看不见。X2 那边能忍是因为它另有别的信息补位。

**改法（推荐范式）**：**容器只留一个，状态靠"按钮互斥"切**。
道具展示、限量角标这些**始终在**，只有购买钮在「钻石钮 / IAP 钮 / 灰色售罄钮」之间三选一：
```csharp
var showCd      = soldOut || !inWindow;
var showIap     = !soldOut && inWindow && giftId > 0;
var showDiamond = !soldOut && inWindow && giftId <= 0;
```
副作用是那些弃用容器变成死 UI，**要连节点一起删**（见下条）。

### 顺带：X2 死容器里常有跟主容器**撞名**的节点
`BoxSoldOut` 下也有个 `BtnBuy`，还有个**手拷拍平**的 `BtnSold/Button_Gray`
（名字像 X3 标准件，实际不是嵌套实例，改源件不会同步）。
后果：① Hierarchy 里一眼看去"怎么有两个 BtnBuy"，调尺寸时容易改错那个；
② 排查时按名字搜会搜出双份。⇒ **确认恒隐的容器就整棵删掉，别留着"以后可能用"**。

判断"能不能删"的三步（别凭感觉）：
1. prefab 里 `m_IsActive` 是不是 0
2. 全仓 grep 该绑定字段，有没有**任何一处**把它设 true（只有 `SetActive(x,false)` = 恒隐，可删）
3. 删之前确认框架的 `SetActive` 是 null 安全的（X3 的写法是 `if (go != null && ...)`），
   这样即使漏删绑定也不崩——但**绑定该一起删**，留着就是假绑定，下个人会以为接好了


---

## ★判据：「在 Common/ 公共目录下」≠「是本项目的标准件」（2026-08-04 吃了好几轮）

**事故**：限时抢购三个购买钮换 X3 标准件，我给 IAP 钮挑了
`Assets/Res/UI/Prefab/Common/Button/button_Payment.prefab`。
结果实机上**钻石钮是新图、IAP 钮还是旧图** —— 因为 `button_Payment` 本身就是**搬过来的 X2 件**。

> 根因认知错误：**换皮项目的 `Common/` 公共目录是混装的** ——
> 既有本项目的标准件，也有历次搬运带进来的旧件。目录位置**不能**当作"是标准件"的证据。

### 两条一眼判据（选模板前必过）
| 判据 | X3 真标准件 | X2 残留件 |
|---|---|---|
| **命名风格** | PascalCase：`ButtonYellowBig` `Button_Gray` `ButtonGreenMid` | 小写+下划线：`button_Payment` `button_PaymentClaim` |
| **子节点结构** | X3 自己的一套（如 `Text` + `icon_text/{icon,text}` 两层） | **与 X2 原件雷同**（如 `txt_price`/`txt_get`） |

### 🔴 最该记住的一条：**「子节点名跟 X2 原件恰好一致」是警报，不是便利**
我当时在注释里写的原话是
> "② IAP（button_Payment 子节点名与 X2 原件**恰好一致**，不用改）"

—— 把"省事"当成了运气。**结构雷同 = 大概率同源**。
正确反应是立刻怀疑这个件的血统，而不是庆幸不用改路径。

### 补充验真手段（判据存疑时用）
- 解件里的 `m_Sprite` GUID → 反查资源路径：X3 正式美术只在 `Spirits/`，
  `NewSprite/` 是 X2 残留（详见 memory `reference_x3_aidocs_index`：**看路径不看 GUID**）
- 数引用：把候选件的 GUID 在全部界面 prefab 里数引用数，X3 自己在用的件引用面广；
  只被少数几个搬过来的界面引用 = 可疑
- **最省事的一条**：直接问"这个界面上已经确认对的那个钮用的是哪个件"，照它抄
  （本案最终答案就是 IAP 钮和钻石钮**同用 `ButtonYellowBig`**，用户一句话点破）

### 换模板后必须同步改绑定
不同模板内部结构不同，换完**一定**要改 `Auto_` 里该钮的子节点路径：
```
button_Payment   →  txt_price / txt_get              （X2 结构）
ButtonYellowBig  →  Text  +  icon_text/{icon, text}  （X3 两层结构）
```
本案 IAP 钮的落法：价格进 `Text`（纯文案槽），`icon_text` 整个常隐
（IAP 没有货币图标要显）；X2 的「获得」副文案取消——X3 标准件只有一个文案槽。


---

## ★范式：多状态按钮要「统一」＝**同一个件 + SetGray**，不是去找一个灰件

**需求原话**（2026-08-04 限时抢购）："两个按钮要统一，只是颜色不一样"。

### ❌ 我先走错的两版
| 版本 | 做法 | 结果 |
|---|---|---|
| v1 | 可购=`ButtonYellowBig` / IAP=`button_Payment` / 灰=`Button_Gray` | 三个件不同，尺寸 **472 / 684 / 420** 各异 |
| v2 | 灰态改 `ButtonGray2` | 更糟，灰钮宽度掉到 **260**，切状态时按钮忽大忽小 |

我一直在"给灰态找一个正确的灰色件"，方向本身就错了。

### ✅ 正确做法
**所有状态钮用同一个件、同一个尺寸，"不可用"这个视觉完全靠 `UIHelper.SetGray()` 出。**
```csharp
// 三个互斥状态钮全是 ButtonYellowBig，472×136
SetActive(mGoBuyDiamond, showDiamond);   // 黄：icon_text{货币图, 数量}，Text 隐
SetActive(mGoBuyIap,     showIap);       // 黄：Text 显现金价，icon_text 隐
SetActive(mGoBuyCd,      showCd);        // 同款黄件 + 置灰
UIHelper.SetGray(mGoBuyCd, true);        // 🔴 恒真！见下
```

### 🔴 最容易漏的一步：`SetGray` 必须**恒真**，不能按业务条件给
我原来写的是 `UIHelper.SetGray(mGoBuyCd, soldOut)` —— 于是「即将开卖」态**不置灰**，
显出来是个**看着能点的黄钮**，这正是用户说的"没统一"。

> 判据：**当灰态钮和可用态钮是同一个件时，"灰"是这个钮的固有属性，不是一个业务状态。**
> 只要这个钮在显，就一定该灰。别把它跟 `soldOut` 之类的业务标志绑在一起。

（`UIHelper.SetGray` 范式参考：`ActvWonderSlotItem:70` / `UIActvBattlePassFund:167`）

### 好处
- 天然统一：尺寸/圆角/描边都不可能对不上
- 少维护一个件：不用为每种颜色找/建一个 prefab
- 改尺寸只改一处（三个钮同宽同高）

### 🔑 元教训：选件时**照"界面上已确认对的那个钮"抄**
这轮我查命名风格、查引用数、查 sprite 路径，绕了好几轮；
用户一句"**price 就是对的图**"直接给出答案。
⇒ **有已知正确样例时，先照抄样例，别去做血统考古。**
考古只在"一个正确样例都没有"时才值得做（判据见本文档上一节）。


---

## ★ButtonScale 三连坑：想把 X3 标准按钮「整体调小」怎么改（2026-08-04 绕了很多轮）

X3 的标准按钮（`ButtonYellowBig` 等）身上挂着 `ButtonScale` 组件
（`client/Assets/TFWCore/Script/UIExtensions/Component/ButtonScale.cs`）。
想把按钮整体缩小时，**前两条直觉路都是死的**：

| # | 你会先想到的做法 | 结果 | 为什么 |
|---|---|---|---|
| 1 | 改 Transform 的 **Scale** | ❌ **必被覆盖** | `ButtonScale.OnEnable()` 里有 `actionTarget.transform.localScale = normal;`——**无条件执行**。手改的值一进运行时就被写回组件配的 `normal` |
| 2 | 改 **Width / Height**（`sizeDelta`） | ⚠️ 不被覆盖，但**只缩矩形不缩字** | 字号是子节点 TFWText 自己的属性，跟 rect 无关 ⇒ 钮变小了、字还是原来那么大，直接溢出钮外 |
| 3 | ✅ **改 `ButtonScale` 组件的 `normal` 字段** | 正解 | 它就是 `localScale` 的真正来源，改它等于改整体等比缩放，**字跟着一起缩** |

### 🔴 而正解那条偏偏没法手工批量改
`ButtonScale` **没有 `[CanEditMultipleObjects]`** ⇒ Inspector 里多选会显示
`Multi-object editing not supported`，只能一个一个点。
限时抢购是 9 格 × 3 钮 = **27 次** ⇒ 必须脚本批量。

已固化工具：`X2ButtonReplaceTool.RunHeadlessSetButtonScale`
（无头，一条命令刷完 27 个；同时把 rect 复位成源件原生尺寸，避免"缩放叠在已缩过的矩形上"）：
```bash
client.py invoke --type "Migration.X2ButtonReplaceTool" --member "RunHeadlessSetButtonScale" --kind call   --args "<prefab>" "Content/Grid/Item*/BoxNormal" "Price,BtnBuy,BtnBuyCd" 0.65 1
```
最后一个参数 = 是否把 rect 复位成原生（0/1）。**必须复位**：
否则 `normal=0.65` 会乘在你先前手改过的 rect 上，越调越小。

### 🔴 按钮「点了没反应」先查 ButtonScale 是否被禁用（2026-11-05 节日集卡册·鉴赏家手册返回键 !5220/!5221）
`EventTriggerListener.OnPointerClick` 先跑 `CheckInteractable()`：`checkInteractable=1`（默认）时会检查同节点的 `Selectable`（ButtonScale），要求 `interactable && isActiveAndEnabled`。
⇒ **ButtonScale 组件只要被关掉（`m_Enabled: 0`），这个按钮的 Click 回调就永远不触发**，Raycast 照样能命中、按下也不报错，所以很隐蔽。
- 嵌套底栏 `Common/PanelNew/BottomPublicBtnEmpty`（guid `58fdaa98…`）的 Return/ButtonScale fileID 是 `9171428268901357114`。在 prefab YAML 里搜 `target: {fileID: 9171428268901357114` 并且 `propertyPath: m_Enabled`、`value: 0`，命中的那个界面，底栏返回键就是坏的（UICardBookHandbook 新建时带进了这条覆写，UIWonderTrophy 也有同样的覆写，但它另有 BackBtn，是否受影响未核）。
- 修法：删掉这条覆写（等同于在 Inspector 里 Revert）。不要改成在代码里补监听，监听本身一直在，是交互门禁把点击挡掉了。
- 静态检查脚本思路：对每个 PrefabInstance 取 BottomPublicBtnEmpty 上 ButtonScale 的 m_Enabled 覆写值；对解包后名为 Return 的节点，读它 ButtonScale 的 m_Enabled 和 m_Interactable。

### 排查口径：遇到「我改了某个 Transform 属性但不生效」
**先查这个节点上有没有组件在抢这个属性**，别先怀疑保存/刷新/缓存。
- 抢 `localScale` 的：`ButtonScale`（`OnEnable` 里写死）
- 抢 rect 的：父节点上的 `LayoutGroup` / `ContentSizeFitter` / `GridLayoutGroup`
  （判定：搜 prefab YAML 里 `m_ChildForceExpand` / `m_HorizontalFit` / `m_CellSize` 这些独有字段，
   再把所在 fileID 映射回节点名——纯文件内解析，不用查 GUID，秒出）
- Inspector 里那排「是否导出XXX」开关会**顺带告诉你这个节点挂了哪些组件**，是个快速线索

> 元教训：这轮我一路怀疑"存盘没生效 / 编辑器没刷新 / Play 不热更 / LayoutGroup 覆盖"，
> 全错。真因是**一个组件在 OnEnable 里抢属性**。
> ⇒ 「改了不生效」的第一动作应该是**列出该节点的全部组件**，而不是查存盘链路。

### ⚠️ 别在人家开着 Prefab 模式时写盘（本会话触发了两次）
每次从桥写 `FlashSale.prefab`，用户那边只要开着 Prefab 模式且有未存盘改动，
就会弹 `Prefab Has Been Changed on Disk`（Keep / Discard 两个选项**都会静默丢一边的改动**，没有合并）。
**协议**：写共享 prefab 前先问一句「Prefab 模式退了吗」，或让对方在编辑期间明确告知、AI 这段只读不写。


---

## 坑：从桥改完 `.cs` 后**不能直接 recompile**，要先 `AssetDatabase.Refresh()`

**症状（非常迷惑）**：文件已经改对、`grep` 全仓零引用，但 `client.py recompile` 仍在报
**同一个已删字段**的 `CS0103: The name 'xxx' does not exist`，而且连报两轮。

**根因**：Unity 编的是 **AssetDatabase 里的旧副本**。用外部工具（python / Edit）改完 `.cs`，
Unity 还没把改动收进资产库就被我立刻 `recompile` 触发了，于是它拿旧内容编。

**✅ 正确姿势**：
```bash
client.py eval --code 'UnityEditor.AssetDatabase.Refresh()'
# 等几秒
client.py recompile
```
实测：Refresh 后那次编译只花 **5.68s**（增量），而之前两次白编各花 **96s / 63s**。

**判据 —— 出现下面这组自相矛盾就是它**：
① 报错行号指向的那行，文件里已经不是报错内容了
② 全仓 grep 报错里的标识符 = 0 处
③ 连续两次 recompile 报**完全一样**的错

⚠️ 另一个容易混淆的干扰源：`Editor.log` 里的旧错误行不会被清。
**查"最新一次编译"的错误必须限定日志尾部**（如 `awk 'NR>总行数-4000'`），
否则 `grep ... | sort -u | tail` 会把上一轮的旧错当成本轮的 —— 我也踩了这一下。

---

## 单文件 HTML 发出前：不仅查 DOM `src`，还要查 JS 运行时资源路径（2026-08-07 纪念卡 Demo）

**症状**：HTML 本身体积已有几十 MB、主卡面和视频都能显示，但升级弹窗里的“解锁内容预览”仍出现破图；原目录打开正常，复制到发送目录后必现。

**根因**：静态 `<img src>` 已经内嵌，但 JS 常量仍保留 `_assets/...` 相对路径，运行时再执行 `unlockPreview.src=item.img`。只扫描 DOM 属性会漏掉这类延迟赋值依赖。

**发送前闸门**：

1. 全文扫描 `_assets/`、`./`、`../`、`file:`，不能只查 `<img src>` / `<video src>`。
2. 同时检查 JS 中的 `element.src = ...`、`poster`、CSS `url(...)` 和资源常量表。
3. 单文件交付要求所有运行时资源也转成 data URI；复制到一个没有 `_assets` 的空目录后重新走完整交互流程验收。

纪念卡案实证：4 张专属回忆图仍由 `MEMORY_T1_1...MEMORY_T2_2` 指向相对路径；全部内嵌后，外部 `_assets/` 引用由 4 降为 0，发送版可独立打开。

## 既有 Prefab 用 HTML-to-UGUI 增量加功能区（2026-08-11 纪念卡）

- HTML 是几何与状态契约：先用 `measure_html.py` 读取真实 DOM 边界，再把新增区写成独立增量 `nodes.json`；不要把整张既有 Prefab 反向抄成 spec，也不要凭截图手算坐标。
- 新功能区优先作为既有稳定根节点的直接子覆盖层，例如 `Root/ContentActions`。根对象默认 inactive，运行时确认配置/ID 命中后再开启，可避免旧内容或加载首帧闪出新按钮。
- T1/T2 这类 3/4 按钮差异用同一 `HorizontalLayoutGroup`：高级类型保留四项，普通类型隐藏不存在的“第二卡面”，让 LayoutGroup 自动等分；不复制两套 Prefab。
- Unity 保存 Prefab 后必须做一次“按 YAML document fileID 对比 HEAD”的语义审计。Prefab Stage 保存会顺手归一化本案未碰的字段，甚至改掉粒子 override；验收目标不是 diff 小，而是：旧 document 0 删除、旧 document 只出现预期父子关系变化、新增 document 全属于增量功能区。发现无关变化就逐项恢复，再跑 `verify_prefab.py`。
- 增量 spec 验证既有 Prefab 时，原节点不在 spec 会被报为 WARN，这是预期；放行看 `FAIL 0`，并结合上述旧 document 语义审计，不能只看文本 diff 行数。
## HTML 评审页：竖版主稿必须先保证完整构图（2026-08-10）

- 角色主稿通常是 9:16。评审页的主展示容器优先使用 `aspect-ratio: 9 / 16` + `object-fit: contain` + 四周安全 padding，不用固定矮高度硬塞。
- 首屏气氛图可以叠层，但不能把两张需要评审的主稿互相遮挡；评审态默认“一张完整图”，氛围叠卡只可作为非评审装饰。
- 接近画布边缘的大裙摆、翅膀、光环容易被误判成裁切；所有静态评审图应提供点击全屏查看，lightbox 继续使用 `max-width/max-height:100%` 与 `object-fit:contain`。
- 自包含验收除了查 data URI / 外链 / JS 语法，还要查：旧叠图定位是否残留、每类媒体容器是否明确 `contain`、竖图在桌面和移动断点是否保持完整。
- 用户指定“按已有 HTML 同格式”时，格式包含信息层级和媒体容器契约，不只是颜色字体：应直接复用现有 DOM 骨架与核心 CSS，不在新页另造轮播/舞台式结构。
- 英雄主页主题场景里，不能为了露出更多背景把人物缩成“场景中的小人”：脸与上半身应是第一视觉，角色可比常规全身稿放大约 20–25%，下方裙摆允许延伸到半透明属性面板后方，但头部和肩部不能遮英雄名称栏及两侧功能按钮。

## 已通过 Demo → Unity 先行 → 按真实缺口补 UI（2026-08-11 英雄品质案）

**适用场景**：完整 UI 状态图和交互 Demo 已经通过，下一步要真正落进 Unity；项目里已有大量可复用 Sprite / Prefab，但尚不确定哪些视觉件必须新增。

### 结论

不要走“全界面切图 → 全元素逐项确认 → 全量重出 → 再进 Unity”。默认改成：

```text
通过的完整 UI + 可用 Demo
→ Unity 先搭骨架、状态机和点击链路
→ 反查项目已有 Sprite / Prefab 并先复用
→ 运行时暴露真实资源缺口
→ 仅把缺口交给 UX Skill 功能切图/重出
→ 回填 Unity、截图对照、形成最终正式资源目录
```

功能切图本身就是 **UX Skill** 的能力。主 Agent 只负责整理、定义、归档和装配，不手工裁像素、不预先脑补原子件，也不把底层执行器对外说成另一套业务 Skill。

### 为什么不做全量前置拆图

- 完整游戏界面会稳定切出大量现网复用元素、重复元素和开发根本不会独立引用的碎片。
- 密集界面可能产生组合粘连、缺边、绿边、错字或比例漂移；提前逐件确认会制造“看起来完整、代码实际不用”的假精度。
- 只有进入 Unity、反查 Prefab 与真实 Sprite 后，才能知道程序真正需要的组件边界、状态数量和分辨率。
- 全量重出会放大成本；按 Unity 缺口补图，资源目录最终能与代码引用一一对应。

### 轻前置闸门：Unity 开工前只确认四件事

1. 完整 UI 状态图已通过，作为视觉合同。
2. Demo 的页面、状态机、点击入口和锁/解锁逻辑可用。
3. 必需视频及降级首帧有明确归属。
4. 会让界面完全无法搭建的“屏幕级阻塞资源”已存在；其余元素不做全量前置确认。

### Unity 阶段必须产出“资源缺口单”

每个缺口至少记录：

| 字段 | 说明 |
|---|---|
| 模块 / 界面 / Prefab 节点 | 缺口落在哪里 |
| 已查复用源 | 搜过哪些 Sprite、Prefab、DisplayKey |
| 当前候选问题 | 缺边、粘连、低清、比例错、文字错、缺状态等 |
| 真正需要的完整边界 | 完整按钮、完整入口、完整弹窗或单独 ICON；禁止泛写“切一下” |
| 目标尺寸与状态 | Unity 展示尺寸、锁态/选中态/完成态 |
| 证据 | Unity 运行截图或 Prefab 截图 |
| 优先级 | BLOCK / WARN |

只有缺口单中的条目才送回 UX Skill。UX Skill 初拆结果可以全部保留做备选，但不能提前宣称为“正式资源”。

### 补图与收口

1. 用户确认资源缺口及完整边界。
2. 由 UX Skill 功能切图或重出；主 Agent禁止手工补裁。
3. 新资源回填 Unity，并以运行时截图对照通过稿。
4. 最终正式资源目录只收 Unity 真正引用的新增资源；每项记录源文件、目标 Prefab/节点和状态。
5. 未使用候选、初拆过程件、重复件继续保留在历史输出目录，但与正式入口隔离。

### 两个反例

- **全量前置美术审计**：几十个拆图逐一确认、重出，进 Unity 后发现大半已有项目资源或根本不会独立引用。
- **完全盲进 Unity**：连完整状态图、视频首帧和屏幕级关键资源都没锁，就让开发猜视觉；结果结构做完仍无法验收。

正确姿势是中间态：**视觉合同前置，原子资源后置；Unity 决定真实缺口，UX Skill 定点补齐。**

## 效果 Demo 与 UI 结构 Demo 必须分型（2026-08-12 英雄品质案）

归档和移交前先判断交付类型，不能只看“能不能点击”：

| 类型 | 允许的实现 | 能否直接作为 HTML → UGUI 结构合同 |
|---|---|---|
| 效果 Demo | 完整效果图、透明热点、整屏状态图切换 | 否；只用于确认视觉与流程 |
| UI 结构 Demo | 人物 / 场景是可替换美术层；按钮、入口、弹窗、进度、锁态均为独立 DOM；同一状态源驱动全部页面 | 是 |

海妖皮肤 `AIDocs/siren-skin/siren-skin-ux.html` 是 UI 结构 Demo 的基准：真实状态机 + 调试面板 + UGUI 节点映射。英雄品质案的正确归档方式也应对齐它：

1. `index.html` 放 UI 结构 Demo，作为开发唯一入口。
2. 旧整屏效果版改名 `effect-demo.html` 保留，不删除、不冒充开发稿。
3. 人物、场景、已确认独立 UI 图放 `assets/`；禁止把新增功能区重新烤进整屏图。
4. 必须附机械校验：脚本语法、关键 DOM、资源引用完整性；浏览器能用时再补完整点击链路截图。
5. 归档说明必须明确写“效果参考”或“结构合同”，不能笼统写“最终 Demo”。

## 控件模式：纪念卡升级反馈实战坑（2026-08-12，柳柳案，源=Codex errata 六条）

1. **PreserveAspect 图片的外框/装饰线必须挂根节点外置，不能放框内侧**——图片按比例收缩后框不跟着缩，内侧装饰线（如 CG 底部金线）会被图片边缘吞掉；定稿做法=外框按 Sprite 比例动态缩宽 + 装饰线用根节点外置元素（完整执行单见 KB\产出-本地化与美术\...\柳柳纪念卡_升级解锁反馈_UIUX美化执行单.md）。
2. **切图透明留白会毁横向布局**——方形页签图四周留透明 padding，运行时被 LayoutGroup 按内容宽压成细线；进 prefab 前先裁掉透明边（或九宫格化）。
3. **为状态图标预留的定宽会伤另一状态**——给锁图标永久缩窄文本框，解锁态文字整体偏左；正确做法=锁态/解锁态分别控制文本区 anchor，不共用一套缩窄值。
4. **UI 池化实例的根节点名 ≠ Prefab 类名**——运行时按名字找节点会扑空，按组件类型/引用找。
5. **HTML 视觉稿交付必须附 UGUI 结构合同**（节点层级/锚点/间距数值），只给整屏效果图=程序侧无法落地（对齐 feedback_gui_split_code_vs_prefab 的「节点契约」产出规范）。
6. **本地化文本长度差异必须在弹窗类布局里预留**——纪念卡解锁弹窗本地化文案与底部 UI 重叠；多语言最长串（俄/德）过一遍再定高度。
7. **`Assets/Resources/` 下的卡面不能走 `ResourceMgr.LoadSpriteAsync`**——X3 AssetBundle 收集器明确不把 Resources 主资源打进 bundle；Editor 本地资源模式可能正常，Android bundle 模式会命中 `bundleName is Null` 并退回默认空图。此类资源固定用 `Resources.Load`，或复用已经处理 `/Resources/` 分支的 `AssetRef.ResolveAsync<T>`；若要继续走 `ResourceMgr`，就把静态图迁入有 bundle 标记的 `Assets/Res/...` 并同步 DK 路径。（2026-08-20 霍普金斯卡89 Android 空图定位）

## 控件模式：活动预览入口配置驱动（2026-08-13，航海纪念卡案）

活动里的可选预览入口不要按活动 ID 或卡 ID 写客户端分支，固定拆成两层配置：

1. **活动表只做关联开关**：宿主内容表尾追加 client-only 外键（本案 `ActvVoyage.MemorialCardPreviewID -> MemorialCard.ID`）；`0/空` 隐藏，填 ID 后宿主把同一 ID 传给独立预览窗。
2. **内容表承载可替换资源**：被引用对象表配置预览需要的资源路径（本案 `PreviewFace2ResourcePath` + `PreviewDynamic2AssetPath`），新增活动只填关联 ID，新卡只填资源字段，不扩客户端字典。
3. **显隐检查必须验真实资源**：不能只判断路径字符串非空；图片与视频都要 `Resources.Load` 成功才显示入口，ID 不存在、字段空或任一资源加载失败均安全隐藏。
4. **入口与弹窗共用同一解析器**：宿主入口海报、`CanShow` 和弹窗正文都调用同一个 `TryResolve`，防止“入口能见但点击打不开”或入口图与弹窗卡面不一致。
5. **固定展示态写成模块合同**：本案不做卡面切换，打开即显示并循环播放第二动态卡面；换皮只换配置与资源，不复制界面逻辑。
6. **Prefab 裸显 LC Key 先查当前工程 bytes，不先重做控件**：若 `TFWText.languageKey` 已正确序列化、`m_Text` 为空但运行时仍显示 Key，先用 `rg -a -F '<Key>' Assets/Res/Config/ProtoGen/i18n/<lang>.bytes` 核对当前 Unity 工程的导表产物。Key 不在 bytes = 本地配置产物落后；同步前先逐语言验证新 bytes 是旧 bytes 的严格超集（旧 Key 0 缺失、共有译文 0 改变），再覆盖，避免吞掉并行本地化改动。本案 `Text_MemorialCard_Entry_GrandPrize` 即由此定位。
7. **Editor 安装器写新 `TFWText` Key 时不要依赖 `text` setter**：当本地 i18n bytes 尚未包含新 Key，`label.text = key` 可能把 Key 当普通文本并清空 `languageKey`，重跑安装器就会把硬编码烤回 prefab。做法是先把 `text` 清空，再用 `SerializedObject(label).FindProperty("languageKey")` 直接写序列化字段；翻译真源仍走配置仓，不能用硬编码占位兜底。
8. **活动内高价值预览入口只动提示标，不动主体**：卡片/ICON 主体保持 `scale=1` 且不叠外轮廓动画；只让红色感叹号的 `RectTransform` 沿 Y 轴 `6px`、每段约 `0.55s`、`InOutSine + Yoyo` 往返。首次未查看时循环，点击后立即隐藏；界面隐藏、无效配置或已查看状态必须 Kill tween 并恢复提示标基准坐标。多层 scale + alpha 同时循环会形成相位叠加，肉眼表现为“鬼畜”。
9. **动态预览路径必须与客户端真实落盘路径一致**：本地内置纪念卡视频若实际位于 `Assets/Resources/MemorialCardUpgrade/...`，配置 `PreviewDynamic2AssetPath` 也必须写完整 `Assets/Resources/...mp4`；误写成不存在的 `Assets/Res/...` 时，`RVideoPlayer` 会降级拼出 `http://unknown/res/...`，最终只剩静态海报。验收要同时看 Editor.log 的实际 URL 与 `TryReportPlaySuccess`，不能只看入口已显示。（2026-08-19 霍普金斯卡89实证）

完整接管说明与运行证据：`C:\x3-project\client\AIDocs\memorial-card-preview\README.md`。

## 控件模式：ItemObtain 锚点礼包列表迁移（2026-08-21，马戏节实证）

1. `ItemObtain.ObtainType=10` 的 `Value` 可显式配置多个 Pack ID，客户端必须按该顺序展示，不能只取首个礼包或自行按价格重排。
2. 独立锚点礼包使用 `PackType=30`；已被 `ChainPack.PackList` 引用的 `PackType=11` 必须保留连购语义，只在获得途径列表中展开对应链条，不能为统一类型强改成 30。
3. 跨换皮共用道具（如尼罗航海与马戏航海共用罗盘）先解析原 `ContentID` 活动族；原活动关闭后，再回退到当前开放的同 `ActvType` 活动，兼容“旧活动先开、配完再开新活动”。
4. 新增价格档时同时核对 `Pack`、`Reward` 和 ItemObtain 引用，Reward 主 ID 连续分配；礼包奖励中的活动道具、钻石和 VIP 点数必须逐档反查，不能只验证前端价格按钮出现。

## 控件模式：开启全部奖励汇总弹窗（2026-08-21，马戏开箱实证）

1. “开启全部”弹窗必须绑定真实成功回包，不能在按钮点击时预弹：发请求前仅记录 `useAll` 一次性状态，请求同步失败、界面关闭、回包消费后都立即清理，避免重入或下次单开误弹。
2. 奖励汇总复用现有 `UIItemReceive`，不新增 Prefab；随机奖励与固定 `Product` 共用一份 ItemID→数量字典，重复道具合并后同时作为飞行表现和弹窗数据源，保证表现、展示和服务端结果一致。
3. 弹窗时机放在 `UIResourceFly.FlyGroupItem` 的 `onAllFlyEnd`，保持原开箱动画、资源飞行和背包反馈顺序；用 `WndMgr.Show` 直接展示当前操作结果，避免 `Push` 队列把弹窗延迟到下次开界面。
4. 单次开启保持原流程，不展示汇总弹窗；验收至少覆盖“开启全部成功会弹、单开不弹、请求失败不残留、奖励重复项已合并”。实证：`UIActvCrafting.cs`，ActvOnline `101026` / Crafting `1517` / 消耗道具 `1209`，QA MR `!1543`。

## 控件模式：「这个元素偏小/偏大」怎么定尺寸 —— 找基准，别按倍数猜（2026-08-26 周年福箱套装入口，连返工两轮）

**病历**：福箱右侧「套装」圆形入口，用户两次反馈「偏小」。
第一轮 Icon `76→118`、Frame `108→88`；第二轮 `118→140` / `88→104`（约 +18%）——**还是小**。
根因不是幅度不够，是**没有基准**：每轮都在上一轮数字上乘一个拍脑袋的系数。

### ✅ 定尺寸的三步判据
1. **先找同一张 sprite 在「已定稿界面」里的显示尺寸** —— 那是美术/策划签过字的视觉体量。
   本例：`img_hero_supremeset_icon_skin/_frame/_title` 在套装弹窗 `UIHeroSupremeSetPop` 的
   `BG/SetRows/Row_*/Img_Icon` 里全是 **169×168**，而入口的可见圈只有 104 ⇒ **差 62%**，一眼看出偏小多少。
2. **量源图原始尺寸，确认放大不糊**。本例三张都是 256×256，取 150/202 仍在原尺寸内。
   ⚠️ 超过源图尺寸就是硬放大，会糊 —— 那时该让美术重出，不是继续拉数值。
3. **同区邻居只用来定「层级差」，不要直接当基准** ——
   本例右栏是 套装 / 日志 80 / 跳过 60 / 信息·概率 64，套装是主入口，本就该更大。
   ☠ 我一开始拿 `BtnRandomReward` 150×150 当基准，查锚点才发现它 `anchorMin=(0.5,0)`、x=-405，
   **是左下角的惊喜奖励箱、根本不在右栏** ⇒ **比尺寸前必须先比锚点，同屏不等于同区**。

### ☠ 放大必须连带算碰撞，否则「大了」换成「压住别人 / 顶出屏幕」
圆放大后两头都会出事，改尺寸的同一次就要把位置一起调：
- **横向**：`anchorMin.x=1` 的件，`anchoredPosition.x + Icon半宽 < 0` 才在屏内。
  本例 Icon 202 → 半宽 101，x 必须从 -90 退到 -110（右缘只剩 9px）。
- **纵向**：拿同一锚点、位置最近的兄弟件算间隙。本例底下是 `Middle/Log/BtnLogList`（80×80 @ y=0，顶=40），
  文字底必须 >40 ⇒ y 从 122 抬到 160（文字底 76，间隙 36）。
- 竖向范围要按**每个子件各自的 y 偏移**算，不是按容器算（Icon/Frame 偏 +23、Text 偏 -62）。

### 📍 链路：这个入口的尺寸不在 prefab 里，别去翻 prefab
`SetEntry` 整个节点是 **editor 生成脚本**造的：
`client/Assets/GameMainLogicEditor/HeroSupremeCrafting/FrostCraftingFeatureInstaller.cs`
→ 菜单 `Tools/X3 → Install Frost Crafting Supreme Preview`（可重复执行，只更新布局不重复建节点）。
改完 prefab 会被脚本重写，所以**手调 prefab 会被下次执行冲掉，必须改脚本里的数值**。
同一脚本还管：福箱传说/至尊页签（整组复用 `UIHeroInfo` 的 `AdvanceTab`）、套装弹窗的 `BtnPreview`。
⇒ **遇到「某节点手调完又变回去」，先 grep `GameMainLogicEditor` 下有没有 installer 在生成它。**

### 🔧 别再手写 prefab 解析了：`KB\方法论\tools\x3_prefab_rect_dump.py`
上面三步判据已工具化（这轮我手写同一个 YAML 解析器 4 遍才固化）：
```bash
python x3_prefab_rect_dump.py --prefab <a.prefab> --grep SetEntry --font   # 查它多大/在哪/锚在哪/字号
python x3_prefab_rect_dump.py --prefab <a.prefab> --anchor-x 1 --min-size 40  # 找同区邻居(1=右锚)
python x3_prefab_rect_dump.py --prefab <a.prefab> --grep SetEntry --collide SetEntry  # 算竖向占位
python x3_prefab_rect_dump.py --prefab <a.prefab> --expect "SetEntry/Frame=150,150,0,23"  # 核对真落盘
```
`--expect` 不一致时退出码 1，可直接当把关；重名节点（`Icon` 这种）用 `父/节点` 路径后缀限定。
☠ 内含两个我踩过的坑防回归：比数值必须转 float（`rstrip('0')` 会把 `-110` 削成 `-11`、`150` 削成 `15`，
造一片假不一致）；本地化文本的 `m_Text` 存 key，按中文 grep 找不到，要按节点名找。

### 🤖 这一步不用交给人：agent 能自己跑 Editor 菜单项落盘
`python "../.claude/skills/DebugUtils/scripts/client.py" invoke --type UnityEditor.EditorApplication --member ExecuteMenuItem --kind call --args "<菜单路径>"`
—— 改完 installer 的 .cs 后：`recompile`（必须，否则跑旧代码）→ 等桥重连（域重载会短暂拒连，不是故障）
→ `ExecuteMenuItem` → 用上面 `--expect` 核对。全链路与四条铁律见 memory `reference_x3_unity_mcp.md`
§「Agent 自己跑 Editor 菜单项」（含 `hasErrors` 是粘滞标志、Editor.log 1.5GB 要用 delta 法读两个坑）。

### 保留原有的比例约束
`Icon / Frame = 1.346`（人物图带较多透明边，视觉尺寸必须大于外框，否则是「小头像套大圈」）——
放大时两个数一起按这个比例走，别只动一个。

## 运行时开任意界面：绕开 feval 端口，用 `EvaluationService.Evaluate` 静态方法（2026-08-27 海妖皮肤界面实证）

需求形态：「帮我打开 XX 界面看一眼」。三条链路各有边界，按下面顺序挑：

| 链路 | 能做什么 | 卡在哪 |
|---|---|---|
| Editor 桥 `client.py invoke`（21891） | 读/写成员、调静态与实例方法、`invoke-chain` 链式取值 | **不支持泛型**（`WndMgr.Show<T>`）、**不支持 `new`**；`eval` 的表达式解析器更弱（`==`/括号分组/`new` 全不行） |
| `probe.py` / `feval_runtime_debug.py`（9999） | 完整 feval：`new`、泛型、私有字段 | **依赖运行时 feval TCP 服务**；实测 Play 重启后 9999 常常不再监听，`--no-console-fallback` 直接失败 |
| ★ **桥 + `TFW.Feval.EvaluationService.Evaluate(string)`** | **feval 的全部能力，但只需 Editor 桥** | 无（`Evaluate` 是静态方法、参数是字符串，桥能直接调）——游戏内 GM 控制台走的就是它（`GMDebug.cs:107`） |

```bash
E(){ python client.py invoke --type "TFW.Feval.EvaluationService" --member Evaluate --kind call --args "$1"; }
E "var d = new UI.UIMechaSkinData()"        # 构造 UIData
E "d.mechaCfgID = 40011001"                 # 字段赋值（实测生效）
E "d.mechaCfgID"                            # ★必须回读确认：feval 对集合索引赋值是静默 no-op
E "UI.WndMgr.Show<UI.UIMechaSkin>(d)"       # 静态泛型 Show
E "UI.WndMgr.Hide<UI.UIMechaSkin>()"        # 换参数前先 Hide，让 OnShown 重跑
```
- 返回值形如 `{"WithReturn":true,"Value":...}`，`Value` 才是表达式结果。
- 变量（`var d`）在同一进程内跨多次 `Evaluate` **持续有效**，可以分步构造。
- 截图验：`UnityEngine.ScreenCapture.CaptureScreenshot(<绝对路径>)`（见 [[reference_x3_local_config_verify_chain]]）。

### 先读代码定"能不能直开"，两种情况别混
1. **入口在、只是没打开** → 走真实入口。海妖主界面就是这种：底部菜单 `OnBtnMechaTrigger` → `UIHelper.GoToFunction(FunctionType.SirenMecha /*1096*/, true)`
   一条 invoke 就进（枚举要写全名 `GameCommon.Const.FunctionType`，写错命名空间报"无法解析类型"）。
2. **入口被 feature flag 关掉** → 只能直开。`UIMechaSkin`（海妖皮肤）的唯一入口是 `UIMechaInfo` 的 `BtnSkin`，
   而 `UIMechaInfo.cs` 里 `private const bool SKIN_ENTRY_ENABLED = false`（注释：本版本海妖皮肤不上线）
   ⇒ 游戏里点不到，必须按它 handler 的原样参数直开（`WndMgr.Show<UIMechaSkin>(new UIMechaSkinData{mechaCfgID=...})`）。
   **判据**：grep 到「唯一入口」注释 + 一个 `const bool` 开关 = 别再找路径了，直开。

## 批量请求 + 跳过动画的状态闭环（2026-08-27 大富翁实证）

适用形态：一次请求执行 x1/x5/x10/x50，正常模式逐步播表现，勾选后直接展示服务端终态，并在末尾只弹一次汇总奖励。

1. **跳过的是表现，不是状态链**：回包若先发“开始表现”事件、后写最终状态，跳过分支必须等最终刷新事件再定位；定位时同时更新角色坐标和内部逻辑索引。终态刷新要有 `playAnimation=false` 入口，不能复用会无条件 `PlayStepDown()` 的普通刷新。
2. **奖励弹窗只吃服务端权威总表**：不要从逐步表现结构聚合奖励。逐步结构可能按格子 ID 覆盖同键（典型：跨圈奖励和最终落 1 号奖励格共用 key），造成客户端少报；用 ack 中实际发奖使用的 ItemID→数量总表，再映射到 `UIItemReceive`。
3. **请求、表现、弹窗三份状态要隔离**：成功发包立即设 in-flight + 输入 mask，回包释放 in-flight，表现结束释放 mask；延迟到进度动画后再弹奖励时先把本次奖励做独立快照，避免下一次请求覆盖共享字典。
4. **可选跳转入口按目标是否存在决定显示**：预览弹窗的“前往获取”用可空回调控制显隐；当前档期没有对应礼包时传 null，避免关闭预览后静默无窗口的死入口。
5. **批量次数复用现役下拉组件**：`TFWDropdown` 选项只表达倍数（x1/x5/x10/x50），主按钮文案动态显示“探索{0}次”；服务端仍需校验 `num>0` 和消耗数量，客户端不硬编码多次协议循环。
6. **从别的界面复制 Dropdown 后先清模板状态**：文本型选项要关闭 Item 下残留的静态 `Icon`，并恢复 Template / Viewport / Content / Item 的非零尺寸；若入口贴近屏幕底部，Template 用底部 pivot 向上展开，避免覆盖底栏。
7. **HorizontalLayoutGroup 开 `ChildControlWidth` 时每个固定宽子项都要有 `LayoutElement`**：少一个就会按零宽参与布局，表现为下拉选择器或按钮互相遮挡；主按钮、选择器分别给 preferred width，再关闭 `ChildForceExpandWidth` 并显式留 spacing。
8. **批量档位默认选“当前资源可覆盖的最大档”**：档位升序保存，进入界面时从高到低找第一个 `itemCount >= tier` 的档位；不足最低档仍落 x1 并用红色消耗提示。默认判断只放在界面初始化/重置，库存变化事件只刷新数量与颜色，避免玩家手动切档后被资源回包强制抢回。

验收最小集：跳过一次→取消跳过继续探索（路径从新终点起算）；跨圈且最终落 1 号奖励格（弹窗总数等于服务端发奖总表）；慢回包连点（只发一包）；无礼包档期（不显示获取按钮）；默认档边界 0/4/5/9/10/49/50；手动切档后触发库存刷新不改选择；Unity forced recompile `hasErrors=false`。

## 控件模式：复用购买按钮显示长状态文案时，`ContentSizeFitter` 会让 Best Fit 失效（2026-09-01 闪购实证）

症状：短价格正常，英文 `On Sale Soon` 等长状态文案却比按钮底板左右多出几像素；三个同款格子会稳定复现。

根因：`UIBtnPurchase/UIBtnCurrency/bg/title` 同时挂了 `ContentSizeFitter(HorizontalFit=PreferredSize)`。赋长文本后 RectTransform 先被 preferred width 撑大，Best Fit 面对的是“已经变宽的文本框”，所以不会缩回按钮安全区。

修法：不要改通用 `UIBtnPurchase.prefab`，只处理复用为静态状态钮的实例：

1. 关闭该标题实例的 `ContentSizeFitter`；
2. 标题 RectTransform 改为四边拉伸，`sizeDelta.x=-32`（左右各 16px 安全边距）；
3. 保留 Best Fit，并给合理区间（本案 `22~46`），避免把多语言缩成不可读的小字；
4. 只收文字安全区，不缩按钮、不缩货架、不缩整屏。

判据：看到“Best Fit 已开但文字仍超框”，先查同节点是否有 `ContentSizeFitter / LayoutElement / LayoutGroup` 在反向改 RectTransform；不要直接再降固定字号。

## 控件模式：「奖励图标点了没反应」头号原因＝`ItemUnitView.showTips` 被 prefab 覆写成 0（2026-09-07 弹弹乐阶段奖励实证）

`ItemUnitView.Awake` 里**无条件**挂 `AddListener(EventTriggerType.Click, gameObject, OnClickIcon, true)`，
`OnClickIcon` = `onClick?.Invoke()` 然后 `ShowTips()`；而 `ShowTips()` 第一行就是
`if (!showTips || tempIDValView.CfgID <= 0) return;`。
⇒ **代码没给 `onClick` 接线的纯展示格，一旦实例上 `showTips=0`，点击就是 100% 零反应**——不报错、不打日志，
看着像「没做点击」，很容易误查成代码漏接监听。

**排查一条命令**（别去翻代码找监听）：

    grep -n "propertyPath: showTips" <界面>.prefab

命中行的下一行 `value: 0` 就是它。实测 `UIActvMarble.prefab` 全文件**只有一处** showTips 覆写，正好在
`Root/Main/TaskReward/Detailed/BoxScroll/BoxGroup/Item/UIItemTemplate` 上、值 0 ⇒ 底部阶段奖励整排点不动。
⚠️ `showTips=0` 本身是项目常见的**有意配置**（`UIActvCrafting` / `UIActvLuckyWheel` / `UIActvHeroUpRoute` 都有），
所以不能一见 0 就判 bug —— 判据是「这个格子期望不期望点开道具详情」。

**顺带一个容易误判的点**：弹弹乐 `TaskReward` 那排**设计上就没有领取交互** —— 档位奖励由服务端
`SettleMarbleTask` 跨档自动发（`RefreshTaskProgress` 注释写明，`Receive` 只表示「已达成已发放」、`Red` 恒隐藏）。
用户报「点不了」时先分清他要的是**领取**（不存在，别去加）还是**道具详情气泡**（就是 showTips）。

**分工**：这属 prefab 覆写，按 [[feedback_gui_split_code_vs_prefab]] 出节点契约给客户端改，AI 不动 prefab。

## 控件模式：给「某一格道具」加高亮 / 光效 / 自动居中 —— 三件都能纯代码做，别急着开美需或改 prefab（2026-09-07 弹弹乐阶段奖励实证）

需求原话：「这个阶段奖励的框体能不能加一个高亮，然后加一个配置每次进来自动定位到它居中」。查完三条现成通道：

### ① 光效：`ItemUnitView` 自带品质光效通道（零美术、零 prefab）
`ItemUnitView.showQualityEffect`（默认 false）→ `Refresh` 内 `EffectCacheViewHelper.AddEffectRoot(iconImage.transform)`
**运行时**建根节点 → `UIHelper.SetQualityEffect(root, quality)`（`UIHelper.Item.cs:651`）→
按品质取 `DK_Fx_UIGoods_quality_green / blue / purple / orange` 加载。
⇒ 想给任意一格挂光效：`itemView.showQualityEffect = true` 再 Refresh；或直接
`root.CheckAddComponent<EffectCacheViewHelper>().LoadEffect("<任意已注册特效DK>")`。
**特效根是运行时 AddComponent 出来的，prefab 里不需要预埋节点。**
项目现成 UI 特效在 `Assets/Res/Effect/Prefabs/UI/**`（`Fx_UI_*`，含 `*_Glow` 一族），要换别的直接换 DK。

### ② 底框：档位底框 `img_ui_turntable_bg7.png` 是**共用件，禁止改原件**
88×104 RGBA，被 **UIActvCrafting / UIActvHeroChampionRoad / UIActvHeroSecret / UIActvHeroUpRoute /
UIActvLuckyWheel / UIActvMarble** 至少 6 个界面引用。
⇒ 要「强化版底框」只能**新增变体**（如 `img_ui_turntable_bg7_focus.png`）+ 注册新 DK，代码按条件换 sprite；
改原件＝一次性把 6 个活动的所有档位框都改了。
**判据（动任何 UI 图前先跑）**：`grep -rl "guid: <该图meta的guid>" --include=*.prefab client/Assets/Res/UI/Prefab`
—— 命中 >1 个 prefab 就只能新增，不能原地改。

### ③ 自动定位：`ScrollToCell` 只对 LoopScrollRect 有效，普通 ScrollRect 要自己换算
`ScrollToCell / ScrollToCellWithinTime` 是 **LoopScrollRect**（循环列表）的 API。
弹弹乐阶段奖励这种「HorizontalLayoutGroup + 运行时克隆项」的**普通 `TFWScrollRect`** 上没有它。
范式抄 `UIWorldMap.WorldNews.cs: ScrollNewsToIndex`（纵向版）：
```
Canvas.ForceUpdateCanvases();
LayoutRebuilder.ForceRebuildLayoutImmediate(content);
var range = content.rect.width - scrollRect.viewport.rect.width;   // 横向版
// 目标项中心 → normalizedPosition，居中而非贴边：减去半个视口
scrollRect.horizontalNormalizedPosition = Mathf.Clamp01((itemCenterX - viewport.rect.width * 0.5f) / range);
```
☠ 必须先 `ForceUpdateCanvases + ForceRebuildLayoutImmediate`，否则运行时克隆出来的项 rect 还是 0，算出来恒 0。
☠ 定位只在**打开界面/首次刷新**做一次，别放在每次 Refresh —— 否则玩家手动滑走会被拽回去。

### ④ 配套配置：指「哪一档」要用**道具 ID**，不要用档位下标
同日实证：往 `TaskTargets` 中间插一档（新增 80000）就把它之后所有档位的 Index 顺移了。
若配置写的是下标，插档当天就错位且**无任何报错**。⇒ 配「道具 ID」，代码去奖励组里反查它落在哪一档。

### ⚠️ 上面那条 showTips 结论的**订正**（2026-09-07 晚，同日自我推翻）
「弹弹乐阶段奖励点不动 = prefab 里 showTips 被覆写成 0」这个定性**对本机现象成立、对 dev_festival 不成立**：
`origin/dev_festival` 上已有提交 **`76f1847370b`「庆典弹弹乐：累计奖励改为手动领取，奖励道具支持查看详情」**，
`RefreshTaskRewardItems` 里加了运行时赋值：
```csharp
itemView.showTips = !canClaim;                      // 可领时关 tips 让 onClick 独占
itemView.onClick  = canClaim ? OnClickTaskRewardItem : null;
```
⇒ **代码在运行时覆盖了 prefab 的 showTips**，dev_festival 上那排既能领取也能看详情，prefab 那个 0 是死值、无影响。
用户本机看到「点不动」的真因是**本机客户端代码落后 61 个提交**（主工作区常年停在别人的分支上）。

**通用教训（比原结论更值钱）**：报「某个交互没做/坏了」之前，**必须确认本机客户端代码与目标分支的差距**
（`git rev-list --count HEAD..origin/dev_festival`）。配置侧我已经养成「先重拉 tip 再定性」的习惯
（[[feedback_x3_reread_tip_before_diagnosing]]），**代码侧同理，而且更容易忘**——
配置有导表/日报兜底，代码落后没有任何提示。
⇒ 判 UI 交互问题的顺序：① 本机代码落后几个提交 → ② 目标分支上这段代码现在长什么样（别读本机的）→ ③ 才轮到 prefab 值。
`showTips` 那一节的排查法本身仍然有效（作为**没有运行时赋值**时的头号原因），只是别再拿弹弹乐当活例子。

### ⑤ 光效「太浓/遮挡」怎么调 —— 别指望换品质色档（2026-09-07 弹弹乐实机反馈后实测）
`UIHelper.SetQualityEffect` 那四档 `DK_Fx_UIGoods_quality_green/blue/purple/orange`
**是同一个特效换色**：四个 prefab 都是 **731 KB / 6 个粒子系统**，一个模子出来的
⇒ 换档只改色相，**压不下浓度**。要真变淡只能换更轻的现役件。

**判浓淡的土办法（不用开 Unity）**：
```
stat -c%s <prefab>                     # 体积
grep -c 'ParticleSystem:' <prefab>     # 粒子系统个数
```
**已量过的浓度梯队**（`Assets/Res/Effect/Prefabs/UI/**`，都已注册 DK）：

| DK | 体积 / 粒子系统 | 观感 |
|---|---|---|
| `DK_FX_ui_icon_circle11_com` | **8 KB / 2 个** | 最淡，本来就是给图标用的细圈光 |
| `DK_FX_ui_icon_circle11` | 238 KB / 2 个 | 中间档 |
| `DK_Fx_UIGoods_quality_*`（四色） | 731 KB / 6 个 | 最浓，会盖住图标 |

⇒ **把"用哪个特效 DK"做成配置位**（本次＝`ActvMarble.DK_TaskFocusFx`），调浓淡就是改一格 tsv +
重喂 bytes，不动代码不动美术；代码里只留一个"留空则兜底"的默认值。
这条是"配置位比硬编码值钱"的实证：用户实机看完说太浓，从反馈到改完 2 分钟。

### 🔴 订正上面 ⑤ 的浓度梯队：`FX_ui_icon_circle11_com` 是**空壳**，不是"最淡"（2026-09-07 晚实测打脸）
我按"prefab 体积小＝光效淡"挑了它（8 KB），换上去**什么都不显示**。
真因：它只有 1 个 GameObject、**0 个 ParticleSystemRenderer、0 个材质** —— 8 KB 的含义是"空"不是"淡"。

**判特效 prefab 能不能用，看渲染器和材质，不看体积**：
```
grep -c 'ParticleSystem:'          <prefab>   # 粒子系统数
grep -c 'ParticleSystemRenderer:'  <prefab>   # ★ 0 = 空壳，一定不显示
grep -c 'm_Materials'              <prefab>   # ★ 0 = 没材质，一定不显示
```
| prefab | 体积 | 粒子系统 | 渲染器 | 材质 | 可用 |
|---|---|---|---|---|---|
| `FX_ui_icon_circle11_com` | 8 KB | 2 | **0** | **0** | ❌ 空壳 |
| `FX_ui_icon_circle11` | 238 KB | 2 | 2 | 2 | ✅ 淡（约品质光效 1/3 密度） |
| `Fx_Ui_Compass` | 240 KB | 2 | 2 | 2 | ✅ 同量级备选 |
| `Fx_UIGoods_quality_*`（四色） | 731 KB | 6 | 6 | 6 | ✅ 最浓 |

### ☠☠ `EffectCacheViewHelper.AddEffectRoot(x)` 的层级语义 —— 传错节点＝光效被盖住（同日实测）
它在 **x 的父节点**下建/取 `EffectRoot`，并 `SetSiblingIndex(x的下标 - 1)`
⇒ **特效渲染在 x 的后面一层**。
- 传**不透明底框**（弹弹乐的 `Bg` 是块实心深色圆牌）⇒ 光效整个被盖住＝**隐形**，
  而且挂点、DK、配置全是对的，静态检查一路绿，极难定性。
- 项目自己的用法（`ItemUnitView`）传的是 **`iconImage.transform`**（道具图标）
  ⇒ 落在「图标之后、底框之前」，表现为图标周围一圈光。
⇒ **挂光效一律传图标节点**（弹弹乐＝`UIItemTemplate`），别传底框。

### ⑥ 共用件已抽出（2026-11-02 黑五福箱皮肤档聚焦，分支 `feature/bf-crafting-skin-focus-20261102` c0a8ff10eaa，**本地未推/待实机**）
- `UIHelper.Activity.cs`：`SetRewardTierFocusFx(bg, isFocus, fxDk)`（特效根摆到 Bg 之后、图标之前 + 非聚焦关残影）/
  `ScrollHorizontalToCenter(scrollRect, content, target)`（ForceRebuild + 世界坐标换算居中，不依赖子项锚点）/
  `GetRewardHeroSkinID(rewardID)`（UseEffect=22 + HeroSkin 反查）+ 常量 `DK_REWARD_TIER_FOCUS_BG/FX`（=Marble 8501 取值）。
- 弹弹乐/转盘已改调共用件；福箱 `UIActvCrafting` **零配置**：阶段奖励组里第一档含英雄皮肤的即聚焦档（1017/1018=5000、1020=4000；其余组无）。
- 底框原图 `img_ui_turntable_bg7` 无独立 DK ⇒ 格子复用时非聚焦还原靠 OnLoad 缓存 prefab 原 sprite（必须在任何 BindData 前取）。
- 已领后保留高亮（同弹弹乐）；注意转盘 `UIActvLuckyWheelBoxSlotItem` 的皮肤档特效是**已领即隐藏**，两套口径不同。
- worktree 稀疏检出提交要带 `/scripts/`（pre-commit 调 `scripts/check_video_assets.py`），提交信息须 `X3NEW-`/`X3-` 前缀。

### ★「UI 元素不显示」的四层取证法 —— 别猜，问运行中的 Editor（2026-09-07 全程实操）
桥＝`C:\x3-project\.claude\skills\DebugUtils\scripts\client.py`（`editors` 先列可达 Editor）。按序取证：

| # | 查什么 | 命令 |
|---|---|---|
| 0 | **在不在 Play** | `invoke --type UnityEngine.Application --member isPlaying --kind get` —— 不在 Play 后面全白查 |
| 1 | **编译过没** | `recompile` → 看 `hasErrors` |
| 2 | **配置读到没** | `invoke-chain --type "GameCommon.Cfg.C<表名>, GameMainLogic" --steps "I:call:<ID>" "<字段>:get"` |
| 3 | **DK 解析到没** | `invoke --type TFW.DisplayKeyExtension --member ToDisplayKeyAssetPath --kind call --args DK_xxx --arg-types System.String` —— 返空串＝解析失败 |
| 4 | **节点建出来没** | `invoke --type UnityEngine.GameObject --member Find --kind call --args "<名字>"` 先拿完整 path，再拼子路径复查 |

**三个踩坑**：
1. `eval --code` 用的是**受限表达式解析器**，不支持 `var`/语句/`=`，一律用 `invoke` / `invoke-chain`。
2. 类型名要带 **namespace + 程序集**：`GameCommon.Cfg.CActvMarble, GameMainLogic`（少了程序集报
   `TypeAccessException: 无法解析类型`）。
3. ☠☠ **`Assets/Scripts` 有自己的 asmdef `GameMainLogic.asmdef`，代码不在 `Assembly-CSharp.dll` 里**
   —— 我一开始 grep `Assembly-CSharp.dll` 找自己的方法名得到 0，据此下了「没编译」的错结论。
   验"我的代码编进去了吗"要 `grep -al <方法名> client/Library/ScriptAssemblies/*.dll` **全量搜**，
   或先 `find client/Assets/Scripts -name '*.asmdef'` 看归属。

### 🔴🔴 再订正：「挂光效传图标节点」也不对 —— 层级根本不能交给 `AddEffectRoot`（2026-09-08 第三轮定性）
上一条我写「传 `Bg` 会被盖住，传图标节点就对了」——**改成传图标后光效依旧隐形**。
运行时把聚焦格的子节点按渲染序列出来，一眼看穿：
```
[0] EffectRoot      ← 光效在这
[1] Bg              ← 不透明深色圆牌，把它盖死
[2] UIItemTemplate
[3] Receive  [4] Red  [5] NumBg  [6] Num
```
`AddEffectRoot` 的算法是 `SetSiblingIndex(传入节点的下标 - 1)`，而 **`Bg` 紧邻图标**
⇒ 传图标算出 `1-1=0`，又落回 Bg 之前。**这个结构下它怎么传都摆不对。**

**正确做法：拿到根之后自己摆层级**（传 `Bg` 是为了让根镜像底框 88×104 的 rect）：
```csharp
var fxRoot = EffectCacheViewHelper.AddEffectRoot(bg.transform);
var bgIndex = bg.transform.GetSiblingIndex();
var fxIndex = fxRoot.transform.GetSiblingIndex();
// 移除再插入会让下标偏移一位，按「原本在 Bg 前/后」分别算目标位
fxRoot.transform.SetSiblingIndex(fxIndex < bgIndex ? bgIndex : bgIndex + 1);
```
目标层级＝**Bg 之后、图标之前**：压在底框上、又不盖住道具图标。
⚠️ 还有一条：`AddEffectRoot` **只在首次创建时定层级**，已存在的根它按名字取回后不再重排
⇒ 想改层级只能自己 `SetSiblingIndex`，重跑一遍 Refresh 是没用的。

### ★ 取证法补第 5 层：**把子节点按渲染序列出来**（这次的破案关键）
前面四层（Play / 编译 / 配置 / DK / 节点存在）全绿还是看不到时，查**渲染顺序**：
```bash
# 先拿容器 instanceID
client.py invoke --type UnityEngine.GameObject --member Find --kind call --args "<容器全路径>"
# 再逐个列子节点名字（Transform 链）
client.py invoke-chain --target-instance-id <id> --type UnityEngine.Transform \
    --steps "GetChild:call:<i>" "gameObject:get" "name:get"
```
UGUI 里**同父节点下标越大越靠前渲染**，所以「名字顺序」直接就是遮挡关系。
配套还可以查 `EffectRoot.childCount`（>0 = 特效实例真加载出来了）与 `activeInHierarchy`
—— 这两项都绿而画面没有，就一定是**层级/尺寸**问题，不用再回头怀疑配置和 DK。

### ☠☠☠ 最终真因：UGUI 里的特效**必须挂 `UIParticle`**，否则怎么摆层级都看不见（2026-09-08 第四轮）
层级摆对了（运行时确认 `[0]Bg [1]EffectRoot [2]UIItemTemplate`）、实例也加载了
（`EffectRoot.childCount=1`、`activeInHierarchy=True`）、DK 解析出真实路径 —— 画面上依然什么都没有。

真因：`FX_ui_icon_circle11` **没有挂 `UIParticle`**（`com.coffee.ui-particle`，脚本 guid
`16f0b0b6d0b7542bfbd20a3e05b04ff1`）。裸 `ParticleSystem` 不参与 Canvas 的渲染排序，
在 UI 里基本等于隐形。项目里能在界面上正常显示的特效（`Fx_UIGoods_quality_*` / `Fx_Ui_Compass` /
`Fx_Ui_FillArea` / `Select_FX_9`…）**全都挂着它**。

**⇒ 选 UI 特效的判据（三条全过才能用，缺一都是隐形/空壳）**：
```bash
UIP=16f0b0b6d0b7542bfbd20a3e05b04ff1
grep -c "$UIP"                     <prefab>   # ★1) UIParticle：0 = 进不了 Canvas，隐形
grep -c 'ParticleSystemRenderer:'  <prefab>   #  2) 渲染器：0 = 空壳
grep -c 'm_Materials'              <prefab>   #  3) 材质：0 = 空壳
grep -c 'ParticleSystem:'          <prefab>   #  浓淡参考（品质光效 6 个＝最浓）
```
一条命令筛出全部可用件：
```bash
for p in $(find client/Assets/Res/Effect/Prefabs/UI -maxdepth 2 -name '*.prefab'); do
  [ "$(grep -c $UIP $p)" -gt 0 ] && [ "$(grep -c 'ParticleSystemRenderer:' $p)" -gt 0 ] \
    && echo "$(grep -c 'ParticleSystem:' $p) $p"
done | sort -n
```
**已验可用的轻量件**（都已注册 DK）：

| DK | 粒子/渲染器/材质 | UIParticle | 备注 |
|---|---|---|---|
| `DK_Select_FX_9` | 2/2/2 | ✅ | **名字就是"选中特效"，高亮某一格的首选** |
| `DK_Fx_UIGuide_001` | 1/1/1 | ✅ | 最轻 |
| `DK_Fx_Ui_Compass` | 2/2/2 | ✅ | 同量级 |
| `DK_Fx_UIGoods_quality_*` | 6/6/6 | ✅ | 最浓，会盖住图标 |
| ~~`DK_FX_ui_icon_circle11`~~ | 2/2/2 | ❌ **无** | **隐形，别用** |
| ~~`DK_FX_ui_icon_circle11_com`~~ | 2/**0**/**0** | ✅ | **空壳，别用** |

☠ 血泪：同一个"光效看不见"查了四轮，前三轮结论全被推翻（详见上面三条订正）。
**这张表就是为了让下一个人一次选对** —— 挑 UI 特效先跑上面那条筛选命令，别按体积、别按名字猜。

## 2026-09-14 挖孔收口两条（目标槽占格提示 / prefab 合并冲突）

### 「格子在图后面」——垫底的占格底纹只在 footprint 比宝物图宽时可见
- 现象：同一栏两个目标槽，1×3 潜艇看得见蓝格、2×1 罐子"没格子"。根因不是没画，是 **两格竖着叠在 110px 的 Icon 正后方被整个盖住**（Icon 在槽内 stretch+preserveAspect 得 110×110；格子按可用区 78% 自适应，竖 2 格只有 40×85）。
- 解法（`UIDigKeys.Board.cs ApplyShapeHint`）：保留底层填充格 `ShapeHint`（SiblingIndex 0），再加一层 **`ShapeHintTop`（SetAsLastSibling）只给占用格描 2px 空心边框**（4 条无 sprite 纯色 Image，raycast 关，色 (0.62,0.86,1,0.9)）。任何形状都读得出占几格，又不糊宝物图。别走「缩小 Icon 塞进 footprint」——2×1 竖形会把图缩到 40 宽。
- 通用教训：**"垫在图下面"的提示层要先算 footprint 包围盒 vs 图的大小**，包围盒某一维小于图就一定被盖住，需要顶层描边兜底。

### prefab YAML 与同事的 rebase 冲突 = 「并集」不是「选边」
- 两人都往同一个 prefab **追加节点**（我：IntroGuide/ToolCol 重排；同事：6 个特效嵌套 prefab + DigAnim/ToolFx），三方合并只剩两类冲突：父节点 `m_Children` 两边各加几项、文件尾两边各追加一段文档。全部两边都要。
- 工具：`KB\方法论\tools\x3_prefab_conflict_union.py <prefab> --upstream-rev <上游sha>`（冲突段并集 → 按 m_Father 重建 children → 自检 fileID 重复/孤儿）。
- ☠ 坑：嵌套 prefab 的 RectTransform 是 `--- !u!224 &id stripped`，**没有 m_Father**（父在 `PrefabInstance.m_TransformParent`），按 m_Father 重建 children 会把同事的特效节点全部踢出父列表——第一版就翻在这里，工具已处理。
- 合完必做：`x3_prefab_yaml_edit.py` 的 `check()+dump()` 目测树；把**同事代码里 FindByFullPath 的路径**逐条 `find_rt` 一遍（这次 Root/BoardZone/DigAnim、ToolFx、Root/FxRadar 都在）；Roslyn `x3_client_csc_check.py GameMainLogic --filter DigKeys` 过一遍自动合并后的 .cs。

### 移动已导出节点后，除了 Auto_*.cs 还有一份「登记表」要同步：`Assets/Editor/UITools/SaveData/<界面>.asset`
- 现象：prefab 里 reparent 过的按钮（BottomBar→BoardZone/ToolCol 等）运行时一切正常、`Auto_UIDigKeys.cs` 路径也手改对了，但 **提交时 pre-commit 钩子 `[savedata]` 报 6 条 Path 不一致**。
- 原因：UITools 的导出流程以 `SaveData/<界面>.asset` 里的 `LocalID + Path` 为真源生成 Auto_*.cs；手改 prefab + 手改 Auto 绕过了它，登记表还是旧路径。后果=无头重导会按旧 Path 生成、运行时 `AddListener child is null!`；人工在 Unity 打开 prefab 会「自愈」Path 但可能静默删组件记录。
- 处置：直接改该 .asset 里的 `- Path:` 行（LocalID 不动）与实际层级对齐，和 prefab、Auto 一起提交。全工程本来就有 72 条存量不一致，判是不是自己弄的：`git stash` 后再跑钩子脚本对比。

### 宝物/道具 DK 多是「正方画布 + 条状物件」，别把它塞进非正方 rect 再 preserveAspect（2026-09-15 挖孔目标槽实证）
- `ActvDigKeys/Treasures/*.png` 全是 200×200/256×256 正方画布，物件本体只占一条（潜艇 93%×30%、罐子 45%×92%）。把 Image rect 设成 footprint 包围盒（150×37）再开 preserveAspect，等于把整张画布缩到 37 高，物件只剩十几像素——实机就是「图变成小点」。
- 正确姿势 = 棋盘 DigIcon 同规则：**rect 取正方形、边长 = 包围盒长边**，物件本体自然落在占用格里，短边方向溢出的是透明区；横/竖共用一张图靠 `localEulerAngles.z = -90*rot` 转。
- 判据：先用 PIL `im.split()[3].getbbox()` 看 alpha 包围盒占画布比例，再决定 rect 策略；`x3_ui_sprite_sheet.py scan` 顺手能列尺寸。

### ☠☠ 手写/工具生成 prefab YAML：块头下一行的类名（`RectTransform:`）缺了，Unity **不报错、静默按默认值**反序列化（2026-09-15 挖孔铲子槽实证）
- 现象：铲子槽里红点变成 100×100 大红盘压住图标、标签跑到中心、开局黄条尺寸全乱；prefab 里 anchoredPosition/sizeDelta 全对，运行时读出来却是 anchors(0.5,0.5)/pos(0,0)/size(100,100)= RectTransform 默认值。
- 真因：9 个我 09-14 手写的节点，`--- !u!224 &id` 下一行直接是 `m_CorrespondingSourceObject`，少了 `RectTransform:` 这行。Unity 导入不报任何错，只是字段全没读进去。
- 取证法：桥读 `GetComponent(RectTransform)` 的 sizeDelta/anchorMin，**运行时值 = Unity 默认值** 就是"块没被读进去"，别再去怀疑布局组件；再跑 `x3_prefab_yaml_edit.py` 的 `check()`（已加类名行校验，缺了直接抛）。
- 铁律：prefab 任何块必须 `--- !u!<type> &<id>` + `<ClassName>:` 两行开头；写完 `check()` 不过不许保存。


### 09-15 晚批新增（挖孔图鉴/目标槽/奖励行）
- **UIWidgetList 模板别留在 Layout 行里**：`WidgetContainer.AddList(templateGo, row)` 后模板本体即使 `SetActive(false)`，实机仍会以默认图出现在 Horizontal/VerticalLayout 行内（两版硬关都没压住）。稳妥做法＝模板 `SetParent(row.parent)` 挪出行外 + 铺完遍历行子节点、不在本轮 widgets 里的一律关。另：`UIWidgetList.Add()` 走 `Utils.SetParent` 会把克隆 `localScale` 重置为 1，模板上设的缩放不继承，要逐格补。
- **"框随占格撑开"模式**（P2 KeyIcon{n} → X3）：不做 N 个形状预制，一张九宫文件夹框 + 代码按 footprint 包围盒算尺寸：框 = 格区 + (0.48, 0.66)×格边、上抬 0.05×格边；格边先把框留白算进去再 floor，保证框不出槽；九宫图最小尺寸 = 边距之和，撑不到就 clamp 到最小值（单列高条自然"格窄框宽"，P2 同）。九宫源图太大时缩图再切（slot_unknown 228×185 → 75%），边距别用 0。
- **x3_prefab_yaml_edit 坑**：`comp_by_guid(go, fe87c0e1…)` 对 TFWImage（script guid `c81b19283ff80804a88d4f1bed8bd2ef`）返回空列表——按 `m_Sprite:` 在 comps 里找 Image 组件更稳；`P.tr` 要先 `P._index()` 才有。
- **x3-media 出的透明 PNG 用 Read 看是绿/紫底不是没抠**：alpha 是对的（Read 工具只渲染 RGB），判透明用 PIL 看 alpha 占比 + 软边像素 G>B 比例（防绿溢）。

## 控件模式：「文本超框」先量邻居间距（pitch）定标签宽上限，BestFit 只是兜底（2026-09-18 挖孔匾额/角标/十个图标钮实证）

用户报「文本超框」时，第一反应容易是「开 BestFit / 降字号」。实测顺序应该反过来：
**先把框拉到该模式允许的最大宽度，剩下的零头才交给 BestFit。** 只降字号 = 多语言（俄/德）
被缩成不可读小字，框还是那么窄。

**① 框能拉多宽，由「邻居」而不是「文字」决定 —— 必须先量一遍几何**

| 布局形态 | 宽度上限判据 |
|---|---|
| 横排等距（本案 HudRow，pitch=142） | **上限 ≈ pitch**，超了就和邻钮重叠 ⇒ 框宽不动（保持 150），只能靠 BestFit 缩字 |
| 竖排（本案 ToolCol，贴屏右） | 横向没有邻居 ⇒ 放心加宽（150→200） |
| 单件 + 固定邻件（本案匾额 LvBadge 右侧是 BtnPreview 的 IconFrame，x=116 起） | 上限 = **邻件左边缘 − 安全边**（右边缘停在 x=108） |
| 角标（本案 Tag_New，右上角锚点） | 锚点不动、**向内长**（110→160），不会顶出屏幕 |

量几何用 `KB\方法论\tools\x3_prefab_rect_dump.py`（逐节点给 x/y 区间与 w/h），
不要靠读 YAML 里的 sizeDelta 心算 —— anchor 不是 0/1 时 sizeDelta 不等于实际宽。

**② 拉九宫格底板前先看 border**：`LvBadge` 380→480 能拉是因为它的九宫 border L/R=40，
横向拉伸只拉中段不糊边角。border=0 的整图底板拉了就是变形，那种要么换图要么只缩字。

**③ BestFit 区间要给下限**：本案 30~48 / 14~22 / 20~30。只写上限等于允许缩到 1 号字，
多语言下会出现「不超框但看不见」。区间下限 = 该字号在目标语言里还能读的最小值。

**④ 红线不变**：这类修复只准动 `anchors / anchoredPosition / sizeDelta / BestFit-MinSize`，
**不动节点名、不动父子路径**（代码按字面路径绑定，改了 Console 干净但界面空白）。
本案两份 prefab 共 34 处改动全在这四类属性内，落地 commit `95ee7751558`。

关联：上文「复用购买按钮显示长状态文案时 `ContentSizeFitter` 会让 Best Fit 失效」——
BestFit 开了还超框，先查同节点有没有 `ContentSizeFitter / LayoutElement / LayoutGroup` 在反向改 rect。

---

## ★ 盘点「这个界面换皮换完了没」的正确做法（2026-09-20 挖孔 14 界面实测，一次误判换来）

### ☠ 头号坑：`x3t_*` 是**逻辑皮系标签，不是文件名前缀**
我自己的换皮清单里写「UI 皮 `x3t_*`(MechaMain/ActvMecha/ActvKvk) 87 处」，
于是 `grep -l x3t_ ActvDigKeys/*.prefab` → **14 个 prefab 全部 0 命中**，
差一步就报成「科技皮已经换完了」。实际用 guid 反解出来是 **55 处引用，铺在 13/14 个 prefab 上**。

原因：prefab YAML 里只存 `m_Sprite: {fileID: 21300000, guid: <32hex>, type: 3}`，
**没有任何文件名**。皮系是人给目录起的名（`MechaMain/` `ActvMecha/` `ActvKvk/` `MechaDungeon/`），
不是 sprite 文件名的前缀。按标签 grep 恒为 0，且 0 命中长得跟「干净」一模一样。

**唯一可信判据（照 §开头「抽 GUID → GUID→PNG 反查」两步做，别走捷径）**：
```bash
# 1) 建 guid → sprite 相对路径 索引（Spirits 下 9621 张，跑一次几秒）
#    每个 .meta 读前 400 字节，正则 ^guid: ([0-9a-f]{32})
# 2) 对每个 prefab 抽 m_Sprite 的 guid，查索引拿真实路径
# 3) 按路径的**第一级目录**归类 → 这才是「用了哪套皮」
```
输出按「sprite 路径 × 引用次数」排序，一眼能看出大头是哪几张
（本案：`MechaMain/img_mecha_window_inner_bg2` 13 次＝弹窗九宫底板、
`ActvKvk/kvk_ui_anniu_return` 6 次＝返回钮、`img_mecha_window_button4` 6 次＝功能钮底）。
**按引用次数排序比按 prefab 排序有用**——13 处的一张底板换掉，等于一口气清掉 1/4 的工作量。

### ☠ 遍历 prefab 树要挡「非 RectTransform 的子节点」
`m_Children` 里的 fileID 可能指向不是 `--- !u!224` 的东西，
裸 `tr[tid]` 直接 `KeyError: '7122539229482349482'`。递归入口先 `if tid not in tr: return`；
切 `m_Children:` / `m_Father:` 也要两个标记都在才 split。

### ★ 孤儿资源检测：文件在、meta 在、却完全是死的
本案挖出两张 09-14 产的图标（`ActvDigKeys/img_Activity_digkey_icon_pack.png`、
`img_Activity_digkey_icon_achievement_pack.png`）——**零 prefab 引用 + 零 DK 注册**，
纯白做。Unity 不报、现有任何检查都不报，必须显式测两层：
```bash
grep -rl "guid: <该图meta的guid>" --include=*.prefab --include=*.asset client/Assets   # 引用面
grep -rn "<图名去扩展>" client/Assets/{Editor/Config,Res/Config}/DisplayKey/           # 注册面
```
两边都空 = 白做。做完美术**顺手跑这两条**，别等到上线前才发现没接上。

### ★ 配置驱动的图标「大小不齐」，量的是**画布内留白比**，不是 png 像素尺寸（2026-09-20 当场自我推翻）
第一直觉是「新图 256×256、现役族 124×136 ⇒ 大一倍的异类」——**错**。
`UIHelper.SetImageWithDisplayKey(image, dk, useNativeSize = false)` 默认**不改 rect**
（`UI/Tools/UIHelper.Graphic.cs:72`），只换 sprite；节点 rect 在 prefab 里是写死的
（UIMain 左侧入口 `Entrance/pack_template/Root/Icon` = **116×116**，
挖孔 HudRow 的 `Btn*/Icon` = 96×96 / 120×120，`m_Type: 0` Simple、`m_PreserveAspect: 0`）。
所以 256 的图只是被采样到 116，**不会变大**。同族现役件本身也不齐（134×134 / 108×112 / 103×103 / 256×256 都有）。

**真正决定观感大小的是 alpha 内容在画布里占多少**：
```
img_Activity_digkey_icon_pack.png        256×256  内容 231×227  = 90% / 89%
img_Activity_icon_Monopoly_6.png (现役)  124×136  内容  96×110  = 77% / 81%
```
同一个 116×116 的 rect 里，前者会显得比邻居**大约 12%**。
⇒ 判据 = **量 alpha bbox 占画布的比例**（`Image.convert("RGBA").split()[-1].getbbox()`），
和现役基准件对齐；差得多就**在画布四周补透明留白**，不是去 resize 像素尺寸。
只有 `useNativeSize = true` 的调用点才要对齐像素尺寸——用前先 grep 那个参数。
（关联 memory `feedback_borrowed_asset_swap_check_existing_first`、上文「定尺寸三步判据」。）

---

## 控件模式：`UIItemTemplate` 进 Horizontal/VerticalLayoutGroup —— `ChildControl` 必须 0/0（2026-09-21 海底探秘挂机窗实证）

通用道具格 `Assets/Res/UI/Prefab/Public/UIItemTemplate.prefab` 根节点 **200×200 固定尺寸、且没有 LayoutElement**，
内部 `BG / Img_quality / Img_icon` 全是 (0,0)-(1,1) 拉伸锚点 —— 根节点被改多大，图标就跟着变多大。
所以它**只能靠 `localScale` 缩放，不能让布局组去改它的 rect**。

**铁律：装它的那个 LayoutGroup，`ChildControlWidth/Height` 一律 `0/0`，缩放走 `localScale 0.7`。**
范本 = `UIDigKeysSurprise.prefab` / `UIDigKeysResult.prefab` 的 `Root/Card/RewardRow`（800×150、childControl 0/0、spacing 30）。

`ChildControl=1` 会连续塌两次，而且**两次症状完全不像**，很容易当成两个 BUG 各修各的：

| ChildControl | 道具格有没有 LayoutElement | 实机表现 | 真因 |
|---|---|---|---|
| 1/1 | 无 | **整格不可见**（sprite/alpha 全对，就是零像素） | 布局组当它「无首选尺寸」→ 压成 0×0 |
| 1/1 | 代码补了 `preferred 200×200` | **图标被横向拉扁** | 交叉轴被夹到行高：`Clamp(行内高139, min, preferred200)=139` ⇒ 200×139 |
| **0/0** | 有无都行（不参与） | 正常 200×200 ×0.7 = 140×140 | 布局不控尺寸 |

- 第二行就是「补 LayoutElement」这个补丁的坑：**它只治了 0×0，没治比例**，因为 `HorizontalOrVerticalLayoutGroup`
  在交叉轴上做的是 `Clamp(可用内高, min, preferred)`，行只要比 200 矮就一定不等比。
- ⇒ **判据：发现道具格「扁了 / 瘦了」，先量容器 rect 的那条短边，再看 LayoutGroup 的 ChildControl**，
  别去动公共模板，也别去调 `localScale` 硬凑。
- ⇒ **搬运/换皮新拼一个奖励行时，直接抄同族现役 prefab 的 RewardRow 参数**，不要凭手感在 Inspector 里勾 ChildControl
  （Unity 新建 LayoutGroup 默认就是勾上的，这是这个坑的源头）。

（关联：上文「行里嵌的公共件…自身尺寸固定、不吃父级 LayoutElement」一条，属同一族。）

## ☠ 挖孔「关卡奖励预览」每关只有 **1 个奖励展示位**（2026-09-21 实机）

`UIDigKeys` 的关卡奖励预览列表，每一行只给一个奖励图标的位置。给某关配**两件**奖励
（本案：养成材料 + 紫夜迷航纪念卡）时，第二个图标会被面板右边缘**切掉**，不是自动换行也不是缩小。
⇒ **配关卡奖励前先确认展示位数量**：要发两件就得改 prefab（加位/改成横向滚动），
否则数值上"发了"、玩家看不到 ⇒ 客诉。
本案的处理选项：甲 纪念卡**替换**原奖励（那 10 关养成奖励归零、ROI 掉）／乙 纪念卡**挪到图鉴里程碑线**
（独立弹窗无此限制，关卡奖励维持原样）——待策划拍板。

---

### 控件模式：道具计数控件「慢一拍 / 不刷新」＝ 挂错了变更事件（2026-09-22 海底探秘工具栏实证）

**症状**：挖孔主界面右侧工具栏铲子 `×97`，而顶栏资源条同一道具显示 `96`；运行时实测 `GetItemNum=103 / 控件文本=×104`，**恒差一次消耗**。看着像"刷新延迟"，其实是事件挂错、只能等下一次无关事件顺带刷一下。

**判据（一条）**：看这个道具 `Item.Type`。
```
StorageConst.IsResType(type)  ⇔  type ∈ {1 虚拟资产/MONEY, 2 公会资源, 3 原材料}
```
`StorageMeta.GetItemNum(id)`（StorageMeta.cs:353）对 IsResType 的道具**直接转发 `ResMeta.GetRes(id)`**，压根不走背包 `storageDatas`。
而 `ResMeta` 只发 **`TEventType.ResChanged(int resID, long count, string reason)`**（ResMeta.cs:239/316），
背包那条链的 `UpdateItemsNtf → TEventType.OnStorageChanged` **永远不会因为它触发**。

⇒ **只挂 `OnStorageChanged` + `OnEndowReward` 的界面，对「货币型道具」的消耗是瞎的**。顶栏资源条走的是资源链所以一直对，两边一比就露馅。

**正确写法＝两条都挂**（先例 `UIActvCrafting` 福箱，钥匙 1226 同为 Type=1）：
```csharp
EventMgr.I.RegisterEvent(TEventType.OnStorageChanged, OnStorageChanged, this); // 背包型
EventMgr.I.RegisterEvent(TEventType.OnEndowReward,    OnEndowReward,    this); // 发奖
EventMgr.I.RegisterEvent(TEventType.ResChanged,       OnResChanged,     this); // 货币/资源型 ← 最容易漏

private void OnResChanged(int resID, long count, string reason)
{
    if (resID != <本界面关心的道具ID>) return;   // 资源变化很频繁，务必先过滤
    RefreshXxxCount();
}
```

**适用面**：X3 里活动的「消耗货币」几乎都是 Type=1（挖孔打捞铲 8501001 / 打捞币 8501002、福箱钥匙 1226、勋章 1227、钻石 1002…）。
⇒ **凡是界面上有"某货币还剩几个"的计数控件，一律按这条自查**；只挂背包事件 = 预约一个"慢一拍"BUG。

**排查手法留档**（不用改代码就能定性）：UnityMCP `execute_code` 在运行中的 Editor 里同时读「真值」和「控件文本」，
差值恒等于一次操作的消耗量 = 事件挂错；差值随机 / 越差越多 = 另一类（漏调刷新）。
```csharp
long real = Logic.G.Player.GetMeta<Logic.StorageMeta>().GetItemNum(<itemId>);
foreach (var t in UnityEngine.Object.FindObjectsOfType<TFW.UI.TFWText>(true))
    if (t.name == "Txt_Num" && t.transform.parent.name == "<按钮节点名>") Debug.Log(real + " vs " + t.text);
```

---

### 控件模式：`SetActive(true)` 点亮的是空气 —— prefab 节点只有 RectTransform，没有任何图形组件

**症状**：代码里红点/角标/勾的开关逻辑写得好好的，运行时就是不出现；日志无报错。
**实例（2026-09-22 海底探秘图鉴里程碑）**：`UIDigKeysAtlas.prefab` 的 `BoxGroup/Item/Red`
**只有一个 RectTransform**，没有 `CanvasRenderer`、没有 `Image` ⇒ `red.SetActive(finished && !received)`
一直在正确执行，只是点亮了一个画不出东西的空节点。

**判据（30 秒，别去怀疑业务逻辑）**——列出该节点的组件清单：
```csharp
// UnityMCP execute_code，资产层直接验，不用进游戏
var go = UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Res/UI/Prefab/.../X.prefab");
var n  = go.transform.Find("<节点路径>");
foreach (var c in n.GetComponents<Component>()) Debug.Log(c == null ? "<missing!>" : c.GetType().Name);
// 只有 RectTransform = 空壳；出现 <missing!> = 脚本丢引用
```
纯文本 grep prefab YAML 也行：该 GameObject 的 `m_Component:` 只有一条就是空壳。

**成因**：P2 搬运 / 手写 prefab 节点时常只补 `RectTransform`（同族坑：手写 RT 块漏 `RectTransform:` 类名行 → 节点变 100×100 居中）。
**修法**：补 `CanvasRenderer` + `TFWImage`，图从**同工程已在用的同款节点**抄 sprite guid（本次抄 `UIDigKeys.prefab` 的 `Img_RedDot`，`img_cm_hongdian` 40×40，尺寸正好对上）。
**通用推论**：**凡"开关型装饰节点"（Red/Receive/Lock/New/Selected）交付前都要过一遍组件清单**，别只看代码分支对不对。

---

### 控件模式：给**通用 widget** 加专属表现 —— 只在自己活动这层叠，绝不改通用件

**需求（2026-09-22）**：挖孔世界排名条的第一格（榜首皮肤）要加突出特效框。
该条整行是通用件 `ActvRank`（`RewardList` = `LoopHorizontalScrollRect` + 通用 `ItemUnitView` 格子），**全活动共用**。

**做法**：不碰 `ActvRank`、不碰 `ItemUnitView` 模板，在 host（`UIDigKeys`）刷新排行后取到那一格，打开它**自带的开关**：
```csharp
first.showQualityEffect = true;          // ItemUnitView 自带字段，默认 false
first.Refresh(previewItems[0]);          // Refresh 内部会走 UIHelper.SetQualityEffect → EffectCacheViewHelper
```
⇒ **零新美术**（按道具品质挂既有品质光效 DK），影响面锁死在本活动。

**两个必须注意的**：
- **取"第几格"按屏幕 x 排序，不能用 `childIndex`** —— `LoopHorizontalScrollRect` 的子节点顺序是**复用池顺序**，不等于视觉顺序。
- **奖励条是异步补格的**：host 调完 `ShowRank` 当帧可能还没有格子 ⇒ 当帧 + `DOVirtual.DelayedCall(0.05f)` 各补一次。
- 遗留边界：奖励项多到**能横向滚动**时，复用换格会把效果带到别的道具上 ⇒ 那时要改成按数据 index 绑。

**先找"自带开关"再想自己画**：`ItemUnitView` 上还有 `showAmount / showQualityColor / showExtra / showAbbr / showSmallIcon` 等一排开关，
大多数"想让某格长得不一样"的需求都能靠它们完成，不用动模板。

---

### 控件模式：在 **LoopScrollRect 复用件**上挂"只给第 N 格"的效果 —— 三个坑一次踩全（2026-09-22 海底探秘榜首奖励光效实证）

需求：世界排名奖励条（通用件 `ActvRank` 的 `RewardList` = `LoopHorizontalScrollRect` + 通用 `ItemUnitView`）
**只给第一格（榜首皮肤）**加光效。看着是十行代码的事，实际踩了三层：

**坑1｜只"记住点亮过的那一格"会越点越多**
复用池换格/重排后，上次点亮的**格子对象**会带着效果漂到别的道具上；每刷新一次多亮一格
（实机：第 3 格、第 5 格也发光）。
⇒ **每次刷新逐格重算：目标格点亮、其余一律清掉**。清除＝把 `EffectRoot` 的 `DisplayKey` 置空
（`UIHelper.SetQualityEffect(root, 表里没有的品质)` → `dk=null` → `EffectCacheViewHelper.LoadEffect(null)`）。

**坑2｜用世界坐标找"最左格"会在排版完成前认错**
刷新函数常在 `RefreshLoopReward` 补格**之前/之中**就跑，那一刻 `transform.position` 还没就位
⇒ 认错格子，**还会把真正的第一格当"其余"清掉**（实机：皮肤那格 `DisplayKey` 是空的，光效在第 3 格）。
⇒ 用 **content 内 `anchoredPosition.x`**（= 数据下标 × 格宽 + 起始偏移，排版后恒定）；
   并且**当帧 + 0.05s + 0.5s 三次幂等重跑**，覆盖"没补格"和"补了格没排位"两种状态。

**坑3｜滚动后"最左可见格"≠"数据第 1 项"**
条上有 `>` 箭头就是能滚的。滚过去之后第 1 项出视野，再按"最左"点亮就会亮到无关道具上。
⇒ 判 `content.anchoredPosition.x < -1` = 已滚走 ⇒ **谁都不亮**；并挂 `ScrollRect.onValueChanged` 重算。
（本工程的 `LoopScrollRect` **没暴露 `itemTypeStart`/数据下标**，只能靠坐标推，别指望 API。）

**通用推论**：**凡是"只给第 N 格"的表现，都不要把状态记在复用格子对象上**——
要么每次全量重算（本案做法），要么找到能拿到数据下标的 API 再绑数据。

**☠ 验收纪律（本案教训）**：这种效果类问题**别靠来回截图对**——一次 `execute_code` 把
「每格 anchoredX / 图标 sprite 名 / EffectRoot.DisplayKey」全打出来，一眼定位在哪格、是谁清空的。
另：**改客户端代码会触发域重载，把正在验收的人踢下线**；连续改会出现"他截的图永远是上一版"的假象，
改完要先确认 `Application.isPlaying && G.Player != null` 再看结论。

## 控件模式：标题「一行 + 自适应」＝ BestFit + 竖向 Truncate + 框高卡死两行（2026-09-23 挖孔主界面/礼包标题实证）

症状：德语 `Abgründige Expedition` 折成两行；或标题溢出被顶部资源栏(UITopResource)盖住。
根因：**BestFit 勾了但 `VerticalOverflow=Overflow`** ⇒ Unity 不缩字（多行也算"放得下"）；或框太窄、BestFit 没勾，横向溢出。
修法（只动四类属性）：①`m_BestFit:1` + 给下限（主标题 30~52、子窗标题 24~44）②`m_VerticalOverflow:0`(Truncate) ③**文本框高度压到「最小字号放不下两行」**（主标题 80→60、礼包 83→50，stretch 子节点改 `sizeDelta.y` 负值）⇒ BestFit 只剩「单行缩字」一个解 ④有余地就先拉宽框（礼包 368→420，左让返回钮、右让顶部资源栏≈x630）。
验证：Unity 里 `TextGenerator.Populate(各语言串, tx.GetGenerationSettings(rect))` 看 `lineCount==1 && characterCountVisible==len`。
☠ 用 `PrefabUtility.SaveAsPrefabAsset` 存 UIDigKeys 会把手绑节点整段重排（1600 行 churn）⇒ 小改走 YAML 定点替换（按 m_Name 找 GO fileID → 改其 224/114 块），diff 只留改动行。
☠ TFWText 自写 BestFit 只对中文生效（`LanguageIsContinuousWriting`），外语走 Unity 原生 BestFit，上面规则才适用。
- **补充（同日·关卡预览宝物名/纪念卡状态角标）**：☠ **`Text.preferredHeight` 不认 BestFit**——按原字号不缩字排版，开 BestFit+Truncate 后它仍报「溢出高度」（俄语长名报 ~200 而实际 68）。凡代码用 preferredHeight 做"换行让位/撑高"的，改 BestFit 后要同步改成按真实 rect 实排：`gen.Populate(text, txt.GetGenerationSettings(rect.size))` 累加 `lines[i].height / CustomPixelsPerUnit`（范例 `UIDigKeysPreview.PvRowItem.RenderedHeight`）。
- 「严格一行」不总可行：先算最长串（跨 15 语种取 max 长度）在可拉到的最大框宽下单行需多少号；低于可读下限（≈20）就接受「框内最多两行」——Wrap+Truncate+BestFit 自动选「单行大字 vs 两行稍小」里更大的那个，永不出框。无底板的角标可沿空白侧向下长成两行（纪念卡 TxtNodeState 108×34→116×64，UpperRight）。
- ☠ prefab YAML 里 `m_MaxSize` 与 Unity 加载后读到的 `resizeTextMaxSize` 可能不一致（本案 38 vs 46），实测验证一律用 Editor 里 `GetGenerationSettings` 读到的值跑 TextGenerator，别拿 YAML 数心算。
- **★改判（同日，用户拍板）：多语言短标签/名称「不折行，只缩字」**——词组被拆两行（俄「Следующий / уровень」）读着别扭，用户明确不要。BestFit+Wrap 在框够高时会宁可折行，保证不了单行 ⇒ 用 **`UIHelper.FitTextSingleLine(txt, max, min)`**（`UIHelper.Text.cs`，commit `74eb5d18`：关换行，从 max 逐号降到整行宽 ≤ 节点宽）。prefab 侧配 `m_HorizontalOverflow:1 + m_BestFit:0`，定宽节点。先按最长语种算单行字号，能拉宽就先拉宽（宝物名 300→330 ⇒ 俄语 15→17）；实在拉不宽的（纪念卡角标贴卡面）接受俄语 11 号。上面「框内最多两行」那条仅在用户同意折行时用。

## 控件模式：同款控件散落多个 prefab，改一处必须全仓搜同名节点（2026-09-24 传说/至尊页签实证）
「传说/至尊」两档页签 `AdvanceTab`（TabGroupController + Base/Advance 两半 + Select 选中图 + Lock）是**复制粘贴进各界面的，不是嵌套 prefab**：`Activity/UIActvCrafting`、`Club/UIHeroClub`、`Role/UIHeroInfo` 各一份。09-18 只加宽了福箱那份（1ba1f65），女仆俱乐部仍 194 宽 → 外语断词「Legend/ary」被用户抓到。
- **改任何通用控件前先**：`git grep -l -E "m_Name: <节点名>$" origin/<分支> -- 'client/Assets/Res/UI/Prefab/*.prefab'` 列全，一次改完或在 MR 里写明剩余。
- 加宽配方（AdvanceTab）：整组 194→420；两半 LayoutElement preferredWidth 97→210；4 张底图/Select 图 `m_Type:1`(Sliced)+`m_PreserveAspect:0`+`m_PixelsPerUnitMultiplier:4`（图的 9-slice border 已在 .meta，全局生效）；Lock 不动。实排验证 16 语种「传说/至尊」29 种写法 28 号全单行。落地：UIHeroClub=MR !2831；UIHeroInfo 待定。

### 通行证（双档付费 + 奖励轨）界面范式（2026-09-24，公会远航赛 UI 稿定稿，参考竞品"密约"）
- ✅ **最终形态（09-24 用户再改）：不做子页签**——主体页一页到底（专属奖励条挂在奖励轨**上方**），CTA 打开**全屏购买弹窗 + 左上「‹ 返回」**；下面「两个子页签」描述里的主体页 / 购买页内容仍适用，只是购买页从页签改成全屏弹窗。
- ~~**两个子页签**~~：①「主体页」＝玩法主体（如船队/进度）在上 + **内嵌奖励轨**在下（档位 × 免费 / 低档 / 高档三列、固定高度可滚动、下一档高亮、可领格红框、一键领取、底部高档专属奖励一条）+ 底部单个 CTA「解锁通行证 ›」；②「购买页」＝左侧大图展示高档核心卖点，右侧上下两张卡各自带价格按钮，高档卡写"包含低档全部奖励 + 额外获得"、带「超值」角标；买低档后高档按钮变「补差价」。
- **踩过的坑**：细节全堆主体页会"界面复杂"（用户两轮反馈）⇒ 主体页只放"看得见的进度 + 能领的奖励"，价格与权益细节一律进购买页；奖励轨别做成二级弹窗（用户要求主体页直接看到）。
- 样例：`C:\x3-project\AIDocs\alliance\mobilization\联盟总动员-UI交互稿.html`（船队弹窗）；决策记录见 `KB\产出-数值设计\X3_联盟总动员\11_活跃联盟盘点` §六′。

### 活动主界面入口摆放惯例（2026-09-24 查 prefab 锚点，参考分辨率 1080×1920）
- **顶部**：标题、倒计时、说明「!/?」，外加**右上角少量次级入口**（排名 / 奖励）——例：悬赏令 `ActvExpdBounty/UIExpdBounty` 的 `Top/Rank`、`Top/Reward` 锚 (1,1)；推币机 `CoinPusher` 的 `Layout` 锚 (1,1)。
- **底部**：主操作 + 玩法入口组——例：大富翁 `ActvVoyage/UIActvVoyage` 的 `Bottom`（掷骰）、GvG `UIActvGuildContestMain` 的 `Btn` 锚 (0,0)-(1,0)、AC `UIActvACMain` 的 `Bottom/BtnBlue`、海妖地牢 `Abyss/UIAbyssMain` 的 `BottomGroup`。
- ☠ 嵌在活动总框 `Activity/UIActvMainPanel` 里的活动页：总框自己的页签栏 `TitleList` 就在底部 ⇒ 活动页**不能再加底部栏**，入口只能上移；从别处进的全屏活动界面才可以用底部栏。
- AIDocs 没有写成规范，唯一相关原文：`AIDocs/common-rules/ui-ux-review.md` L.8（底部主按钮栏避开刘海 / 手势区）。
- 竞品对照：寒霜启示录 Alliance Mobilization、花园世界联赛都是"顶部横幅/图标排 + 无底栏"，排名 / 奖励同样放右上小图标。

## 控件模式：任务格/道具格的「品质」＝整格底板，不是图标小底（2026-09-24 公会远航赛交互稿，用户纠正）
- X3 现役品质底板：`Res/UI/Spirits/CommonNew/img_cm_bg_blue.png`（普通/蓝）· `img_cm_bg_Purple.png`（稀有/紫）· `img_cm_bg_iconkuang_gold.png`（史诗/金）· 另有 `img_cm_bg_green`；道具表 `Bg_CM_Item0~5` 的 DK 就指向这组（Display_UI.asset 里 guid 反查 .png.meta）。
- 用法：底板**铺满整个格子**，图标放大居中压在上面；不要做成「深色格 + 小方底 + 图标」——用户一眼就会说品质框缺了。
- 任务图标别用通用图凑：按任务文案查它消耗/产出的道具 → 道具表 `Item__Item.tsv` 的图标 DK → `Display_Item.asset` 的 guid → 反查 png，拿到的就是现役图。
- 状态图标（刷新中/冷却）不要借用「+」这类别的语义的图，没有现成的就新出一张。

### 活动页顶部「剩余时间」时钟条（2026-10-08 万圣预购沉淀）
- 活动中心页的剩余时间统一用**深色时钟条**：标题 → 时钟条（钟表图标 + `1D 23:15:55`）→ 描述，样式真源 = `UIActvLogin.prefab` 的 `Root/Animation/Top/Time`（HorizontalLayoutGroup + ContentSizeFitter，子节点 bg / Icon / txt）。
- 新页面别自己写「剩余时间：20天23时」文本：直接把该 Time 节点整份复制进自己的 prefab，代码 `UIHelper.StartTiming(timeTxt, endTime)` **不传 format** 即得通用格式；或整页走 `UIHelper.SetActivityBaseInfo(..., time, goTime: ...)`（注意它会用 ActvImg 覆盖背景，不想覆盖就 bgImage 传 null）。
- 同理标题/描述字样式也照抄 `UIActvLogin` 的 `Top/txt_title`（52 粗体白 + Gradient2 + 棕描边）/ `Top/txt_desc`（36 常规 米白 F5EACE + 深棕描边 3,-3，UpperLeft，BestFit）：用 `EditorUtility.CopySerialized` 把 TFWText/BetterOutline/Gradient2 整份拷过去（保留自己的 text），别手调字号，否则用户一眼看出「字体字号不对」。

## 控件模式：给既有界面「复制一个同款按钮」+ 横向布局自动居中（2026-10-08 皮肤预览加「获取英雄」·纯 YAML）
场景：界面底部原来只有一个按钮（嵌套按钮 prefab 实例），要再加一个**有时显示、有时隐藏**的按钮，并且隐藏时原按钮的位置不能变。
- 做法：父节点（如 `Root/Btn`）加 **HorizontalLayoutGroup**（脚本 guid `30649d3a9faa99c48a7b1166b86bf2a0`，`m_ChildAlignment: 4` 居中，ChildControl 全 0）⇒ 布局组件会忽略隐藏的子节点，新按钮一隐藏，原按钮自动回到正中。
- 复制按钮 = 复制那个 `!u!1001 PrefabInstance` 块和它的 `stripped` RectTransform 块，换两个新 fileID，再在 m_Modifications 里改 `m_Name`、加 `languageKey`（文字组件上，不写 m_Text）和 `m_IsActive: 0`；新 stripped RT 挂进父节点 `m_Children`（顺序 = 左右顺序）。
- 代码侧不重新生成 Auto 文件：`GameObject.FindByFullPath(路径)` 找到了才 `AddListener`，没找到就静默跳过 ⇒ prefab 和代码谁先合都不会炸。
- 验收：①所有 `{fileID: N}`（☠**含负数 ID**，正则要写 `-?\d+`）都能在本文件找到定义 ②没有重复 anchor ③按 `--- !u!` 切块后每块 yaml.safe_load 都能过。
- 范本脚本：`KB\产出-数据分析\X3_尼罗王后皮肤_无英雄买家_20261008\代码与配置\edit_prefab_加获取英雄按钮.py`（ID 写死了，换界面要改常量）。
- 选现成文案 key：在 `gdconfig/tsv/i18n/Text__Text.tsv` 里按中文精确匹配找，例：`Text_Hero_Sell_Event_Need`=获取英雄。

## 🪤 DebugUtils 本地验界面的四个小坑（2026-10-08 皮肤预览按钮）
- `client.py recompile` 返回 `hasErrors:true` **不一定是真的**（会读到上一次的错误状态）。判据改成 `eval UnityEditor.EditorUtility.scriptCompilationFailed` = false，再加上 `describe --type UI.Xxx` 能看到新成员。
- `eval` 不支持泛型 `GetMeta<T>()`，改用 `Logic.G.Player.GetMeta("hero")`，名字取各 Meta 类上的 `[Name("hero")]`。
- 只在客户端临时去掉一个英雄来测「未拥有」分支：`eval Logic.G.Player.GetMeta("hero").Data.heroes.Remove(<heroID>)`（heroID 用 `GetHeroWithCfgID(cfg).id` 取）。服务端不动，重登就恢复；服务端没有删英雄的 GM。
- 截图：`invoke --type "UnityEngine.ScreenCapture, UnityEngine.ScreenCaptureModule" --member CaptureScreenshot --args <png 绝对路径>`；找隐藏节点用 `GameObject.Find("可见兄弟节点").transform.parent.Find("隐藏节点")`（Find 找不到 inactive 节点）。
- 新代码里 `EventTriggerType` 和 `UnityEngine.EventSystems.EventTriggerType` 重名（CS0104），写全名 `TFW.EventTriggerType`（Auto_ 文件用的就是 TFW 版本）。

## 活动入口三种挂法（2026-10-09 公会远航赛实测）
| 想要 | 怎么做 | 代码/配置点 |
|---|---|---|
| 进主城左侧「普通活动」入口列表 | `ActvOnline.MainEntrance`：空/0=不进；1=有奖可领才显示；2=活动期常驻。图标=`ActvIcon`(DK，124×136)；倒计时=`UIActivityData.MainShowEndTime`（按 ActvType 在 `UIMainLeftPart` 里补，例 `GetGuildRegattaHudTime`），**剩余 >24h 显示名字、≤24h 才切倒计时**（`HUD_ENTRY_COUNTDOWN_SWITCH_MS`，全 HUD 统一，不是 BUG） | `UIMainLeftPart.cs` ~666 行过滤 |
| 公会主页公告下「活动横幅」 | 把 ActvType 加进 `UIAllianceMainPanel.ActivityBanner.cs` 的 `IsBannerActivity`，零 prefab 改动；图=`ActvOnline.PreviewBg`→缺省 `ActvImg`（DK），点击走 `UIHelper.OpenActivityPanel` | 卡位=prefab 里 Card 节点数（现 2 张） |
| 主城 HUD 右侧独立按钮（如海兽陷阱/公会海盗；☠10-12 远航赛用户否决：活动类入口放**左侧活动 HUD**，右侧留给公会玩法按钮） | `UIMain.prefab` 的 `Right_list/Content` 下复制现有节点（GuildTrap：icon/Mask/Glyph/Text_time/Text/Red），新 partial 里 `FindByFullPath("Content/<节点>")` 手绑 + 显隐/倒计时/红点；在 `UIMainRightListPart.OnLoad/OnShown` 调 init/refresh | 范本 `UIMainRightListPart.GuildTrap.cs` / `.GuildRegatta.cs` |
- ☠ 同一 listener 重复订同一事件会**覆盖**原 handler（`EventMgr` 是 `table[listener]=cb`）——加订阅前 grep 本类已订哪些事件。
- ☠ `UIHelper.AddListener` 在同时 `using TFW` 与 `UnityEngine.EventSystems` 时 `EventTriggerType` 二义 → 写 `TFW.EventTriggerType`。
- prefab 加节点用 UnityMCP `execute_code`：`PrefabUtility.LoadPrefabContents` → `Instantiate(模板, parent)` → `SaveAsPrefabAsset` → `UnloadPrefabContents`；验收=按 `--- !u!` fileID 比对旧/新，**removed 必须为 0**（git diff 会把新增块和原块交错显示成「删除」，别被吓到）。
- 联调截图被登录连环弹窗挡：`WndMgr.HideAll()` 会连 HUD 一起藏且 Show 回不来；按类型关 `WndMgr.Hide(typeof(UI.Xxx), true)` 也会被队列里下一个顶上，最省事是让人手点掉。
- ☠**活动要独立全屏页、不嵌通用活动中心**：通用入口 `UIHelper.OpenActivityPanel` 默认开 `UIActvMainPanel`（活动中心容器）再嵌活动 UI；在 `TryOpenStandaloneActivityWnd` 里按 ActvType 分流 `WndMgr.Show<你的UI>(new UIActivityData{...})`（先例：与她同游、公会远航赛）。横幅/HUD/日历气泡都走这个入口，改一处全生效。

## 顶栏/底栏两端露底（2026-10-09 公会远航赛实测）
- ☠ 症状：全屏页的标题木条/页签木条两端缺一截，露出底下海图。根因 = html-to-ugui 只有点锚预设（top/bottom），按稿宽给了定宽 1075，**又叠 `preserveAspect=1`**：`img_cm_bg_1`(1080×112) 压到 104 高 → 只画 ~1000 宽，两端各缺 ~40px。
- 修：横条一律 **横向 stretch（anchorMin.x=0/anchorMax.x=1/sizeDelta.x=0）+ preserveAspect=0**。离线补丁 `AIDocs/alliance/mobilization/ugui/fix_hstretch.py <prefab> <节点名...>`（worktree 内）。子节点用 left/right 点锚会跟着边走，不用动。
- 判据：通栏背景条（img_cm_bg_1 / img_cm_bg_2 这类 1080 宽木条）出现在 spec 里就该是横向 stretch，别留 preserveAspect。

## 离线拼 prefab 的两个坑 + 免 DK 换图法（2026-10-09 公会远航赛任务板）
- ☠ **代码设的字被「排名奖励」盖回**：html-to-ugui 离线管线拿 donor TFWText 克隆，donor 自带 `languageKey: Text_Guild_Rank_Award_Btn`；spec 只给 `text` 的节点会继承这个 key，节点一重新激活 TFWText 就按 key 重刷 ⇒ 运行时显示「排名奖励」。已修管线（`apply_spec_offline.py`：只给 text 时清空 languageKey）；存量 prefab 自查 `grep -c "Text_Guild_Rank_Award_Btn" *.prefab` 应为 0。代码要动态改字的节点 spec 里一律用 `text` 别用 `languageKey`。
- ☠ GridLayoutGroup 列宽按「稿 px × 2.28」各自取整后 `3×cell+2×gap` 可能超网格宽 1~3px ⇒ 第 3 列被 RectMask 裁掉。算完必核 `3*cell+2*gap <= 网格宽`。
- ✅ **免注册 DK 的运行时换图**：prefab 里放一个隐藏节点库（如 `Root/IconLib/<key>`、`BtnLeague/MedalLib/L1~5`），每个子节点挂好图；代码 `target.sprite = lib.GetComponent<TFWImage>(key).sprite`。适合一屏内有限套图（任务类型图标、段位勋章、品质底）；量大/跨界面复用仍走 DK。
- 编辑器 Play 中往主仓拷 .cs 会触发重编+域重载（2~4 分钟），先 Stop 再拷。
- ☠ **离线拼的 ScrollRect 滑不动**：`ScrollRectFilter.root` 是 **GameObject** 字段，旧管线写成了 RectTransform 的 fileID ⇒ 运行时解析成坏引用，Awake 里 `root.GetComponent<IBeginDragHandler>()` 全是 null；子项挂了 EventTriggerListener（可点击的格子）会把拖拽交给 Filter，Filter 转发不出去 ⇒ 整个列表滑不动。判据：运行时反射看 `mBeginDragHandler/mDragHandler` 是否 null。修=root 指向 Filter 所在 GameObject（出货件 ActvRank 就是这样）；管线 `apply_spec_offline.py` 已修（2026-10-09 远航赛任务板）。存量离线 prefab 自查：Filter 块里 `root:` 的 fileID 必须是 `--- !u!1`。
- ✅ **离线 prefab 给文字加描边**：管线只建 TFWText，不带描边，浅色字压花底发虚。用 Unity 原生 `UnityEngine.UI.Outline`（guid e19747de3f5aca642ab2be37e372fb86，工程 147 个 prefab 在用）后补：`AIDocs/alliance/mobilization/ugui/add_text_fx.py <prefab> r,g,b,a 距离 节点名...`（幂等）。配色经验：金字/标题配深棕描边，浅字压蓝底配深海蓝描边。项目里另有一个重型字效组件（guid f8bd5262…，渐变+斜面+双描边，Queue_EventPopWindow 在用），做大标题时再考虑（2026-10-09 远航赛任务板）。
- ✅ **离线 prefab 嵌套原生件**（头像 UIPlayerAvatar 等）：`ugui/add_nested_prefab.py <prefab> <父节点> <实例名> <源prefab> x y scale`，格式照 ActvAC 成员页；代码 `WidgetContainer.AddSingle<UIPlayerAvatar>(go)` 每格只调一次。
- ☠ **原生道具格 UIItemTemplate 自带 Canvas（覆盖排序）**：盖在它身上的兄弟节点（遮罩/锁/勾）会被压到它**下面**，看起来像没生效。要压暗就改道具自身 Graphic 颜色（记住原色再乘，避免反复刷新越乘越黑，文字跳过保证数量可读）；锁/勾/红点放到道具框**外**（右上角外沿）。2026-10-09 远航赛船队页实证。
- ☠ 金色按钮上的深色字**不要加深色描边**，会糊成一团（只给浅色字压深底的情况加描边）。
- 验收流程：做完新界面派子 agent 用 UnityMCP 逐页截图拼 GIF + 联系表 + 分级 review.md（截图要和切页分两次 execute_code，ScreenCapture 在帧末写盘），主 agent 按 P0/P1 先改一轮再给用户看。范例 `AIDocs/alliance/mobilization/review_20261009/`。
- ✅ **录屏验收格式（2026-10-10 用户定）**：左右并排——左实机画面，右标注面板（当前步骤 / 黄框特写 / 事件时间线 / 规则），每步标【通过/BUG/待优化】。生成器 `KB\方法论\tools\x3_review_video.py <spec.json> <out>`。改 BUG 时也用它出「复现 → 修复后」对照。

### 弹窗遮罩 / 母版残留 / 多行文本（2026-10-10 远航赛通行证弹窗踩坑）
- **html-to-ugui 离线管线默认给 Image 开 preserveAspect**：全屏遮罩给了方形 sprite（如 `Common/whiteSquare.png`）会只画成 1080×1080 的中间方块。遮罩节点必须写 `'preserveAspect': False`；不给 sprite 也能画（同养成手册 `Bg`：无 sprite、黑色 a≈0.89）。
- **工程是 Linear 色彩空间**：黑色遮罩 a=0.92 实测仍透约 30% 亮度（背景像素 212→64），看着比设计稿浅，这是全游戏统一表现，别以为遮罩没生效。判断遮罩画没画，用截图取同一像素前后对比。
- **弹窗母版带全屏 `bg`**（别的活动的底图）：`--popup` 建完要 `remove_node.py <prefab> bg`。
- **i18n 多行文本别塞真换行**：写 Text tsv 的脚本如果写进真 `\n`，这一行会被拆成多行（续行变成孤儿行，游戏里只显示第一行）。权益列表一律拆成「图标 + 单行文本」的行节点；删 key 时顺手 grep 有没有不以 `TXT_` 开头的孤儿行。

### 界面里挂粒子特效（2026-10-10 远航赛幽灵船氛围烟）
- 工程有 Coffee UIParticle（`Coffee.UIExtensions.UIParticle`），界面是 ScreenSpaceCamera（根 Canvas 缩放约 0.005）。粒子挂在 UI 里，根节点加 UIParticle 即可，它会自动生成 `UIParticleRenderer` 子节点渲染，ParticleSystemRenderer 被它关掉属正常。
- ☠ **autoScalingMode 默认 Transform**：会把特效节点 localScale 放大到抵消 Canvas 缩放（实测 ×192），按 UI 像素调的粒子大小/位置会大 192 倍、全部飞出屏幕，表现为「完全看不见但 particleCount>0」。按 UI 像素做就设 `autoScalingMode = None`、localScale=1、scalingMode=Hierarchy。
- 氛围烟配方（可换皮）：烟团贴图 `Res/Effect/DigKeys/Texture/Smoke_180.png`（2×2 柔烟团，TextureSheet 随机起始帧）+ `Legacy Shaders/Particles/Alpha Blended`（`_TintColor` 是 ×2 亮度，0.8 合适；1.0 会变成白云）；颜色紫(0.66,0.48,1)↔淡紫白随机，峰值 alpha 底雾 0.26 / 上升烟 0.16，再低就看不见，再高就成脏紫块。换节日只改 startColor 和贴图。成品 `Res/Effect/ActvGuildRegatta/Prefab/Fx_UI_GuildRegatta_GhostMist.prefab`。
- 动效验收截序列帧：`EditorApplication.update` 里每 0.2s `ScreenCapture.CaptureScreenshot`，拼 GIF；单张截图看不出飘动。

### 活动排名页用 X3 通用排行条目（2026-10-10 远航赛，用户要求「后面要用 X3 通用的排行 UI」）
- 通用条目 = `Public/UIRankTemplate.prefab`（930×196）+ `UIRankTemplateSlotItem`：`WidgetContainer.AddSingle<UIRankTemplateSlotItem>(go).BindData(rankType, RankSlotItemData)` 自带前三奖牌 / 头像或公会旗 / 服务器名 / 积分，名字头像它自己拉缓存。行模板只放一个空 Slot，`add_nested_prefab.py <prefab> Slot Item <UIRankTemplate> 0 0 <缩放>` 嵌进去（386 设计宽 → 0.945）。
- 数据走通用 `RankMeta.ReqPullRankList(rankType, rankId, 0, 20, 0)`（单页 ≤20），监听 `TEventType.OnPullRankList`，**按 ack.key.rankType + key.ID 过滤**；按组分榜的活动 rankId = groupId（别传 activityId，`UIHelper.ShowActivityRank` 默认传 activityId → 空榜）。
- 前三名领奖台是活动自己的包装（金银铜台座 + 桂叶盾名次徽章），现役通用排行前三的风格参考：`Rank/img_rank_bg_3/4/5`、`WorldTend/img_cm_rank_icon_1st/2ed/3th`。
- ☠ HybridCLR 编译后检查（HotFixILPostProcessor）会拦「AOT 程序集里值类型泛型方法的方法组转委托」，如 `set.RemoveWhere(dict.ContainsKey)`（Dictionary<long,…>）——编辑器 Mono 能跑、真机 il2cpp 抛 MissingMethodException。一律写 lambda。
- 行底 `row_panel` 是**深蓝金边**底，不是羊皮纸：行内一律浅色字；需要深字的位置（名次底、领奖台）换浅色格 `bp_cell_free/voyage/captain`。

### 多语言实测清单（2026-10-11 远航赛切英文）
- 切语言：`UIHelper.ChangeLanguageAsync("en")`（execute_code 里用 `Cysharp.Threading.Tasks.UniTaskExtensions.Forget(...)`）；☠ 已打开过的窗口是缓存实例，languageKey 文本不会重新本地化 → 切完语言要看的界面必须**第一次打开**，或重进 Play，否则截到中英混排的假象。
- ☠ **AI 出的角标 / 印章别把字画进图**（「推荐」「已登船」之类）：英文版照样显示中文。一律出无字版，字走 i18n + 描边叠在上面。
- 卡片内一行文字统一 `FitTextSingleLine`，**上限用 prefab 原字号并缓存**（OnLoad 记 Dictionary）；直接拿 `txt.fontSize` 当上限会在每次刷新后越缩越小。
- 英文通常比中文长 1.5~2.5 倍：先把英文文案改短（策划可接受的说法），再靠缩字兜底；横幅类文字区两端要让出装饰结。

### ☠ 列表拖不动 / 子页点穿透（2026-10-12 远航赛实机，用户报「公会奖励没法下拉」「主界面没法滑动」）
- **根因**：html-to-ugui 管线默认 `raycastTarget=False`（只有 button/clickable 才开）⇒ 行底图、滚动区自身都不接触摸，**只有道具图标能命中**，从空白处起手的拖动没人接 → 列表不动。`ScrollRect/LoopScrollRect` 本身不是 Graphic。
- **修法**：滚动区节点挂一张**全透明可命中底图**：spec 写 `'color': [0, 0, 0, 0], 'raycast': True`（管线会建 TFWImage）；不走 spec 重建的界面（主界面 `LaneList`）代码里补：`GuildRegattaUIHelper.MakeTouchable(go)`（已有 Graphic 就跳过）。**新建列表一律带上**，别等实机报。
- **子页穿透**：子页（奖励/排名/船队/功勋/任务板）全屏底色 `Bg` 也是 raycast=False ⇒ 点/拖子页空白处会打到**下面主界面**（航道、「去做任务」）。修：`Bg` 加 `'raycast': True`；根节点已被 `fix_bottom_inset.py` 让出底部页签栏，不会挡切页。
- **判据（Play 模式）**：`EventSystem.RaycastAll` 在列表中间打一枪，`hits[0]` 应是滚动区自身或行内控件，`ExecuteEvents.GetEventHandler<IDragHandler>` 应落到 ScrollRect；落到别的 canvas（如主界面 LaneList）= 穿透。
- 🪤 **模拟拖动的假阴性**：从按钮/道具（`EventTriggerListener`）上起手时，`ScrollRectFilter.FilterEvent(BeginDrag)` 用 `pressPosition - position` 判方向，**位移为 0 ⇒ 判成不是竖拖、不转发**，列表不动。真手指过拖动阈值才 BeginDrag，不会这样；脚本模拟要先挪 ≥20px 再发 BeginDrag，否则会误判成「道具上拖不动」。


## 「字体不像 X3」= 缺字效，不是字体文件（2026-10-12 公会远航赛）
- X3 全工程 TFWText 都填内置 Arial（11k 处），运行时 `UIFontFallbackPatch` 按语言换成随包字体 ⇒ **换字体文件没用**。
- 用户说「不是 X3 常用字体」实指**字效**：工程里 fontSize≥40 的标题 3452 个，1851 个挂 `BetterOutline`、487 个再叠 `Gradient2`。
- 标准标题参数（同参 197 处，源 `Abyss/UIAbyssBattleMain`）：字色 (1,0.965,0.816) + BetterOutline 深棕 (0.286,0.122,0.09,0.78) 偏移 (3,-3) 带投影 + Gradient2 竖向 底 #E7BC67→顶白；小字只要 BetterOutline (2,-2)。
- 离线 prefab 一键套：`AIDocs/alliance/mobilization/ugui/add_title_fx.py <prefab> <title|label> <节点名...>`（幂等）。
- 选中页签别用深色字（压不住描边），改浅色字 + 页签底图区分。

## 滚动列表底边渐隐 / 子页叠底栏的两个坑（2026-10-12 公会远航赛）
- **RectMask2D.softness 在 X3 没效果**：工程 Image 走 `UI/ImageNormal` shader，不读 softness ⇒ 半截格子还是一刀切。做法：滚动区底边上压一条渐隐图（白色 alpha 上0下1 的 16×128 小图，`color` 调成底图色），见远航赛任务板 `Img_ScrollFade`。
- **子页是叠在主界面上的独立窗口（sortingOrder 200 > 主界面 150）**：底栏若有高出木板的部分（舵轮/页签拱顶），子页底边让位必须让到**最高点**，否则被子页盖平；底栏上沿透明缝里露主界面背景 ⇒ 主界面在底栏后面垫一条子页底色、开子页时显示（`Img_TabBarBack`）。别想着把底栏 overrideSorting 提到子页之上：弹窗也是 200，会把底栏画到弹窗遮罩上面。
- AI 出的长条底框常常**下沿透明**（只有装饰伸到底）：落库前量一下「中段不透明行范围」，不到底就把木板下半拉伸垫底再叠原图。

## 🪤 公会成员表：PullUnionMembers 回包不进 UnionMeta.UnionMembers（2026-10-12 远航赛本期功勋弹窗实测）
- `UnionMeta.UnionMembers` 读的是 `mUnionInfo.members`，没进过公会成员页时是空的；`PullUnionMembers` 回包 16 人，`UnionMembers.Count` 仍是 0。
- 做法：注册 `TEventType.OnUpdateUnionMembers(long unionId, Dictionary<long, UnionPlayer> members, int maxNum)`，界面自己缓存回包成员，查名字/职位先查缓存（范例 `UIActvGuildRegattaSeasonMerit.GetMember`）。
- 职位名 = `TXT_UnionClass_Name_{classCfgID}`（5 = 会长，1 = 成员）。

### 无头新建弹窗 + Play 模式中渲染验收（2026-10-15 猜酒杯蜕变窗实证）
- **建窗**：`AssetDatabase.CopyAsset` 克隆同族现役窗（带 Canvas/UISafeArea 壳）→ `PrefabUtility.LoadPrefabContents` 改节点 → `SaveAsPrefabAsset`；新节点一律 `Instantiate` 现役节点再改（字体/描边/按钮组件跟着来），Auto 绑定类可手写。脚本经 `KB\方法论\tools\unity_bridge_exec.py` 跑（execute_code 方法体**禁 using，类型全限定**）。
- **验收**：`EditorSceneManager.NewPreviewScene` 里实例化 prefab + 临时相机 → RenderTexture → PNG（模板 `tools\unity_preview_scene_shot.cs.txt`），**Unity 在 Play 模式也能跑、不打扰运行中的游戏**。
- **TFWImage.color 是乘色**：同图叠一层乘深色做「半透明剪影」可行，但 alpha 0.80 只压到原亮度 48%，要按实测亮度定档，别凭 alpha 数字想象。
- **直推 df 撞车**：推送期间 df 被别人合入会 `cannot lock ref`；按新 tip 重新 read-tree + 同 blob 造提交再推，先核对自己的文件在新 tip 上没被别人改过。
- **Unity 长时间 Play 中验编译（2026-10-16）**：别 Refresh/RequestScriptCompilation（默认「Recompile And Continue Playing」会打断别人的 Play）。离线编：复制 `client\Library\Bee\artifacts\*\GameMainLogic.rsp`，改 `-out/-refout` 到临时目录、补上新增 .cs 行，跑 `"<Unity>\Editor\Data\NetCoreRuntime\dotnet.exe" exec "<Unity>\Editor\Data\DotNetSdkRoslyn\csc.dll" @rsp`，exit 0 即过。Git Bash 下别追加 `/nostdlib` 等斜杠参数（被转成路径）。新增 .cs 的 .meta 要手写（抄同目录 MonoImporter meta 换 guid）。
- **给现役按钮族加同款新按钮**：图标内含铜圈的按钮（如猜酒杯 SeaBtn*），把现役 sprite 按半径切成「圈」和「内盘」两张（内盘作 Mask 图），动态头像放 Mask 里、圈压顶层，与原按钮族视觉一致且零出图。
- **Play 中热重编译会把游戏打坏（2026-10-16 实证）**：Refresh 触发「Recompile And Continue Playing」后界面黑屏、控制台连串 NullReferenceException；验客户端改动一律先退出 Play → 编译 → 再进 Play（重新登录本地服约 30s）。

### ☠ 运行时补组件别用 `??` / `is {}`（2026-10-16 猜酒杯动效实机）
- `go.GetComponent<CanvasGroup>() ?? go.AddComponent<CanvasGroup>()`、`if (go.GetComponent<X>() is { } x)`：编辑器里取不到组件返回 Unity「假 null」，C# 的 `??` / 模式匹配判它非空 → 下一行访问抛 `MissingComponentException`。实测把整段 async 演出打断（横幅、下沉全没播，上关的勾留到下一关）。
- 写法：`var g = go.GetComponent<X>(); if (g == null) g = go.AddComponent<X>();`（`==` 走 Unity 重载）。纯表现的 async 段再包 `try … catch (Exception e) when (e is not OperationCanceledException) { Debug.LogException(e); }`，别让表现异常卡住结算 finally。
- 克隆体复位位置用 `anchoredPosition` 别用模板的 `localPosition`：模板根与克隆体根 rect 不同，localPosition 会差（猜酒杯差 60px）。
- 实机连拍验动效：`EditorApplication.update` 回调里每 0.1s `ScreenCapture.CaptureScreenshot`，配反射调私有方法走真实流程；脚本范例 `KB\产出-交互原型\X3_猜酒杯动效方案_20261016\_生成源\build.py`（REAL 段）。
- ☠ 给人看的动效录屏别用逐帧 `ScreenCapture` 连拍（每帧卡主线程，回放像幻灯片，用户 10-19 退回）。正确做法：`unity_focus.ps1` 把 Unity 切前台（失焦会降帧）→ 临时 `GameView.maximized=true` → 用 bridge 读 GameView `position` 算出游戏画面屏幕坐标 → `ffmpeg -f gdigrab -framerate 30 -offset_x/-offset_y -video_size <偶数宽高>` 实时录 → 录完 `maximized=false` 还原。libx264 要求宽高为偶数。
- ☠ 录屏前后屏幕缩放被改过（10-19 用户另一会话调 175%↔150%、按 Win+Ctrl+Shift+B）⇒ Unity 窗口在 100% 副屏上却仍按主屏 ppp=1.75 画，GameView 画面偏右被裁、gdigrab 坐标全错。判据：bridge 读 `EditorGUIUtility.pixelsPerPoint` 与该屏实际缩放不符（`GetDpiForWindow`=96 但 ppp=1.75）。修：Win32 `SetWindowPos` 把 Unity 主窗口拖到主屏再拖回、`ShowWindow(3)` 最大化（逼一次 WM_DPICHANGED），再用 GameView `minScale` + `SnapZoom` 适配面板；不用重启 Unity。录屏坐标每次开录前现算，别沿用上次的 offset。
- ☠ 克隆别的界面的视频节点（带 RectMask2D）再给它设 localScale≠1：裁剪区按缩放前的 rect 算，人物下半身被整块切掉，看起来像「位置不对 + 一块深色方块」（10-19 猜酒杯蜕变页）。视频不需要裁剪就删掉 RectMask2D；要缩放就改 sizeDelta 别改 scale。
- ☠ 克隆来的标题文字组件可能本身是 `enabled=0`（源界面的标题被别的节点替代时会关掉），字设上了也不显示——新界面标题空白先查 TFWText.enabled。
- 立绘 / 视频人物要「站在」场景里：脚下必须有落地物（地毯、台阶、光圈），纯地板会像悬空；改背景图比加阴影可靠（UI 阴影贴图实测未能显示，原因未查清）。

### ☠ ModelDisplayConfig 模型实例按 DK 共用（2026-10-20 星际挚礼累充）
- 两个界面显示同一 DK 的模型时共用一个实例：上层界面打开会把模型借走（下层 `RefModelManager.mCurModel` 变 null），关掉才还回。
- 下层若对模型做了改动（关渲染器 / 切节点 / 置空 EffectReference.watchRenderer），**跳转前要同步还原**，否则会带进上层界面；下层的异步循环遇到模型为空要**暂停等回来**，不能直接 return（否则回来后状态停在一半）。范例 = `UIActvCumRecharge.CitySuit.cs` 的 `RunSuitCarouselAsync` / `RestoreSuitFullForJump`。

- **代码建 UI 时图显示成白块（10-23 家园 demo）**：`Common/Shared`、`VisitLike`、`Main` 等目录的图打在按需加载图集里，代码 `AssetDatabase.LoadAssetAtPath<Sprite>` 拿到的 Sprite 在 Play 时要靠 `SpriteAtlasManager.atlasRequested` 回调才有贴图，没人响应就画白块（控制台有 `atlasRequested wasn't listened to`）。demo/编辑器工具里改用原贴图：`Sprite.Create(LoadAssetAtPath<Texture2D>(p), 全图Rect, 中心, src.pixelsPerUnit, 0, FullRect, src.border)`，九宫格边照抄原 Sprite。正式界面走 prefab + 图集，不受影响。

### 集卡卡牌星级节点扩档（10-28 节日集卡册 6 星）
- 星级显示=MiniGameCard.prefab 的 Card/RarityList/R1~Rn（Flare_Glow_* 光底），由 MiniGameCardItem.CardStars 列表按 Star 开一个。扩档：prefab 复制最高档节点改色 + 加进 CardStars；其它按 R1~R5 写死的界面（UICardBook/CardSpecialItem/UICardGetRewardItem/UIFirstGetCard/CardOptional）统一走 `MiniGameCardItem.ShowStarNode(nodes, star)` 或 Mathf.Min 兜底，超出节点显示最高档，老 prefab 不报错。
- 高星动效不用新组件：节点下挂 Rays(旋转)/Sparkle(子节点 CanvasGroup 闪烁)，在 Refresh 里 DOTween 播，OnDisable Kill。验证=Play 里临时 Canvas 摆 MiniGameCard + 反射调 PlayHighStarFx，DOVirtual.DelayedCall 连拍 ScreenCapture 拼 GIF。

### 活动「登录弹窗 / 开启提示」现成做法（2026-10-29 远航赛查实）
| 做法 | 入口 | 行为 | 限制 |
|---|---|---|---|
| `ActvOnline.DailyPopup=1` | `UIHelper.Update.OnActivityDayUpdate` | 每日首登按 groupID 去重，Push `UIActvMainPanel`（活动中心）；SevenLogin/ResignLogin/NewQueue 例外直接推各自界面 | 只适合进活动中心的活动；每天都弹 |
| 专属警告窗 | `UIHelper.ShowActvInvasionWarning` → `UIActvInvasionWarning` | OnDayUpdate 时有入侵就推 | 要专属 prefab/美术 |
| 只弹一次 | `UIHelper.OnDrawCardDayUpdate`（抽卡 UP 首次展示） | `GamePlayerPrefs.GetBoolByRole(key)` 去重 + `WndMgr.Push` | 本地记录，换设备会再弹一次 |
新增一类：在 `UIHelper.OnDayUpdate` 里加一个 `ShowXxx()`，照第三种去重。远航赛方案见 KB `X3_联盟总动员/00_交接文档.md` §6.5e。

### 节日活动底栏与奖励栏（2026-10-29）
- 独立子页复用活动底栏时，必须遮住下层底栏；如果设计需要染暗，用 RGB 而非 CanvasGroup.alpha，避免透出下层图标。**本节日集卡册按用户2026-10-30最新确认：未选中保持正常亮度，选中只加光框，不缩放、不加下划线**；此限定不扩展到手册普通/黑金书页签。长页签按实际字宽适配。
- 同一章名下的奖励信息使用简洁信息栏，避免连叠两条同款卷轴。整屏截图同时检查价格/附赠/限购行与边框留白。实例：UI验收_20261029，MR !4702。

### 集卡册完整复验复用案例（2026-10-30）
- 录屏实际使用 `x3_game_rec.start→真实控件点击→finally stop→build→x3_review_rec.compose`；案例入口 `D:\KB_录屏过程稿\产出-本地化与美术\X3\节日集卡册\UI复验_20261030\README.md`。同目录脚本与75.8秒视频覆盖11步；截图串片只算页面取证。
- 标准礼包名称绑CPack.Name，别只补整页标题；参考行的限购在购买区上方。气泡Root和bg都是底图，深色样式必须同步处理并测试缓存复用后的浅色恢复。

### 缓存活动子页的动态预览生命周期（2026-10-30，3791实证）
- 适用范围：`UIActvMainPanel.ShowSub`托管且缓存的活动子页。隐藏宿主后恢复可能只恢复焦点，不保证再次执行子页`OnShown`；不能在`OnHidden`销毁仅由`OnShown`创建的展示节点。3791五项预览实测子节点6→1（仅Template），重开仍1。修复为在隐藏时保留预览克隆，配置变更仍由`RefreshPreview`先清理重建，父GameObject真正销毁时由Unity回收子节点；不改变计时器、Tween、视频等必须停播的清理规则。
- 排查：先数实际UI树节点；`WndMgr.Get(id)`在隐藏时可返回null而缓存节点仍存在，隐藏态用`UIRoot.GetComponentsInChildren<Transform>(true)`读取真实节点，不把注册表null当资源已销毁。只调用私有重建方法可用于定位，不能作为修复或交付状态。
- 验收固定五路径：初开／每日子页返回／阶段子页返回／关闭宿主重开／真实重登。源SHA`57a3a062...`已实际Unity编译exit0；五路径各5项图标名称完整。连续片与布局绑定、源码哈希证据入口：`KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/验收/老虎机预览生命周期修复/gui-evidence.json`，最终视频08_v2；QA奖项映射与整体界面包装不因本缺陷修复一并放行。


### 连续验收点击与奖励窗口映射（2026-10-30，节日集卡册）
- 真实点击坐标取 `RectTransform.TransformPoint(rect.center)` 再转屏幕；`transform.position`是pivot，右上pivot的关闭钮会点到透明边角，错误命中父遮罩。必须先做EventSystem.RaycastAll并核首命中归属，不能绕过遮罩直接调点击回调冒充可点。
- 窗口prefab根名不保证等于C#类型：根`UIGetReward`实际类型`UICardGetReward`；真实收集按钮`CardRoot/Bottom/Button2/Button1`。章节奖励`UIItemReceive`确认是`Root/Btn/UIBtnCommon`。动画退场需等待焦点/遮罩释放后再点下一页，不能把自动化太早点击记为产品BUG。
- 本轮实际58秒连续片、步骤、服务端橙包-1/卡+3及版本指纹唯一入口：`E:/X3AlbumVerification_20261030/report_handoff.json`。首页领奖后限时自选宝箱浮入口遮章进度仍待修，不能把此案例引用成全功能/发版通过；失败过程稿保留。

### 单礼包弹窗播视频（UIPackCommonPop，2026-10-31 整理）
- 入口：`client/Assets/Scripts/UI/Recharge/UIPackCommonPop.cs`。礼包表 Pack.RoleImg 填 `DK_video_` 开头的 DK，就隐藏静态立绘、改到 `Root/VideoRoot` 播视频（VideoRoot 不能挂在 Mask 下面，否则渲染会坏）。
- 已有三种分流：纪念卡 `DK_video_`（用 prefab 默认窗口，非循环）；海妖议价 `DK_siren_bargain_` 和套餐餐盘 `DK_video_meal_pack_`（各自有 WINDOW_SIZE/POS 常量，循环播放，不暂停 BGM）。新增一类视频礼包（例如 9:16 场景化换装视频）= 照这两类加一个前缀常量 + 窗口常量 + 循环标记，别直接用默认窗口（尺寸是给纪念卡的）。
- 透明视频靠文件名 `_sbs.mp4` 判定；不透明场景视频不要带 `_sbs`。
- 礼包里要看真实皮肤，用 `UIHelper.ShowHeroSkinPreview(皮肤ID)`（UICombinationPack / UIMultiTierPack 先例）。
- 这个弹窗本身只显示限购次数，不显示剩余时间；限时礼包要倒计时得核实或补。
- 尺寸：`UIPackCommonPop` 的 Root 是 1020×1340（约 3:4）。9:16 竖视频直接放进去只剩约 430 宽，主角会变小。视频礼包的弹窗版要左右分栏（左栏视频约 560×996，右栏内容），页签版用视频铺满全页、内容压在底部面板上（出视频时要把主体放在画面上 2/3）。范例：`KB\产出-本地化与美术\X3\节日黑金皮肤礼包_20261031\给礼包代码窗口_界面交接单_20261031.md` 第二·五节。


### ActvType87直购礼包双入口与真实MCP命中（2026-10-31实证）
- 同一个ActvOnline.ActivityBoundPacks单包可负责自动弹窗与节日页签。新UIType路由弹窗，指定UIOverride路由活动子页；87无玩法Condition时须在GetActivityUIType旧早退前加精确旁路，且页签准入和View.ShowCheck共享有效礼包判定，不能让缺失/售罄礼包留下空页。礼包新增/购买/删除/延迟开始均通知父页签刷新；删除前缓存cfgID，View缓存实际giftID，不能等删除后再反查。
- UIActvMainPanel.Pages本身是全屏1080×1920，并非扣完标题/底栏的内容区；独立子页要自己留导航安全区。黑金例上120/下220后购买按钮不落底栏下；源主商品模板的数量标签是横排x344，缩赠品格后必须收回图标并随格宽减10设置宽度。数值/最终格数变化后复验。
- 视频主体布局不能只看一张瞬间：本例开头浮空/腿部特写是已确认源片自带镜头；直接读源MP4逐秒对比，再判断是否接入裁切。9:16 Fit、封面先出、非循环末帧通过真实播放器time=duration/playing=false验证。
- 改LocalizationMgr.CurrentLanguage只换字典，不等于界面文字已刷新；原设置页UISettingLanguage.CheckCurSelectLanguage会对UIRoot所有TFWText调RefreshLanguageContent。长文本验收应走同一刷新，再检查标题/染色/加赠/预览，不能只看倒计时变了语言。
- MCP点击先取RectTransform.rect.center→WorldToScreenPoint→EventSystem.RaycastAll，确认首命中为目标或其子物体，再对首命中派发pointer down/up/click。直接ExecuteEvents到目标只能证明回调，不足以证明按钮没被遮罩挡住。黑金六次真实命中均通过，连续片配real_pointer_hits.json。
- GM删除旧活动不会立即清掉当前客户端的旧实例，复开可能临时出现同cfg双页签；先真实重登清旧缓存，不据此改生产枚举逻辑。售罄重登可能不再下发礼包实例，GetGiftPurchaseNum=0不能据此说已购丢失，应核礼包不可用、永久皮肤/穿戴/权益与服务端持久化。
- 完整代码/决策/换皮/FINAL与WIP入口：KB/产出-本地化与美术/X3/节日黑金皮肤礼包_20261031/_目录说明.md；实机证据在Unity接入验收_20261031。正式数值/GSheet/DLC/真实支付不因本地录屏通过而放行。


### 皮肤礼包纯视频与文字入框（2026-10-31二轮实证）
- 同一人物视频外不能铺另一构图/动作的人物静态场景，否则边缘房间与人物一定跳变；无人物纯色底、视频、首帧封面和点击区共用同一9:16矩形。加载封面取第0帧，不能先闪完成态再播原皮。保留已确认源片镜头，不用拉伸补边。
- 嵌套Top子节点要先换算父级pivot/anchor带来的偏移；顶部标题与倒计时单独保留区域。倒计时文字stretch到背景内侧，禁260固定宽+Overflow。
- Unity Text启用BestFit却设置VerticalWrapMode.Overflow时，多行长文本不会按框高缩小：本例DE/RU标题preferredHeight118>94且font52，改Truncate后实际used41，完整入框。preferredHeight以原字号估算不能代替实际BestFit/字形复看。CN单行通过不能替代DE/RU。
- 赠品区按真实格数算行/列、标题与购买区位置；正式数量变化后重验。双入口6态及87秒真实连续片入口：KB/产出-本地化与美术/X3/节日黑金皮肤礼包_20261031/交付_布局修正_1750/README.md。源码与Prefab四文件未提交由礼包owner统一整包提交，本地测试bytes不提交。


### 固定标签多语言默认单行（2026-10-31 leader补验）
- X3固定标题/加赠标签/预览按钮默认用UIHelper.FitTextSingleLine，而不是Wrap+BestFit。先实际赋翻译和数据，再量preferredWidth；只量本地化key会得到错误字号。明确设计允许多行的正文才用Truncate+BestFit限定高度。
- 黑金双入口实证：页签俄语加赠字号25/width165≤170、预览字号18/width157≤160，均lineCount=1；德语33/22。不能把“框里能放两行”当符合单行规范。
- 染色是视频左上角的小号金底黑字标签：复用金色底框，清掉克隆标题自带的BetterOutline/Gradient2效果，不混成红色折扣章。位置按视频rect推导。
- 证据优先入口：KB/产出-本地化与美术/X3/节日黑金皮肤礼包_20261031/交付_标签单行补验_20261031；114.6秒连续片、6态实读、4次首命中预览返回、全片解码与GUI finish通过。500角标保留，源片人物质感另项，不因UI验收放行。


### 权益奖励同格与价格模式验收（2026-10-31黑金第二轮）
- 赠品含权限/通行证时，不能只把票券PNG放进队列：复用同一ItemUnitView的底框/数量位置，权益图标与x1自定义显示、onClick接权益说明，showTips=false，不伪造背包物品ID。本例证书气泡保留19.99/21天重计口径。
- 侧栏紧凑组按预览按钮下缘定加赠栏上缘，而不是把加赠栏底部吸在页面底部；本例根顶部坐标398→434净空36，三语不变，格数变化仍需验。
- 价格验收先读服务端PayMeta.PurchaseMode：MODE_CASH=1，MODE_GOLD_BRICK=2。4,999+金条是全平台金砖模式，不是Editor特殊样式；原生RequestSwitchShopMode到1并等ChangePurchaseModeAck err0后才验现金$49.99。只ForceCashDisplay但仍走扣金砖是错误显示，不可用作修复。
- 价格下500来自UIBtnPurchase.RefreshIntegralDisplay，TaskType900/902累充积分，不凭图猜成VIP。真机现金价取SDK本地化，Editor fallback取CPackPrice.Dollar/100；Editor现金调试非真实扣费。不要把录屏UI检查说成真商店支付通过。
- 通用UIBubbleTip10秒自动关：MCP多次往返再检查会观察到null，需首命中点击后立即读IsActive或延迟1帧取证。直接delegate调用仅排查，不作命中证明。
- 最新证据与可接管三文件patch：KB/产出-本地化与美术/X3/节日黑金皮肤礼包_20261031/交付_证书左栏现金验价_20261031/README.md；92.8秒连续片、6态、服务端现金模式Req/Ack及同轮SHA，GUI finish通过。


### 皮肤头像入口、品质底与紧凑视频弹窗（2026-10-31用户20:22修订）
- 皮肤预览入口照现役UIActvCumRecharge.ShowSkinVideoPreview：HeroBtn头像读CHeroSkin.DKHeadIcon、点头像ShowHeroSkinPreview，文字用Text_Hero_Skin_Show“皮肤预览”放头像下，不随手替换成长条文字按钮。原型资产UIActvCumRecharge.prefab/Root/Animation/Page/CumRechargeGallery/PreviewWindows/HeroBtn；克隆后激活Avatar/Icon。
- 头像约124宽，不代表说明只能124宽：说明可用整栏200宽，翻译绑定后FitTextSingleLine，本例俄语从148宽/14号改善为200宽/18号，仍单行。实际头像命中和返回两入口都录到。
- ItemUnitView.frameImage默认img_cm_bg_iconkuang只是褐色基础格；UIHelper.SetItemQuality对icon的材质描边不等于品质色底。证书应复用CommonNew/img_cm_bg_iconkuang_gold.png，与钻石同套金色填充品质底，保留x1；不要把品质徽章GetQualityDkByQuality误作背景。
- 弹窗密度先固定购买/积分脚注区，再由头像+赠品行倒推视频下缘；视频保9:16，收窄底板以减空白。本例720×1780、视频664.875×1182，左右空白73→28；用原生W4 Pack19243实际礼窗对照，非照截图试坐标。该脚手架已验3个加赠，正式格数改变必须重验。
- 用户最新明确真人手没问题：保留原视频与第0帧封面，原“无手封面”待办撤销。不得沿用旧leader建议继续换封面或剪片。
- 最新唯一入口：KB/产出-本地化与美术/X3/节日黑金皮肤礼包_20261031/交付_头像预览紧凑品质底_20261031/README.md；90.8秒FINAL片、6态、头像首命中、W4三图对照和本轮SHA齐。技术GUI finish通过不替代用户视觉确认，旧第4轮视觉通过已撤回。


### ScrollRectFilter 列表原生点击取证（2026-11-02海妖阶段）

- 自动验收点击列表按钮要复现 PointerDown→PointerUp→PointerClick，并复用同一 PointerEventData。ScrollRectFilter 的 PointerDown 会写入点击时间，单发 Click 会被 fClickableTime 条件丢弃；ExecuteEvents 返回 true 只表示找到了 handler，不代表业务请求已发。用服务端Req/Ack与资产状态证明。
- 回收池会把列表实例重命名为 free，不能仅凭父名判为每日礼包。先查完整层级、绑定数据与已领状态，再将点击范围限在当前列表。
- 配方：海妖挖孔排行榜_3768/收口_20261102/实机验收/stage_164447，71.6秒连续片；两个原生领取、真实扣铲、重登和服务端1017003防重均有证据。


### 海妖4:5视频进入方形原生预览的裁切判据（2026-11-02）

MechaSkinPreview/MechaSkin直接构造VideoPlayerData而未填m_ScaleMode；该类默认ScaleAndCrop。普通待机864x1080进方形预览会裁头冠/尾鳍；独立全屏资源样片显式ScaleToFit可全幅显示，只能证明资源完整，不代表修复原生页。必须分别取原生页和播放数据作证，不以素材帧完整代替界面边界验收。本轮只改40020203资源引用，未擅改主仓C#；原生裁切与阶段模板标题/进度缺失保留WIP。传奇皮肤页本轮实读选中40020203、新头像一致，两档行军原生点击均能打开，撤销旧“入口未核”的延续结论。证据：海妖挖孔排行榜_3768/收口_20261102/实机验收，新资源79秒/行军29秒；`E:/X3SirenLegendAcceptance_20261102/postreload`。


### 海妖原生视频适配与同纹理刷新（2026-11-03，已撤回的代码方案）

> 用户23:50否决按皮肤ID特判，65b三CS已从当前WT撤回；本节只记录现象和旧实验，禁止当当前接入配方复制。采用下节资源路线。

- 两原生入口对40020204显式ScaleToFit仍不足：AVPro DisplayUGUI.ScaleMode setter只赋字段，同URL复用旧网格UV。TFW桥只在模式真正变化时Graphic.SetVerticesDirty，实测相同纹理Crop UVv0.1..0.9→Fit0..1。重复/默认setter不额外重建。
- 普通回退SeaDragon子Renderer倍率1.8、一期/传奇0.6，均无Collider；ResetScale粒子分支不归一。仅普通展示ModelScale用0.8/3（同族归一+20%摆尾余量），复用其他皮肤恢复序列化初值，不改相机/prefab/媒体。传奇大窗现役摆尾触右缘保留，不能用小窗通过冒称大窗完整。
- 取证以正式编译源码/MVID为准，不将反射原型作通过。唯一74472临时3CS备份→正式编译→连续两片→原字节还原/再编译→6表与DK全量还原→账号与桥关闭，避免污染下个窗口。当前可审源65b9064aabc，独立8/9仅正式投放block保留。证据：海妖皮肤/提亚马特_二期_20261016/普通紫色_高级橙色_20261030/已有成品接入_20261102/三处界面修复/README.md。


### 单个皮肤比例与模型倍率优先资源侧适配（2026-11-03海妖当前方案）

- 先在同一原生窗口比较现役一期/传奇与新普通视频的尺寸、UV及模型层级。默认ScaleAndCrop面对方片无多余裁剪，4:5素材进入方窗则丢上下；不因单个素材改全局默认或按皮肤ID加C#特判。此约束适用于本案比例/模型大小问题，不泛化成禁止一切界面代码修复。
- 普通既有视频保留整个前景等比缩入1080方片（768×960居中），同片强模糊背景补四周；原成品、meta、DK不动。只背景underlay裁切，前景不裁。模糊横向拉伸条纹和镜像重复尾鳍版本已判退，不复制。
- 普通/一期/传奇均可能无Collider，不能凭缺Collider下结论。实查子Renderer实际倍率普通1.8/同族0.6，独立普通prefab仅内部Root设0.8/3，并新增独立GUID/DK；保持普通红色模型、原动画材质和事件，不借一期紫特效。该模型DK同时进入预览/行军/地图，必须明示影响面；本次原生预览和行军通过，真实地图战斗未测。
- 资源导入后旧GameObjectPool仍可复用之前倍率：先关闭所属预览、清unused pool再用原生入口重开，读取实际meshScale；不能靠运行时强改Transform冒充资源生效。原生小窗meshScale.48、行军父倍率后.32均有取证。
- 同一个共享Play只受控导入资源，源码净C#差异0，无主CS写入/重编/Play切换；本轮录像后恢复原视频/临时资源/六配置全量缓存与逐键DK集合、原账号，再STOP交回。代码旧片不能证明新资源路线。最终源6019、普通36.2秒/55.4秒连续片及交接从海妖皮肤/提亚马特_二期_20261016/普通紫色_高级橙色_20261030/已有成品接入_20261102/资源侧适配_20261103/README.md接管。

### 连锁礼包档位的购买按钮：必须 `ShowChainPack(活动实例ID, 档位PackID)`（2026-11-03 !4971）
- 连锁礼包（Pack.PackType=11，`Pack__ChainPack.tsv` 的 PackList）的档位**没有自己的礼包实例**，实例 ID = 活动实例 ID。`UIBtnPurchase.Show(packID)` 把档位 ID 当实例 ID 下单 ⇒ 服务端回 `ErrCodeGiftCfgNotFound`（「礼包不存在」）。
- 剩余次数也不能用 `SetPackBasicInfo` 的 `GetGiftPurchaseNum(packID)`，要 `GetGiftInfoByID(活动实例ID).GetBuyChainCount(packID)`。范本：`UIChainPack.ChainItem.cs`、`UIHeroExchangePack.PackItem.cs`。
- 易踩入口：道具「+」走 `UIHelper.TryShowActvWindowPack`，ItemObtain ObtainType=10 的 Value 填连锁礼包档位时会打开 `UIHeroExchangePack` 竖排列表（10-16 30fe04e90ef 加的分支）。新做「+ 直达礼包」类入口，先看要买的是不是连锁档。

### 购买预览与确认共用状态快照（2026-11-03 多倍券，离线验证／实机待验）

- 只检查请求发出到Ack返回之间的状态会漏掉“开窗展示后、请求发出前”的变化。例如首充0时预览基础奖励×2，另一入口消费首充后再确认，请求和Ack都读1仍会放行旧预览。预览生成时应记录首充次数、支付模式/实际价格、所选券参数、过期道具替换依赖等快照；状态变化只重建一次，确认先发现变化则重建并返回，要求玩家再次确认，Ack再核请求/展示/实时三者一致。
- Prepare只返回凭证，自动继续购买由仍可见且同一代的窗口决定；超时或关闭仅撤掉客户端继续回调。没有服务端取消证明时，不能把界面关闭写成“券已退回”。显式重试复用同requestID，忙态与一次完成锁防重复下单。
- 直接抽取原样源码方法做隔离行为回归可覆盖这些状态反例，但不能证明原生控件、SDK或真实支付生效。本案旧反例失败、新33项通过，源与证据入口：`KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/GUI补齐_20261103/README.md`；!4876 WIP，当前Unity与连续MP4尚未验收。


### 共享实机桥录屏：新QA活动锁、ScrollRect事件与场景内存（2026-11-03）

- 新QA跳过Guide不等于Activity功能1022已解锁。UIActvMainPanel.ShowActivityInfos会直接CloseSelf；先核FunctionUnlockMeta.IsUnlock。官方GMUnlockFunction只改服务端Data，该场景真实重登后客户端才同步，不把中心立即关闭误记成prefab缺失。
- 带ScrollRect过滤的领取按钮，单发ExecuteEvents.pointerClick可能没有真正执行已绑定Click；本案无ReceiveActivityRewardReq。按用户bridge-only口径反射m_EventOnClick现役委托后，仍走原生OnBtnClaimTrigger/客户端校验，服务端Req/Ack0、received和资产+1都核实。ItemUnitView调用原生OnClickIcon会走ShowTips；只调onClick字段不一定包含默认道具详情。先确认目标唯一、可见及真实绑定，不注入业务状态。
- 登录参数只在已加载GameBoot对象内存设置，不SaveScene，不往叠加清单放.unity。备份17项有类型/存在性的偏好，包含全部7个AccountGuard以及上次渠道/退出位；结束精确恢复，原GameBoot磁盘SHA不变。
- 录屏复用x3_game_rec+x3_review_rec；当前主机高分辨率合成曾OOM，限制ffmpeg decoder/encoder线程2、filter_threads/filter_complex_threads1后可合成。保留真实帧时间；30fps输出不代表真实采样30fps。失败重渲染不重放交易。
- 实证入口：第3包_20261030/GUI补齐_20261103/实机录屏_R3/README.md；实际6片与业务日志在D:/X3SlotGuiAcceptance_20261103_R3。现有视觉缺陷保留WIP，桥流程成功不代表GUI整体通过。


### SlotMachine R5：重进视频、非Stack结果与缓存模板清理（2026-11-04）

- 首轮互斥隐藏图文后，GetComponentInChildren默认排除inactive；重进RefreshSymbols可在OnShown视频恢复前NRE。需includeInactive=true，不能只补媒体起播。原EffectDisplay自动停播与RVideoPlayer首帧海报生命周期要统一到本页，重复焦点不重复创建。
- Window+Stack隐藏活动宿主会让结果背景露世界；本页改Window+None并保全屏Mask拦截。结果关闭需刷新服务器资源Ntf后的余额；三图按Ack.symbols、奖励按完整Ack.rewards，勿凭图标反推奖励。
- 已加载模板的LegacyGradient2可因域缓存仍是活组件，RemoveMonoBehavioursWithMissingScript报告0仍会重新写出旧GUID。仅在专用克隆上按_gradientType/_blendMode/_modifyVertices/_effectGradient四字段移除，保存后扫描旧GUID并走正常门禁，再录最终序列化字节。
- 本页标题限定宿主Panel/Pages父链，OnHidden还原原activeSelf；勿改全局宿主。共享Unity备份/还原用同轮68原像与-uall的1318status逐字节比，17偏好/Boot内存/原MVID/桥退出齐再交owner。
- 当前待审实现56a1c0449b5，六连续片/九状态技术验收通过；未覆盖正式数值、货架购买、多语言或其他分辨率。唯一入口：KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/P2界面搬运_R5_20261103/README.md。

### 榜 ID 不等于活动实例 ID 的活动：展示期必须实现 `IActvEndShowSelfHandled`（2026-11-04 远航赛）
- `ActivityMeta.GetActivityUIType(id, checkActvEndShowTime:true)`（活动中心页签、HUD 入口都用）在 `MainRankID>0` 且处于展示期时，会换成通用的 `UIActvEndShowMain`。它的 `UIActvEndShow.Show` 拉榜时用 `ReqPullRankList(MainRankID, 活动实例ID, …)`，**把活动实例 ID 当榜 ID**。
- 榜 ID 另有来源的活动（远航赛：公会榜=groupId、个人榜=personalRankId）会拉到空榜，显示「No players ranked」。判据：活动自己的排行页拉榜时 ID 传的不是 activityId。
- 修法：活动主面板实现 `UI.IActvEndShowSelfHandled`，展示期由自己的面板处理（倒计时改到展示期截止、去掉行动引导、不显示可领奖）。别在通用 `UIActvEndShow` 里按活动类型加特判。
- ☠原分流只认 **UIOverride 配出来的类型**实现了接口；没配 UIOverride 的活动（主面板来自 `XxxCondition.GetActivityUIType()`）光加接口不生效。11-04 master !5027 已在 `ActivityMeta.GetActivityUIType` 补上「无 UIOverride 时也认本类型主面板」，合入后两种来源都认。
- 文档里提到的常驻校验 `audit_endshow_selfhandled.py`（宝山龟目录）在本机 KB 和 x3-project 都没找到，新增实现者时没法跑它。

### 礼包弹窗现役格式 + 黑五礼包构图（2026-11-04，3735 黑五特惠效果图 v1→v3 实证）

- **购买按钮现役格式**（用户点名「购买按钮格式跟现在不对」）：上方一行「剩余购买次数:N」→ 黄色价格按钮（价格写在按钮里）→ 按钮下压一条米色 VIP 点胶囊（图标 + 价格×10，$19.99→200、$29.99→300、$49.99→500）。别自造绿色大按钮。裁片源：`KB\产出-配置生成\X3_Pack礼包截图_20260827\screenshots\pack_2022032.webp`（720 宽：按钮 265,894–456,952；胶囊 287,945–435,971）。
- **关闭按钮**：X3 通用弹窗=棕底米 X `Res/UI/Spirits/Common/Shared/img_cm_zhizuo_guanbianniu.png`；组合礼包 `UICombinationPack.BtnClose` 用的是白底圆 X `ActivityImg_Download/img_multi_tier_buy_btn_close.png`（guid a3508ed0…），用户/leader 判后者不像现役弹窗。
- **节日特惠构图（用户确认）**：中间=本档道具**堆叠**（主道具前排最大、其余压在后面错落、脚下撒钻石，每样「名字 x数量」标签）+ 堆叠下一条「额外 +XXX%」大横幅（全页唯一 % 数字）+ 档位做并排卡（不写价格、未选不灰）+ 价格只在购买按钮出现一次。参考：Epic Seven 黑五 Pack、Evony 每日礼包、WTM 黑五（`3735黑五特惠_20261104\专属界面_效果图_20261104\ref\web\出处.md`）。
- 被否决：单个大道具占满中间（太空）、档位做成灰色价格按钮（像不能点/像购买键）、多期页签可切换（误导非当期可买）、角上红印章与额外%重复、限购说明写三遍、场景大图背景（太花）。


### 积分模板「顶部视频展示模式」（2026-11-04 海妖阶段奖 !5024）
- 场景：UIActvScoreTemplate 系活动想在顶部放不透明方形宣传视频。**配 ActvOnline.DK_Video 即进展示模式**（`UIActvScoreTemplate.Showcase.cs`）：Top 加高 380、Page 上沿同步下移、ActvRank/礼包按钮只改 y 跟下、榜奖条 `RewardPreviewLimit=2`、隐藏 txt_desc；未配 DK_Video 的积分活动全部还原、零影响。
- ☠ Role 上的 EffectDisplay 把 DK_Video 当 **SBS 透明片**播，不透明片会被切半 ⇒ 克隆 Role/VideoRoot 独立播（同 UIActvCumRecharge.RankShow 海妖橱窗）。
- ☠ ActvRank.FitRewardBarWidth 首显会加宽并右移 x；宿主重排位置**只能改 y**，否则二次打开「世界排名」被挤出左边。
- 道具角标「7d/3h/永久」= Item.Subtitle 配置（多语言 key 追加到同文案行），`limitedTimeRoot` 是背包过期道具（ItemLife），别混用。
- HorizontalLayoutGroup 行看着不居中：先查有没有「内容全关但 LayoutElement 还占宽」的空格子（挖孔 RankHud 无榜时 414 宽），关掉整格即可。

### 外框九宫格的「透明边」要逐边实测；按钮下挂的积分角标要算进底边（2026-11-05 黑金礼包 !5171）
- 带装饰外框（如 `festival_cover_bg`）四边透明边不对称：实测左右 21 / 上 33 / 下 36px。底图按统一 22 缩会在上下各露 11~14px 到金线外，看起来「边缘毛糙」。量法：PIL 读 alpha 从每边找第一个 >200 的像素，底图按每边实测值缩。
- `UIBtnPurchase` 下挂的「500」是累充积分角标（`RefreshIntegralDisplay`，价×10），不是 VIP；在黑金礼包实例里 Integral y 覆写为 -48.2、高 66，角标底 ≈ 按钮中心下 81。排购买块时用「角标底」而不是「按钮底」去对齐底边金线/页签栏。
- 标题和视频之间的倒计时条：做成与视频框同宽、上下贴住的通栏，比悬空小胶囊干净；整组（钟表+文字）在 `StartTiming` 之后按 `preferredWidth` 居中（StartTiming 会同步写首帧文字）。
- 共享 Unity 被占时的离线编译：dev 树上 Framework/LoopScrollRect.Runtime 子树与旧冻结 DLL 不同，需按 FrameworkConfig→Framework→LoopScrollRect.Runtime→GameMainLogic 逐层用本树重编；只换 GameMainLogic 会报 `DestroyedItemsRemovedCallback` 这类假错。证据 `D:\X3BGPolishDev_20261105\`。


### 网页调研使用 Google Forms 的真实收集验收（2026-11-09）
- 原生表单需要同时发布/接收回答和 Drive published-view 匿名 reader 权限；不要开放文件本体或回答结果。只根据 Google 原生确认并用私有 Forms API 读回实际选项/留言，禁止把 no-cors 返回或 iframe load 当作成功。
- 多语种表单按稳定选项 ID 汇总，记录语种与时间；QA 留言单独标记并排除。Google 下拉验收等脚本加载、可见选项、关闭状态和 entry 实值，不只验点击。
- 可复用已验证入口：`C:\ADHD_agent\KB\产出-交互原型\Tap4fun_皮肤社区调研_20261106\README.md`；创建/私有读取 `google_forms.py`，公开端到端验收 `verify_forms.py`。


#### Tavern Legend 社区问卷的沉浸式答题补充（2026-11-09）
- 用户纠正仅适用于本案游戏问卷：白底原生表单破坏沉浸感。保留游戏化自定义 A/B 卡片、原因、留言；公开 HTML form action 可接收 mapped entry 字段，Google 原生回执只在提交后小框显示。
- 跨域父页面不能读 Google 回执，必须保持中性“查看回执”，不根据 load 编造成功。每次替换 receipt frame 避免旧回执误用。验收必须真实 POST + 原生确认 + 私有 API 回读全部字段。参考同案 `immersive_survey.py` / `immersive_submit.js` / `verify_immersive.py`，入口 README。

### SlotMachine v5 实机接管：原生文本、滚动点击与共享还原（2026-11-09）

- **长来源提示先查原生文本框和best-fit下限**：UIMemoryList的CardItem/Txtdesc有306×426空间、font30，旧min2令日语落到8、泰语11；仅prefab最小字号2→24后，日语49字符/5行、泰语96字符/4行完整显示。运行验收核`cachedTextGenerator.fontSizeUsedForBestFit`和可见字符数，再目视，不另造覆盖文案。
- **循环滚动列表的原生click有前置**：ScrollRectFilter要求近期PointerDown；调用监听器时按Down→Up→Click，并将pointer.position由RectTransform转换到真实屏幕点。整卡btn_Claim上的图标区可能只开道具信息，价格底部区域才走兑换；不要只调用OnPointerClick后把无反应认作业务失败。
- **共享缓存弹窗的来源由调用方显式传入**：UIHeroSupremeSetPop可选partSourceKeys；每次打开都重设原默认来源，防止新玩法→旧福箱→新玩法缓存复用污染。不要按活动ID写分支特判。
- **布局修正留在资源/通用Builder**：累计条模板左锚；EffectDisplay使用原生customVideoRootRect+视口；通用scale/videoSize/clipPadding进入Builder/Layout。转轮仍用224×540/180步进；不按皮肤ID缩放，不换原生视频播放链路。
- **截图请求不是截图完成**：ScreenCapture在下一帧写盘；语言切换或关弹窗前，等待文件存在、大小稳定且可解码。否则截图文件名为日语、实际画面已切到下一语；录屏也需给奖励弹窗渲染时间。
- **模板清理覆盖最后一次克隆路径**：v5在ApplyLayoutSpec之后再次从福箱模板克隆，若只在前一阶段清旧Gradient2，主标题仍会带死GUID45facfdc。在BuildV5Main保存前也清缺脚本/旧四字段组件，标题改用现役Coffee.UIEffects.UIGradient（GUID3fb48d82），沿原金色两端。原生资源近照可单独验证零缺脚本和颜色，但必须标Edit资源验收，不能替代新协议整版交互录屏。取证JSON将Vector2/Color投影成float数组，防normalized/linear自引用。当前MR与近照入口：接手_20261105/MR5230解冲突_20261109/README.md。
- **共享还原包含运行Hotfix**：原bin之外还要恢复`server/Resource/Hotfix/Debug`的dll/pdb/md5。本案原bin走官方`server/build.py`后处理恢复运行副本，三服重新READY并读回2654；客户端恢复源码让Unity重编，绝不交换客户端DLL。原偏好后再恢复Boot内存字段/属性，重新打开原场景不保证恢复原内存值；GateAddrs为属性，不能只找field。Git只读核对设GIT_OPTIONAL_LOCKS=0避免status写缓存；索引metadata变化必须先审空暂存差量，不覆盖他人index。
- **本案入口**：`KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/接手_20261105/Unity实机_20261109/验收交接_20261109.md`。9项界面自验、7段连续录像，BP原始积分等级显示/真实支付/正式回收/跨服结算/移动端性能仍未验；方法实证不等于上线放行。

- **模板改固定卡片，移除Awake有副作用的列表Source**：3740专区克隆模板后只设m_Enabled=0仍会执行Source.Awake，把Card1..10重命名0..9，OnLoad按固定名查找就空引用，后续全是默认白槽。离线检查需覆盖被禁用的组件和嵌套Prefab；UIPrivilege根、继承布局组、TabUnit都要按实际父链清理，不能只改普通节点。修补后编译0错仅是编译证据，仍需重新创建真实页面后验物品绑定、分类和购买。案例MR5316/2f26720；本轮后续实机尚未完成。
- **倍数按钮 / 道具数量格的现役样板（2026-11-10 钓鱼 v2.1 用户点名）**：倍数切换 = 大富翁 UIActvVoyage 探索按钮右侧黄色「X2」方钮（左侧「自动」方钮；代码侧是 mCountDropdown），实机图 `KB/产出-数值设计/X3_周年庆/_实机巡检_W1/102806_大富翁·凌霜.png`；道具数量一律用 ItemUnitView（底框=Item.DKBackground、图标=Item.DKIcon、右下角白字黑描边数量），别写「x29」文字。效果图范例 `KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105/v2.1_20261110/`。
- **消耗道具「持有 / 每次消耗」的现役写法（2026-11-10 用户点名照老活动）**：大富翁骰子、福箱钥匙的持有数都只在顶栏资源位；每次消耗写在主按钮第二行「道具图标 + 数量」（大富翁「探索1次 / 🧭1」）；特殊功能道具（如指定/遥控）= 主按钮右上方的暗底圆按钮 + 右上红色数量角标。别在主按钮旁另摆一排道具格。范例 `KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105/v2.2_20261110/`。


### 原生 UI 模块接网页：烤字、ID 与透明切图（2026-11-11 钓鱼候选实现）

- 整屏 / 弹窗成品仍按原子资产；动态数据槽应由原源渲染器明确留白，或生成整块数据状态模块。不能把已烤入数字、自动文案的 PNG 当成空底，再叠一份 HTML 数字 / 标题。钓鱼 auto_btn 实际直接复制 VOY_AUTO，拦截 otext 不会替换烤字，需从现役空按钮模块生成完整「跳过」状态。
- 图鉴发现数只驱动进度，解锁与领奖必须按真实 fish ID。回归至少测「只解锁最后一页的某条鱼，其余相邻未知」；否则 count 顺序点亮会在普通首批样例中漏检。
- 透明组件要看 Alpha 合成图，不能只看隐藏 RGB 预览：原切图可能留下人物残片，也可能把需要的弧轨挖空。完整 UI 清理走 x3-media ui_extract；独立空容器可按路径 B 从整图提取候选，完整保留返图，不由主 Agent 手裁像素。
- 本轮实现/验证入口：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/README.md`。这是工程经验，不代表该候选已获用户视觉定稿或 Claude 复审通过。


### 钓鱼网页连续视频、阶段临时层与GM（2026-11-12）

- 同构图整屏视频保持原生角色/竿/水花；影片里已有的元素不要再叠一份网页替身。真实动作缺片且短转场尚未获用户确认时，按候选标注。钓鱼本案已于2026-11-12 11:30由用户选定约0.17秒短溶解，作为定稿做法，不再列为未达标；该决定仅覆盖这段衔接。
- video节点和blob URL只建一次，首帧呈现后交接；离开一次性动作/循环收线后，在隐藏层pause+seek0，下一次播放await seek解码完成。必须连续至少三竿，记录启动mediaTime；只测首竿会漏续播跳变。
- 等待视频结束前，先await该次画面接管Promise；异步结束后用本竿批次身份校验，防止重置后的旧回调进入新一竿。
- 雨、速度线、警报属于阶段临时层，进入奖励页统一清理。图标用真实透明素材并看合成截图，不能拿完整decode或像素尺寸代替Alpha观感验收。
- 奖励鱼与稀有演出必须引用开竿前确定的同一批真实ID；多条鱼取最高品质作主视觉，GM指定品质不能误扣玩家海螺。
- GM放原生游戏安全区之外，布局按实际栏高自适配；临时更改的倍率/跳过设置要结束恢复，刷新恢复需存档携带恢复值。手机工具必须可见，不能只在桌面检查。
- 本案当前候选、原始录像、真实Claude三次审查和验收入口：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/README.md`。工程通过不代表用户已批准视觉或达到竞品逐帧还原。

- 替换循环视频时，已有短溶解的终点也须对齐新循环第0帧；仅改reel绑定会留下跨素材接缝。媒体原件保持只读，网页blob可用SHA验证确实内嵌原片；连续录屏用同步点将mediaTime与录像时间对齐，标出转场实际窗口。案例：钓鱼v7c-swap交接报告（2026-11-12）。


### 场景道具随背景与Alpha落地锚点（钓鱼2026-11-12）

- 场景道具与背景视频共用推拉/平移父变换；固定在screen UI会产生悬浮感。先量可见板面和角色/按钮约束，再定接触点。
- 独立透明Sprite按Alpha可见底边定地面pivot，不能拿图片容器底边直接落地。letterbox要计入点击bbox和篮口坐标；鱼弧线、+N、弹跳、接触影统一引用同一地面/开口锚点。
- 先找现役完整透明道具素材，避免把带铭牌入口图直接当世界道具；不靠手裁整屏替代正确资源。
- 同帧并排比较与连续操作录像分上下文，比较暂停不能混进连续录像。同步提供参考画布、原点、归一化点、Unity反Y/pivot和高分辨率换算。
- 本轮修正参数与证据入口=`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/basket-grounding/交接报告.md`；几何为本轮实现值，不自动等同用户已定稿。


### 大插画与入口图标的语义边界（钓鱼储蓄罐2026-11-12）

- 资源ID/像素正确不代表入口正确：角色大插画裸缩至100px会像场景道具。复用现役完整入口底托+名称，以原子视觉模块交付；不要擅自生新的小图标。成套正式猪/底座在弹窗内完整等比使用；无裁切但细节太密也应如实列视觉P2。
- 游戏侧是否仍旧图必须追prefab具体可见节点→Sprite GUID→meta→原图；节点名/旧记录“仍罗盘”不可当现状。钓鱼本地BtnPiggyBank/BtnBg静态绑定实际粉河豚Pufferfishsave_icon.png，网页已A渔夫猪，不等同Unity已换。
- 实例、前后图、资源源路径、手机/未解锁/可开启/领取态和真实Claude结论：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/piggy-audit/问题说明与交接.md`。网页烘字模块只定义视觉，Unity文本仍须走本地化组件。


### 动作视频预留与鱼接棒（钓鱼拉杆2026-11-12）

- 阶段名/catch事件通过不代表角色做了该动作，必须对照active片段和角色动作。循环收线+震屏+鱼Sprite不能代替人物提竿甩鱼。先量竞品动作时窗，再找片段缺口。
- 未交片只留关闭的可选槽，不加假停顿、不把替身片塞正式交付。非循环片按真实ended推进；短溶解不等待循环回环。出口固定待机首帧；鱼弧线与背景溶解并行启动，避免先淡回无鱼背景再生鱼的断档。
- 实片尾帧鱼中心按实际显示画布量（含contain留边），measured=false时不准启用。接口替身只能验证时序/取消，不能批准首尾姿态/重影。重置异步须核真实动画时窗，测试all空列表不能证明出口发生。
- 源码、关闭槽、真实c6接片步骤、竞品时间点、37+2项新鲜检查及Claude整改复核：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/rod-lift-slot/现状与接口交接.md`。该段为当时预留状态；其后c6真实CatchV7c已接入，最新见本案reports/catch-v7c/接入与录屏交接.md。


### 成片自带溶解时的UI鱼接棒（真实CatchV7c 2026-11-12）

- 接片先看逐帧，不盲套预留接口。若片尾已淡到待机，UI鱼应在内置淡出开始的mediaTime接棒，ended只做待机seek0后播放，不再加第二段淡出。V7c实例45帧/24fps，41/24秒接棒，尾4帧溶解，入口另按leader150ms。
- transform运动和opacity若各有时间要求，分成两个WAAPI动画：路径可用非线性缓动，跨视频的透明度必须按实际淡出窗口线性变化。仅把opacity关键帧offset写成fade_ms/duration，不能抵消整段动画的全局ease。
- 历史13:10方案曾允许视频通用银鱼变真实Sprite，但用户13:50已在本钓鱼案取消：当前视频不出鱼，只用pendingCatch的图鉴鱼图。浏览器首个可见帧可能是0.041667，即使seek0成功，报告写“seek0后播放”，不虚称一定看到了第0帧。
- 最新真实普通2+传说1连续标注录像、测点/原片SHA/手机接棒重置、33项检查及真实Claude最终复核：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/catch-v7c/接入与录屏交接.md`。源片竿梢/水花两项瑕疵leader明确先用，不另行生成。


### 历史占位：无视频鱼＋实际图鉴鱼起飞（2026-11-12 13:50，现已被V7d替代）

- 用户禁令只作用于本钓鱼案拉线视频的鱼：背景保留拉线/水花，鱼必须是本竿图鉴DKIcon，不能先显示通用视频鱼再换实际鱼。历史含银鱼版本已被替代，不把其P2接受口径沿用到新要求。
- 临时无鱼片优先做物理时间截短，避免运行时晚回调露出后面的鱼。V7c鱼鼻约第13帧显现，现只留0–11帧0.5秒，原片保留；V7d出片前明确标为占位。起飞时间与线/水点为暂设，等c6给真实线头离水帧后重新量，不能冒称精确实片接点。
- UI鱼使用同源atlas_icons.tsv DKIcon，data-fish与pendingCatch.spotlight一致，最多一张；+N/落板鱼篓锚点不改。图层错误回退不能露出旧烤鱼截图，catch/basket静态底图用idle。
- 当前无鱼占位、39项主流程、手机+10/起飞时重置、普通2＋传说1连续标注录像和真实Claude复核：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/catch-no-fish/无鱼占位交接.md`。当前等待V7d，仅完成授权占位，未宣称V7d已交片。


### 结算反馈先核绑定，再评层级（钓鱼静态提案2026-11-12）

- “没压暗/篓悬浮”先核DOM遮罩和世界锚点，不能盲从视觉初判。该案原码已有60%黑遮罩、原篓已贴板；散鱼压住篓和腿、金光溢出造成读感错误。先纠正数据分组与光效范围，不为结论反改已正确坐标。
- 批量收获result.batch和目标进度分开：前者用有标题托盘+原生道具格/数量，目标达成用实际奖励格；NEW只按newIds条件。不得把批量鱼误标“已收集/未收集”。
- 用户明确“先静态，确认后再接”时，构建独立预览，保护主网页/源码/绑定媒体指纹；不能让设计评审悄悄变成主流程修改。同位置并排可用背景特征配准固定视角，并保持场景道具同变换。
- 待用户确认的静态稿（非已接入/非FINAL）：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/reward-static-v1/问题清单与静态交接.md`。原生数目规则及静态资源来源在同目录proposal.json，后续接入仍需覆盖所有结算状态。


### 正式V7d、连续曲线与干净录屏同步（2026-11-12）

- 当前正式无鱼V7d为35帧/24fps，第26帧26/24秒出鱼；实测线头源(755,392)÷1.5→舞台(503.333,261.333)。不能把旧水面暂设点沿用到线头已升空的真实帧。尾4帧自带溶解，ended无额外淡出，原片只读嵌入。入口/源PTS/三竿归零分别验，不能把rVFC源mediaTime与溶解结束时currentTime混作一项。
- 高位起点的飞鱼不要用三点折线+全局ease：顶点会突变方向。以660ms连续二次Bezier、65个等距transform点、linear时间代替，出现80ms另走opacity；按实际旋转鱼bbox验60px顶栏，不只验中心。二次曲线目标上抬h、终点差dy时，控制点上抬u=h+sqrt(h*h+h*dy)，极点t=u/(dy+2*u)。源片24fps与UI rAF分开汇报，不能外推整页60fps。
- Playwright录像与页面performance.now对时，首次添加标记会受首绘/fit影响（本案约0.2秒）。先预热，再只切已存在8px标记的颜色，按新颜色第一帧定同步；录后用起飞前/0/后一帧及落篓做画面交叉核对。只裁准备段，保留普通2＋传说1连续。
- 本钓鱼案用户默认要干净版，不带右侧文字；说明/同步版只内部。GM只在录屏上下文隐藏，不能删正式网页GM。本案最终原片指纹、48项检查、录屏与Claude复核：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/catch-v7d/接入与干净录屏交接.md`。奖励静态稿仍未接入，不把已接视频误写成新结算已上线。


### 已批准结算接真实结果：原子模块与异步关闭（2026-11-12）

- 静态after.png获用户确认后直接按此方案接普通/传奇/首获，不继续留待审状态。卡框+主鱼+名字+NEW烘成完整主卡；原生道具框/图标、木底与实际数量合成一张奖励层，只保留两张完整图和全屏透明热区，避免DOM零散拼字回退。单条不重复列鱼，批量按ID汇总且数量和batch守恒；NEW只查主鱼newIds，目标奖只查真实targetBonus，不能照抄静态328/3/10。
- 背景先await呈现再freeze，结果身份+serial保护异步字体/图片解码；reset立即失效旧任务。主卡关闭目标从世界篮口实时投影，350ms仅视觉归档，数据已在settle一次性落账。取消mask的WAAPI填充后再开其他弹窗，防底色残留透明。旧toast进结果前清理。
- 独立模块JS须加入字体子集和静态资源扫描输入，否则原生字体可能漏新标题/数量字，动态asset family也会被误剔除。预制主卡用WebP94、最大道具格104px留2倍图，只预解码本竿两种卡，不在结算首帧解全64张。 shown事件在真正可见后记，不能拿phase=result时钟当卡已出现。
- 经验与状态覆盖：`C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/reward-runtime-v1/接入与录屏交接.md`，普通首获/复获/传奇首获连续干净录像63项，1/5/10连、目标奖有无、重复结算关闭、取消与手机/猪篓回归41项；仅本结算方案已获用户确认，未扩大为全页美术定稿。


### 网页对实机先核入口与配置链（钓鱼只读审计2026-11-12）

- 网页自测通过只说明自身实现自洽，不能替代现役客户端一致性验收。本钓鱼案按指定f6c7136e730锁代码/原生模板/配置提交，取到31份代码配置和4份结构证据后，发现排行、礼包、目标、商店任务等仍有差异，旧3–5小时收尾估算已撤回。业务模拟可以保留，字段/门槛/状态/刷新不能自造后冒称实机。
- 先追入口路由再找模板：旧鱼市UIFishingShop与旧鱼竿UiFishingRodPkg都已退役，不能因文件还在就复用。当前鱼竿走ChainPack960的通用组合礼包；额外目标只是展示，按服务端ACK刷新。图鉴/排行子页关、拼图页开，应查当期配置，不仅看旧注释。
- 配置引用至少追两层：积分BP9203的实际奖励组是9230，不能直接取另一组9203。CSV解析有多行引号表头，报告文件行号必须用reader.line_num计算物理起始行，不用逻辑行序号；超宽表按字段筛行，不直接打印整行匹配表头。
- 用户批准的after结算样式/A猪图应保留；核出旧客户端与新服务端/三档配置冲突时标实机未核，先查实际包版本，不自动让网页退回旧单档。像素截图没看、当前运行包没核，就不能称亲验实机。
- 最新差异、分项估时、完整路径/行号与取证脚本唯一入口：C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/web-runtime-audit/网页vs实机差异_只读盘点.md。此轮只读，未实施对齐修复。

### 稀有天气不能遮住核心收获反馈（钓鱼2026-11-12）

- 人物发灰/飞鱼难辨先在同一冻结帧隔离覆层再改源视频。本案weather z4高于飞鱼z1和鱼篓/+N z2，全屏蓝罩＋白雨线/快速白光从咬钩留到结算；同帧关层证明是合成问题，视频自身opacity1。
- 修正范围/层序/生命周期：天气容器透明，仅右海面低强度慢涟光，处于视频之上、UI鱼与篮子之下；提竿前同步清空，重置清空。保留稀有预警、拉力和镜头，不把一次白斜线反馈扩大成禁所有天气。相同z值按DOM顺序绘制，DOM靠前不等于视觉在前。
- 测短动画透明度要按rAF采样的animation.currentTime；截图调用会耗时，截图后再等130ms可能已过429ms淡出点，不能因此误改产品。最终连续录屏抽起飞/落篓/结算/关闭核画面；帧证据、交互断言和当前源码SHA分开保留。
- 本案最新135项回归、连续干净三竿、真正Claude只读复核和已撤销停手的交接：C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/legend-weather-fix/交付与剩余清单.md。此修复不消除上述17项业务差异，也不构成整页60fps结论。

### 网页活动范围收窄同时查视觉、热区和回退路由（钓鱼2026-11-12）

- 用户要求只留主活动时，隐藏其它入口并保留源码/素材，不把活动内排行/礼包/目标误删。底栏是完整原生图时，可按已量模块边界仅显示整个目标按钮并同步平移热区，不能只隐藏按钮却留下烤图图标，或裁掉标签。范围开关还需守卫路由，检查缺货/加号等回退是否漏出已隐藏活动。
- 补饵礼包归主活动，免费每日任务归另一活动；原入口串错时改回主活动弹窗，简化数据与实机差异仍明列，不把改归属冒称业务已对齐。当前差异表/剩余工时必须同步移除范围外项，完整旧表保留历史入口。
- inspection是改前DOM排查，验收以新运行结果/截图及tested_targets指纹为准，明确capture_phase以免误读。当前仅大师、154项检查/隔离单文件/三竿录像/真正Claude复核：C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/reports/master-only/收窄交付.md；大师内13项尚待业务对齐，不含隐藏四活动。

### 网页原型共享状态与焦点裁切（钓鱼子页，2026-11-12）

- clip-path只影响绘制，不缩小滚动布局范围。隐藏的整幅页签图平移后仍把720舞台撑到904，overflow:hidden可被焦点/scrollIntoView滚184px。固定游戏画布与裁切页签容器用overflow:clip，真实列表才用overflow:auto；验收要实际点购买/预览并读舞台scrollLeft，不能只测弹窗初次打开。
- UI替换后同一业务只保留一个模型：正常出鱼/目标/选鱼/升级共用等级解锁池；图鉴整块原子数据位图与纪录弹窗共用重量/玩家数据；日榜按RankSlotBegin排序，并处理当天无配置的结束态。不要因新UI显示正确，就漏掉旧入口仍在用硬编码。
- 配置本地化抽取支持Text_、TXT_、LC_等实际键，并展开Text表键列的竖线别名；不把未解析键当产品文案。抽取规则与浏览器漏键检查用同样范围，实际点道具详情，避免只核图片加载。
- 参考HTML有文档/原型切页时先确认原型页可见；钓鱼采用选美参考的#proto后才拍原生组件，不能拿默认“为什么做”文档页当视觉对照。对比标签区分同类组件参考/冻结prefab重建/Unity运行截图。
- 冻结最终HTML后一次跑完状态检查、隔离单文件和干净连续录像，所有证据绑定同一源指纹。真正Claude独审可找出模型一致性问题，修正后重拍；旧构建录像只保留历史，不复用证明新代码。
- 本案唯一入口：C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/README.md；当前reports/x3-subviews，34状态GUI验收、238项检查、74.20秒干净三竿与全子页、真实Claude复审无P0/P1。规则45002旧文案另列上游待办，不把此网页验证说成Unity或60fps通过。


### Unity结果卡双色重着色与托盘品质框（2026-11-12，GPU待验）

- UIHelper.SetGray/TFWImage.SetSpriteGrey最终UIImageGrey.shader在texture×顶点色后再灰度化，给Image.color传品质色不能得到彩色框。需要灰度dark→light映射时用专用材质，保留原生stencil/clip/alpha，材质按窗口实例化并在OnDestroyed释放；不要改共享灰度shader或源图。本案CPU与源码比对、C#编译已过，GPU效果尚未验。
- 渔获品质与Item.DK_Background不必一致；原生ItemUnitView.Refresh后，仅本页鱼格对公开frameImage用FishingGameQualityArt.SetFrame按真实鱼品质覆框。奖励金币格维持原生框，不改共享Item表。真实异步图片加载需确认后请求会使前请求失效，避免旧Item底框反写。
- 实例与未决（含传说9px软光晕）：C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化开发_20261105/Unity网页还原_20261112/reports/results/结果品质色补差_20261113.md。离线证明不等于Unity实机验收。


### Unity桥接录像的游戏帧时钟、独立叠层与横向奖励列表（2026-11-13）

- 现场编译execute_code后直接发原生点击，会让动画读取上一PlayerLoop的Time.unscaledTime；实证开始差约0.30秒，0.35秒缩卡过程因此被吞掉。先await UniTask.NextFrame(PlayerLoopTiming.Update)，再ExecuteEvents发原生pointerClick；实际时钟差降到约2ms，连续片拍到完整缩卡归篓。先查驱动，不因片中瞬关就改产品动画。晚轮询命中mediaTime>=26/24，只能证明已过阈值，不能冒称精确帧时序。
- 干净录像前核真正叠层：DevelopTools禁用只关FPS；GM入口是独立Loading层UIGMButton，使用原生Hide(true)。检疫UIQuarantineDialog可能有IsActive与根实际显示不一致的残留，原生instant Dismiss后仍需核根。仅临时处理已确认的调试/无关NPC污染，保存实例状态；不能屏蔽业务反馈或修改产品源来凑片。
- 奖励行末尾部分显示先查滚动能力：世界榜RewardList实际为LoopHorizontalScrollRect。原生beginDrag/drag/endDrag首行0→-228后余奖与最后头像完整露出，属于初始视口，不能只凭截帧判布局BUG；本轮只验证首行，不扩大为所有行全验。
- 当前钓鱼GPU品质与Q4柔光已由真实手竿/十连ACK运行取证：源d2e2edf，GUI10状态125目标指纹/全量7625源0错、四条连续干净片完整解码与亲看通过。03购买限定local正式发货handler，外部SDK扣款/跨日/全16语实机/非501共用窗全恢复仍未覆盖。唯一交付入口=C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化开发_20261105/Unity网页还原_20261112/README.md；FINAL录屏清单及各片步骤/自验见该案reports。


### 原型省略与正式活动组、原生道具和海报柔边（2026-11-13）

- 本钓鱼案用户明确：网页因实现方便省略配套不等于游戏删项；组178保留同起止周期全部正式页签及有效选中子页，单页才居中。上一期展示中实例仍可能下发，不能直接混排重复页签。
- 本期组装先核正式自动派生链：Center主活动会生同窗拼图，QA登录框架会补兑换/战令/每日任务；不要未读回就手工逐项再部署。重复部署守卫应保留，不用改缓存掩盖重复。
- 主页两榜需走通用样式时，给这些入口明确UIRankData子类标记，并同时守住异步回调/行/自己行/页签的旧换皮路径；只补真实榜名和门槛，不全局改共享榜。重量纪录等其它路由另算。
- 礼包道具复用ItemUnitView真实Endow与品质框，钓鱼条数倍率单独为权益，不把倍率写作道具数量；隐藏鱼竿数量时另取原donor保留皮肤数量，并实际点开tooltip。
- 海报已有UI/Default时，可在原显示窗用RectMask2D.softness柔化与下方原面板的交界，保留原图；当前693高窗口softness(0,96)已实机看过，数值不泛化为所有头图。
- 实机11状态、节点与当前源指纹/单处Git换行规范化/未验边界唯一入口：C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化开发_20261105/Unity网页还原_20261112/复看追加_20261113/实机自验与接管.md。仅为GUI与入口验证，不替代交易、跨日或非501回归。

### 「点了没反应」两种补法（福箱 11-13，df !5543）
- **动画遮罩挡按钮**：开箱、抽奖动画期间用全屏遮罩挡输入的界面，玩家会在按钮位置连按（UITape 里记成遮罩上的 D 行）。补法：给遮罩挂 Click，动画播放中点一下，就把当前动画组的 `DOTweenAnimation`（按 id 过滤，只处理 `tween.IsPlaying()` 的）`DOComplete()`。`UIAnimation.PlayAnimAsync` 下一帧会走原有 onComplete，比中途切短动画安全（不会两套动画叠着播）。等回包阶段不处理。范例 `UIActvCrafting.TapAssist.cs`。
- **视频或立绘不接收点击**：EffectDisplay 播的视频立绘没有可接收射线的 Graphic，点击全落到背景。补法：运行时在 Role 后面（sibling+1，压在按钮层下）建透明热区，用零绘制的 `EmptyRaycastGraphic`（UI 命名空间，`SliderScrollDragRouter.cs`），锚点按实机截图里立绘的屏幕比例取，并避开下方可交互物。点立绘的语义是「看英雄」→ 打开 `UIHelper.ShowHeroSkinPreview`，不是互动预览（用户 11-13 定）。
- 落点依据先查 UITape（`v1090.ods_pb_user_event`，ui_tape 的 D 行按 0~1000 坐标打网格），再对实机截图定位，别凭 prefab 猜。


### 视频内水面与旧粒子、UGUI卡框UV中性纸面（钓鱼复看，2026-11-13）

- 画面出现两个入水点，先拆视频烤入层与运行时粒子层；只统一粒子锚点不能去掉双表现。本案新Indigo视频本身含浮标、水纹与出水水花，旧SurfEffect又叠一处偏心水花。仅该视频渔场抑制旧粒子，其他渔场保留原逻辑；真手竿连续片逐阶段核水点，不能拿静态图宣称收线也对齐。
- UGUI shader的v.vertex进入Canvas批次后不保证是卡片局部坐标，不能用它圈中性纸面。由Sprite三组不共线vertex/uv重建UV到原图归一化坐标的仿射映射，兼容紧边及Atlas旋转，再给纸面/边框分区着色；实际GPU验证绿蓝紫橙。内层额外羊皮纸Image若烤金角，会与外框双色冲突，先去重复层，不能只改标题色。
- 本钓鱼图鉴按用户复看决定沿用原横向里程碑轨道：收集数→页码→奖励标题→原轨道，原生点击直接领取，不另加奖励内容弹窗。计数、页码、奖励标题是三处布局对象，别把“独立做UI”过度解释成新层级；最新纠正优先于旧截图。
- 套装部件UnitTroopID=0不能照船体直接解引用。按ShipConst.GetSkinSuitCfgOfSkin→FinalSkinID显示完整套装模型与配置节点，保留部件名称/属性，切换或隐藏使异步等待失效。需回归有独立模型的普通船皮及另一套装；潜水动画的单帧无船体不能当缺模，结合连续观察与Renderer状态判断。
- 本轮23状态UI与原生22秒手竿、源指纹、未验边界入口：X3_11月黑五节日/钓鱼优化开发_20261105/Unity网页还原_20261112/reports/日间复看修正与待交窗_20261113.md。e9交窗后已受控套Reward缓存，原生世界榜预览与横拖确认3h主规格、1h零头（E:/X3FishingReopen_20261113_100206/rank-runtime-final）；仅确认预览，不等于服务端榜单结算验收。

### 共享Unity受控还原的退出写回与索引守卫（2026-11-13）

- 退出Editor后再核一次脏路径：本案退出瞬间63个特效材质写回Shader关键字/默认参数，开着Editor时的预检看不到。先完整保留退出版本，逐项证明原dev/review同Git blob、原WIP不含这些路径，再恢复tracked干净内容；这些文件没有原字节快照，就单列Git原像恢复证据，不能冒充已快照路径。不要给已追踪旧文件套allow-new-list：现行x3_branch_trial.restore对不在原snapshot里的路径按新增移隔离，会误移原文件。
- index原始字节变化先保存两版，用GIT_INDEX_FILE比较完整ls-files --stage -z，再核cached diff为空；内容一致才同步trial元数据守卫，原dev index.original不可覆盖。最终原文件、WIP porcelain、原index须分别核验，不以status干净替代逐字节回执。
- 回dev后重新编译/导入可能因AstcRecommend逐大图计算超过10分钟；日志持续前进与C#编译通过不等于Editor已就绪。等待真正isCompiling/isUpdating空闲及正常原号登录，不为过验收停用导入器。证据与脚本：E:/X3FishingReopen_20261113_100206/exit-material-inspection.json、index-stage-pre-restore-proof.json及恢复日志。


### 原生化评审先分“原生组件已用”与“组合层级不一致”（2026-11-14远航赛只读排查）

- 用户本案16:35明确“主要是界面风格跟X3原生有差异”：优先底板材质/边框装饰/标题皮/配色/按钮/品质底/页签/弹窗框，字号上限与文本×后置。每页提供现状vs现役标杆并排图，标明日期、真实截图或预览、精确同类/仅组件参照；缺同类图不能凭通用确认窗推翻晋升庆祝或双档购买结构。工具`image_pair_report.py --manifest <JSON> --out <目录> --verify`可把带来源/时间点的截图或录屏抽帧并排、全图等比保留，生成自包含HTML和图源SHA；不接触Unity。案例=`X3_联盟总动员/风格并排评审_20261114/`。
- 活动页看着不像原生，先核实际GUID/节点和业务绑定：远航赛标题底已用CommonNew、分页已用原生图、第四名起已用UIRankTemplateSlotItem、购买已用UIBtnPurchase、确认已用UIConfirmPopup；不能把它们统称自制件重做。差异优先落在字效/BestFit上下限、重装饰组合和间距。
- 看字号同时看`m_BestFit/m_MaxSize`：本次五页标题FontSize43但MaxSize30，奖励页MaxSize43，直接改FontSize不能统一效果；序列化数值仍须结合运行时缩放/赋值确认，不能冒充最终显示字号。
- 批量只读工具=`KB/方法论/tools/unity_prefab_style_audit.py`，复用x3_prefab_rect_dump解析器，支持多`--prefab`、`--out`、`--detail`节点正则、可选`--guid-index`；输出父链/锚点/尺寸/图形文字字段/源SHA，缓存路径只作提示、嵌套prefab未展开不能当缺节点。案例入口=`KB/产出-数值设计/X3_联盟总动员/远航赛X3原生化_差异清单_20261114.md`；只读评审、未实施/未实机。

### 活动组入口与单活动直达入口必须区分（2026-11-14）

- 主城活动组常用枚举到的首个活动作代表；代表实例是集卡册时，若组入口直接调用OpenActivityPanel(id,true)，其前置TryOpenStandaloneActivityWnd会先直达集卡册，根本不创建活动中心。resetGroupSelect只管后续选中态，不能表达“按组打开”。
- mAutoSwitchingTab防护即使已编译，也挡不到宿主创建前的拦截。排查先取实际HUD代表实例→AO/UIOverride→组内可见活动→入口前后窗口，再读运行时IL证明防护是否存在，避免把同症状都归到旧补丁或DLC。
- 建议组入口显式复用GetUIActvMainPanelData(id,true)打开Group宿主或独立OpenActivityGroupPanel；保留单活动/日历直达与自动切页防护，不靠修改代表顺序掩盖。此条为只读定位建议，尚未实现修复。案例：KB/产出-工具与可视化/X3黑五狂欢误直达集卡册_只读定位_20261114/报告.md（df实机复现、最新三支均存在）。


### 皮肤预览无配置时可能显示默认人物（2026-11-14 钓鱼）

- `UIHeroSkinPreview.RefreshView` 在 `CHeroSkin.I(Data.SkinID)==null` 时直接返回，窗口可以正常打开却保留 prefab 默认人物；打开预览窗口或礼包内出现道具 ICON 都不能证明目标皮肤接入。验收须同时核运行时 cfg、DK/资源与人物画面，再查获得/穿戴/卡面/头像。钓鱼 102004 本轮运行缓存缺失、显示其他人物，未修代码，获得/穿戴未核。证据入口：`KB/产出-数值设计/X3_11月黑五节日/钓鱼优化开发_20261105/整体录屏与demo_20261114/README.md`。
- 钓鱼已嵌入 `UIActvMainPanel` 时，主内容 `mGoBtnBack` 隐藏；应点宿主 `mBtnReturn` (`Panel/Bottom/ReturnBtn`) 回主城。`WndMgr.CloseSelf` 的状态返回不能代替可见主城检查；录前核当前原生路径、UIGuide及原始画面。

- 2026-11-14钓鱼补充验证：五表缓存补齐后HeroSkin102004/互动66非null，正式预览SBS、普通英雄详情立绘、Role_C_20_Skin04卡图、拥有及穿戴102004、第1层共饮都已实机验证；原“缺配置”是旧缓存，不是主皮肤素材缺失。注意三条独立资源管线：正式预览/普通英雄详情走DK_video_102004；第1层走DKInteractDrinkVideo；直达换肤(showSkinView=true)/俱乐部idle另找HeroClubVideo/RoleF1020_102004_idle_sbs.mp4，缺这条仍回退原服装。不要从前两条通过推断idle也通过，更不能把直达换肤的失败扩大成普通英雄详情失败。独立头像页未核。补验入口：`KB/产出-数值设计/X3_11月黑五节日/钓鱼优化开发_20261105/整体录屏与demo_20261114/阿米娜补表与补验_回执.md`。
- 同案取证脚本：礼包皮肤道具原生点击可直接打开UIHeroSkinPreview；不能硬断言先有UIItemInfo。UIHeroInfo.RefreshChooseSkinView末尾会清mTempHeroSkinCfgID，必须原生点实际皮肤卡再验该字段并点使用。GMUnlockHeroSkin会自动穿戴，重复点同款使用不能冒称另验了异皮换装请求。


### 活动规则必须对齐真实入口UIRuleDesc（2026-11-16 钓鱼3749用户纠正）

- **样式结论已纠正**：普通活动真实入口是`ShowActivityRuleInfo → ShowRuleTips → UIRuleDesc`，带原生金色标题栏、关闭按钮、黄色页签及连续文本。`UiActivityCommonRules`虽名含Common，实为另一套X2迁移整页窗，用户明确否定钓鱼使用该外观。不能拿“用了Common组件”代替同现役活动实机对照。钓鱼现用`UIRuleDescData.Pages`承载运行时本地化规则，默认`RuleIds`分支保持；正常Info和目标栏入口统一，已实机回归原活动配置规则。新样式commit`990526ad97c6`，证据`E:/X3FishingRulesStyle_20261116`。下述旧Common模板信息只作内容模型转换参考，不能当现役样式标杆。

- 先读取现役TabList容量和循环列表模板，再只组装Data.Contents；FirstTabName指定首次页签。ItemText原生支持自动高度/换行；ItemTitleWithGrid的Desc1/Desc2固定两列，多档收益按档位分组纵排，不为七列表硬改共享prefab。实机切页后用MoveToIndex滚动至最后等级段，再验返回重开首个页签。
- 图鉴/玩法专用文本包装器可能只识别旧key；新Text语义key直接用LocalizationMgr.Get/Format。16语按仓内现役TSV技能add/import及GenI18n专项导出；共享客户端i18n只增量追加本次key，不能整份导出覆盖别人的缓存。Text同文案合并行须从导出bytes按key读取，不能只扫描原始行startswith前缀。
- 钓鱼目标奖励的OrderQuality是本轮档位，鱼本身Quality只决定基础Point。目标奖励选MatchCount<=等级的最高规则；不把本轮三种鱼当通用规则。实例源码/16语/三页签截图与实机入口：KB/产出-验证报告/X3_钓鱼3749_规则说明_20261116/README.md（commit60a99413c7f；云翻译表OAuth待恢复，与本地生效分开）。

### 规则说明（文本规则页）标杆 · 用户 11-16 指定
- **标杆**：女神研究「奇观女神」规则弹窗（带页签；小节标题用**绿色【】**单独一行；下面 1. 2. 3. 编号短条；关键数字/关键词**黄色高亮**；常规字重；节与节空一行）；次选 联盟IPO「交易所」规则（小节标题 + 编号短条）。远航赛「活动说明」=纯编号短条，也合格。
- **反例**（钓鱼 3749 规则页 v1 被批「太丑」）：每段装进表格行框、整段粗体、段间大空行、无编号、行首标点（没做避头尾）、写实现口径（「按结算前等级取档」「UTC0点」）。
- 做法：复用上述界面同一规则组件和 Text 富文本 color tag，不自定色/字重；一条只讲一件玩家关心的事，≤8 条/节。


### 钓鱼3749 实际礼包入口、套装船体与规则生产落地（2026-11-16，MR !5696）
- 礼包可见奖励横滑先追真实导航：FishingGameNavigation.ShowAchievementPacks→UIMonopolyAchievementPkg。旧UiFishingPackage不是现役入口。奖励固定根宽505.18但5项需572.44；包一层TFWScrollRect+RectMask2D，原ChildGroupController与支付/锁定绑定保留。ScrollRectFilter只吃横向，纵向转发实际LoopScrollRectBase；保存原filter，普通BindData和行复用必须恢复。
- 高级船体有UnitTroopID，不能只对UnitTroopID==0的部件启用套装。通用UISkinPreview先查GetSkinSuitCfgOfSkin，再加载FinalSkin、等待模型、按配置开启三类附加节点，异步版本令牌防旧请求串台；普通皮肤回归无残留。不能按道具ID特判模型。
- 主页排行只展示首项先看RewardPreviewLimit及组内DisplayOrder，CReward.I吃行ID而非组ID；组用RewardInfos[group].IDs。钓鱼总榜已有高级15174，只交换高级与原首项排序，不改奖励内容，不造0或重复序号。
- 已批准原生规则三页签用UIRuleDesc.Pages可选表格，表头用原生条、深色数据与品质字，按字体测列宽。经典RuleIds分支保留。Text同文案别名复用原16语，搬行使用row_sync；共享缓存仅增量新增己方key，不覆盖整份。
- FINAL入口：C:/ADHD_agent/KB/产出-验证报告/X3_钓鱼3749_df交付_20261116/README.md。CN/DE/原规则11007、真实总榜15174套装三节点、横竖拖、普通skin1实机已验；新腿视频和云Text同步另账，不以本MR代报已交付。

### Edit 模式离屏渲染 prefab 出静态对照图（不进 Play，11-17 远航赛实测）
- ☠ 不能用 ScreenSpaceCamera + CanvasScaler：Edit 模式下画布不布局，出来只有纯底色。
- ☠ 活动窗口 prefab 根节点 localScale=(0,0,0)（打开动画从 0 起），实例化后要先把缩放置 1。
- 能出图的做法：临时根节点挂 WorldSpace Canvas，sizeDelta 1080×1920；正交相机 size=960；实例 RectTransform 撑满父节点；所有子物体置 UI 层（5）；对每个 LayoutGroup 调 ForceRebuildLayoutImmediate，再 cam.Render 读 RT。
- 进度条 fill 静态默认是整条（anchorMax=1），数据态要另渲一张把 fill 设成 0.3～0.5，才能看出底槽和填充件对不对。
- 范本：`KB\产出-数值设计\X3_联盟总动员\风格并排评审_20261114\v5_落地\render_prefabs.cs.txt`。
- 原生木条进度条三件套：woodenstake_jdt_1 是底，jdt_2 是「未达成」灰块（不是填充），jdt_3 是绿填充；公會集結令内槽用 img_VIP_bg_jindutiao_1，填充用 img_TXDS_jindutiao1。

### Play 里「真点 / 真拖」自动化（11-17 远航赛运行档）
- 工具：`KB\产出-数值设计\X3_联盟总动员\风格并排评审_20261114\v5_落地\rt_input.py`
  - `tap`：取节点中心的屏幕坐标 → `EventSystem.RaycastAll` → 对最上层命中物派发 down/up/click。命中的不是目标就报 BLOCKED，能暴露遮挡。
  - `drag`：用 EditorApplication.update 逐帧派发拖拽。
  - 路径支持 `Tile(Clone)[k]`，按序号取同名克隆行。
- ☠ ScrollRect 里的按钮挂了 EventTriggerListener（它也实现 IDragHandler）时，拖拽要靠 `ScrollRectFilter.FilterEvent(BeginDrag)` 转给 ScrollRect。它按「按下点 → 当前点」的位移方向判断要不要转。
  - 模拟时必须先移动指针，再发 BeginDrag，这和 EventSystem 超过拖动阈值才 BeginDrag 是一致的。
  - 如果在原点就发 BeginDrag，位移为 0，不会转给 ScrollRect，内容拖不动。
- ☠ 拖拽起手点要选视口中心，不要选某个页签：上一次拖动后，那个页签可能已经滑出视口，射线会打到背景。
- 原生化换底图时要连带检查文字效果：浅色字改成深色字后，原来给浅色字配的深色描边要关掉，否则在米色卡上发糊（远航赛奖励行）。

### 短时品质横幅与运行验收（11-17 钓鱼3749）
- 复用字体、真实鱼图DK和原生MaskableGraphic；质量从预览鱼配置读取。横幅与咬钩视频各自完成，最后完成者才开放收线；隐藏/领奖/重开统一清理，不改变服务端掉落。
- 自绘斜纹先拒绝零尺寸，并给步长设置宽度下限；极小高度也必须有限工作量。实机网格探针要准确选OnPopulateMesh(VertexHelper)重载。
- bridge在EditorApplication.update直调预览不能替代游戏事件时序：Time.unscaledTime可能滞后，650ms短横幅会在首次渲染前过期。受控UI预览用UniTask.Yield(PlayerLoopTiming.Update)后调原回调，并记录实际时钟及连续GameView帧；状态Playing=true不代表画面出现。帧截取记录真实偏移，不能把431ms伪称精确200ms。
- 范本与四品质实机/网页对照：`C:/ADHD_agent/KB/产出-验证报告/X3_钓鱼3749_稀有鱼表现移植_20261116/警报横幅_20261117/README.md`。此范本仅验表现、输入等待和生命周期，不代替消费/掉落/发奖端到端验收。

### 行军套装预览的底部特效诊断（11-17）
- 先分两条链：ShipSkinSuit.EffectNodes控制模型预置的套装特效；ShipSkin.FxID→Skin.DK_Prefab→EFFECT_MOVE_MOUNT控制独立航迹。套装/船体页与航迹页有不同显示条件，不能混改FxID补套装粒子。
- 根节点active不能证明完整效果：要查嵌套prefab的子节点覆盖、动画控制、粒子/Renderer和最终画面。JuneSuit2025All内三个关闭节点的假设已降级：All另有启用的water_a (2)/water_a (3)/shuipo (1)，用相同材质且loop/playOnAwake均1、粒子参数与P2一致。禁止据三个关闭值直接全局开启，可能重复叠水面；先读已启用粒子的实际播放/渲染态，禁止整棵特效子树强开。
- 代码续查已确认：P2 High/Low原始All也有同样三处关闭，L1/L2无此覆盖；原动画不恢复三节点，X3预览仅开启配置根，不是新清理逻辑关掉。不能把原资源完整形态差异直接判为X3漏搬。初始搬运6eb9d063db4明确专属航迹未做、FxID3001沿用普通航迹；未做专属航迹与套装底部粒子关闭是两件事。Unity排队期间先把这些静态链查完。
- 链路/现役科技套装1001对照与当前未决项：`C:/ADHD_agent/KB/产出-验证报告/X3_行军皮肤底部特效_20261117/README.md`；需要共享owner后再做实机，不把源码对照说成运行通过。

### 米色底可读性一次扫全页（2026-11-17 远航赛第二轮）
- **症状**：界面从深蓝底换成米色台账条（img_ledger_bg_taizhangliebiao*）后，深棕字还挂着深蓝底时代的深色 Outline（#051229），糊成一团；压在黑胶囊（Common_frame_blackBg）上的字反而是深棕，看不见。
- **离线扫**：`python KB\方法论\tools\x3_prefab_text_style_dump.py <prefab> [--images] [--filter 子串]` 列出每个 Text 的路径 / 字色 / 字号 / Outline·Shadow（色、距、开关）。筛「字 luma<0.55 且开着 luma<0.35 的描边」= 嫌疑清单，一次改完。
- **现役口径**（米色行，均无描边）：ActvTaskTemplate 标题 #4C2E24 / 计数 #664C2B；UIExpdBattlePassTask 任务字 #432D1D、状态 #412F20、数字 #7B5D38。进度条：槽 img_VIP_bg_jindutiao_1 + 填充 img_TXDS_jindutiao1，高约 52，填充内缩 4，数字 #FFF6E9。BP 等级菱形（ui_battlepass_point_2 金 / _1 灰）：已达数字 #4A2F1B 无描边，未达 #F5EACE + Outline #00000080 (1,-1)，字号 36。
- **离线改**：`KB\方法论\tools\x3_prefab_yaml_edit.py`（当库 import）按节点路径改字色 / 开关描边 / 换 sprite / 改尺寸 / 新挂 Outline，逐字段替换，diff 干净；改完仍要实机并排图验收。
- **看截图先核版本**：用户发来的「还是黑的 / 还是浅绿」先查截图来源与共享主仓 HEAD 是否含修复（远航赛 11-17：截图来自修前录屏，主仓 42cf8fcaf8e 不含 !5672/!5703），别对着已修的节点再改。

## 11-17 远航赛第四轮：浅底卡片上的数值行 / 页签描边 / 横滑页签（实机打回三连的结论）
- **浅色或着色卡片底上的数值行**：离线算对比度过 4.5:1 也不够，实机字发虚（用户直接说看不清）。现役做法 = 半透明黑条打底 + 浅字描边（UIActvSevenLogin DayItem/TabDesc：#00000096 底 + #FFF6E9 字 + #00000080 描边；条用 `Common_frame_blackBg` 九宫）。
- **「图标+数字」整体居中**：父节点挂 HorizontalLayoutGroup（ChildAlignment=MiddleCenter，不控子尺寸），数字挂 ContentSizeFitter(Horizontal=Preferred)，照 UIActvDailyRank Top/Time；别手摆 x 坐标（位数一变就歪）。
- **页签字挂 BetterOutline（Shadow 子类）**：未选中浅字要描边，选中米色牌换深字时必须 `GetComponent<Shadow>().enabled=false`，否则深字叠深描边糊成一团。
- **横滑页签露半张牌**：视口宽 / 页签步距不是整数就必露。算「牌图可见宽」（去掉透明边），把间距调到一屏正好 N 张、可滚距离 = 整数个步距，再让 ScrollTabIntoView 永远吸附到页签左沿（远航赛：步距 262→217，间距 -33）。
- **品质色卡没有现成件**：金 = 现役 `img_ledger_bg_taizhangliebiao3`；蓝/紫 = 米色台账卡 Image.color 乘色（#86BDFF/#C49AFF），不出新图。
- 离线 YAML 给模板格加子节点：`x3_prefab_yaml_edit.py` 新增 `clone_go(src, parent, name)`（复制无子节点的简单 UI 节点，新 fileID）。

## 11-17 远航赛第五轮：「做成酒馆风格底栏」/「通行证底板跟酒馆 BP 统一」的现役件清单

**酒馆活动底栏 = `Activity/UIActvMainPanel.prefab`（所有活动组共用，组可经 ActvGroup.TopFrame/BottomFrame/ExitBtn/LightTab/DarkTab 换图）**
- Panel/Bottom：`img_cm_bg_2`（DK_img_cm_bg_2）1080×150 Simple；ReturnBtn：`img_cm_anniu_return` 184×136 锚(0,0) pivot(0,0) @(-13,14)。
- TitleList：底锚，pos 100 / size -200 ⇒ **视口 x 200..1080**（☠ 别看 pos=100 就当左边 100：拉伸锚 offsetMin = pos − size×pivot）。
- TabItem 180×200（Off=`img_gift_btn_2`，On=`img_gift_btn_1`，常量 KEY_ACTV_TAB_DARK/LIGHT），HLG 间距 0；图标 124×136 中心 +(3,13)；Text 底锚 (-24)×80 @y5，32 号 #EFDCC1 + BetterOutline #3F2212C8 偏移 3；红点 40×40 右上。
- **选中只换底图，字色/描边/位置都不变**（UIActvMainSlotItem）；横滑无吸附，只按 index/count 设 normalized（右边常露半张）。
- 图标是 ActvOnline.ActvIcon 那种无框立体物件，不是圆框——自家页签图标若同画风直接沿用，缩到 ~110（酒馆图标自带留白）。

**酒馆积分 BP 板子 = `Activity/UIActvBattlePassScore.prefab` Content**（海誓航程 / 公会集结令同一套）
- Bg（HLG）：1 = `img_Activity_bg_integral_6` 红、2 = `_7` 橙、3 = `_8` 黄（都带 spriteBorder，Sliced）；frame = `_5` 金框九宫 44、**中心透明**（必须垫列底，不然露页面底）。
- 列头 integral_2/4/3 + 图标 f1f8be49/2a7e6457/b5967312 + sp_Lock；等级牌 img_battlepass_bg_2；行节点 ui_battlepass_point_2(未达 76)/_1(已达 88)；竖条 img_TXDS_pd_5/_1。

**子页是叠在主界面上的独立窗口时，底栏变高要动子页**：远航赛子页底边 158（bg pos79 size-158）挡住 200 高的酒馆格子 ⇒ 5 个子页 bg 改 pos100 size-200，底锚按钮 +42、它上方的滚动区从下边缩 42（中锚节点 size-42 / pos+21），顶锚不动；先列每页 Root 直系子节点锚点再定（底边已远高于 200 的不动，例：功勋页按钮）。

**离线草图（不占 Unity）换「底板」做法**：截图 − 旧底图（按 prefab 坐标精确贴回，Root 中心=(540,960)）差分抠前景 → 开运算去纸纹噪点 → 闭运算补洞 → 已知不透明件（列头/按钮/道具格）强制按 rect 并入、细字牌用牌图 alpha 当遮罩 → 换新底再贴回。☠ 位置差 8px 差分就成一片花（第一次就栽在估坐标上）。脚本：`D:\X3_v5_round5\scripts\board.py`、`draft.py`。

**工具**：`x3_prefab_yaml_edit.py` 新增 `set_anchor(path, amin, amax, pivot)`、`set_comp_field(path, script_guid, field, value, indent)`（HLG 间距/padding、Text m_FontStyle、BetterOutline 颜色）、`child_index(path)`（配合 clone_go(index=) 插到某节点之前当垫底）。

### 活动页「连锁礼包入口」按钮（2026-11-17 老虎机缺入口定位）
- 机制：页面在 `UIHelper.SetActivityBaseInfo(..., goGiftEntry: <节点>)` 传入礼包入口节点 → `UIHelper.ShowActivityGiftEntry`（UIHelper.Activity.cs:600）按 `ActvOnline.ChainPackID>0 且连锁未买完` 显隐并挂 `RedPointType.ChainPack` 红点；点击走 `UIHelper.OpenChainPack(activityId)`。
- 范例：福箱 `UIActvCrafting.cs:140` 传了 `mGoGiftEntry`（页面右侧礼盒按钮）。反例：老虎机 `UISlotMachine.cs:41/80` 没传、prefab 无节点 ⇒ 配了 ChainPackID 也没有入口，只能从 HUD/领券页进连锁。
- 判据：新活动页配了 ChainPackID 却看不到礼包入口 ⇒ 先查该页 SetActivityBaseInfo 有没有传 goGiftEntry，别去改配置。

- **实机坑（11-17 实证）**：`img_cm_bg_2`（CommonNew，1080×140 源图）顶部 19px 是半透明阴影（alpha 0→58），拉到 150 高后约 20px 透明。酒馆主界面上它压在内容上当阴影没问题；但若子页是独立窗口、底栏上方用深色衬底遮主页，衬底必须向下盖过底框上沿 ≥20px（远航赛 Img_TabBarBack 60@170→80@160），否则露一条海面缝。
- **共享主仓临时叠加先比分支差**：叠前跑 `git diff --stat <主仓HEAD> <功能分支tip> -- <功能目录>`；主仓常停在旧 df，缺前几轮提交，只叠本轮改的文件会编不过或界面混版（第五轮原清单 7 个→实叠 17 个）。

### 外语文案长度 / TFWText best fit（11-18 实测，折扣券页签）
- TFWText（UGUI Text）的自研 BestFit **只对 cn/zh 生效**（`TFWText.LanguageIsContinuousWriting`），其余语种走 Unity 原生 best fit。原生 best fit **不会把单词从中间切开，放不下就一路缩字号**（实测德语 Black-Friday-Rabatt 在 156×80 里缩到 17 号，日语 ブラックフライデー割引 缩到 14 号）。所以外语长度的风险是「字小到看不清」，不是「断词」。
- 验外语长度别凭字体估算（会误判断词），用离屏渲染真实 prefab 逐语种读 `cachedTextGenerator.fontSizeUsedForBestFit` / `lineCount`。脚本范例：`KB\产出-数值设计\X3_月卡会员化_券载体_20261113\页签外语长度实测_20261118\`（反射临时改 `LocalizationMgr.sCurLanguage`，finally 还原；execute_code 的 SPEC 不能带真换行，用 ¶ 分隔）。
- 活动中心底部页签 = `UIActvMainPanel/Panel/TitleList/View/TabItem/{On,Off}/Text`，156×80，字号 32，best fit 3~32；中文 4 字（128px）放得下一行，6 字（192px）会折行。
- ☠手写/脚本改 prefab YAML 时，m_Text 等字符串以 `[` `{` `*` `&` `!` `'` `"` 开头必须加单引号（Unity 自己序列化会加）；不加会被当成数组/映射，整个 prefab 加载失败。11-18 远航赛本期功勋弹窗 `m_Text: [ABC]深海远征队`（f4642247546 引入），修复是 df 235c234da55 + dev !5836。自检：按 `--- !u!` 切段，逐段 yaml.safe_load，0 失败才提交。

## 11-18 两个坑：prefab 文本以 [ 开头 / 页签外语过长只缩字号

- ☠ **手改或脚本写 prefab 时，`m_Text` 的值以 `[`、`{`、`*`、`&`、`!` 开头必须加单引号**。例如 `m_Text: [ABC]深海远征队` 会被 YAML 当成数组，Unity 加载整个 prefab 失败，Console 报 YAML 解析错。远航赛本期功勋弹窗就是这样打不开的：f4642247546 引入，df 由 235c234da55 修复，dev 是 MR !5836。提交前扫一遍：`git grep -n "^ *m_Text: [\[{*&!]" -- "*.prefab"`。离线拼 prefab 的脚本写文本时一律加引号。
- **页签文本（TabItem，TFWText 156×80，best fit 3~32）放不下时只会缩字号，不会从单词中间切开**。11-18 用字体做的静态估算判断成「切词」，是错的，以 Editor 离屏渲染真实 prefab 实测为准。所以外语页签的风险是字太小（≤18 号算偏小，14 号不可读）。实测方法和结果见 `KB\产出-数值设计\X3_月卡会员化_券载体_20261113\页签外语长度实测_20261118\`。日语、韩语、泰语在 Editor 里用的是 Windows 回退字体，真机宽度会有出入。
- ☠ **至尊皮档位标签底板（DK_CollectIcon）美术规格**（11-18 艾琳娜 / 星璃标签框不住字）：SkinMark 底板 Image 固定 160×64（照传说 title5 定的），字框 110×34 居中，固定 28 号字，代码不按底板调位置。所以新至尊底板必须照凌霜 / 柳柳的规格出：**198×72、内面板水平居中、面板高 ≥30px、左右饰物不侵入中间字区**。否则字会溢出或压到饰物。测量图：`KB\产出-本地化与美术\X3\黑五至尊皮_标签配色与入场视频糊_20261118\6_*.png`。开至尊美术单时把这条写进需求。

### 海域藏品原页切节日册：上下文分流与嵌套卡位监听（11-20）

- **最新用户决策覆盖11-16的局部规则**：从玩家信息「海域藏品」进入后，主动选黑五也留原主书架UICardBookEntrance→原UICardBook详情；独立106113活动入口仍Festival→Handbook。不全局回退51ee824242c：海域UIData传KeepOriginalUI=true，其他调用默认false，沿实际章节点击继续传递上下文。不要再把海域主动选黑五判成误入原界面而全局重定向。
- 原页节日数据与展示背景分开：真实册/章/卡/奖励/数量/倒计时保留；普通展示背景解决黑字叠黑底；原标题框274.4196×130按实际字体宽度单行适配；同步本地选册让原卡包页读取当前册，原回收币取当前册配置，不硬编码某节日ID。
- **嵌套卡模板字段必须在Start之前序列化到自身监听器**：Handbook原Slot模板先执行Start，OnLoad临时补TriggerListener只能救后续克隆，首格仍无监听。只在Handbook嵌套MiniGameCard上覆写自己的EventTriggerListener（17行），不改共享卡片prefab；master删除旧3行必须与17行同MR原子提交，入口MR别带删除。
- 验交互用同一PointerEventData完整pointerDown→pointerUp→pointerClick，目标取实际序列化TriggerListener.gameObject；不要只看字段非空或直接Show详情。最终组合已连续实测原册首卡、黑五6章原详情首二卡/末章首卡、106113真实活动页签→手册普通/黑金首二卡、海域重进。QA32693卡数量0，只证明未拥有态点击/卡名/ID，未覆盖已拥有立绘或交易。
- 接管唯一入口：`C:\ADHD_agent\KB\产出-验证报告\X3_鉴赏家手册卡位点击_20261120\黑五走原界面_用户确认\README.md`；74.9秒实录、26步原图、接触表、6文件/MVID/状态/偏好逐字节还原回执：`D:\SeaCombinedRuntime_20261120_1555`。入口master !5953/df !5954；资源master !5944/df !5941。
- **16:12追加离线核查**：SetCanPlayVideoSign写共享本地选册并Fire，通用原卡包及其子红点、互赠的新增/更换心愿选牌子页会跟随本地册；独立106113与节日导航显式传BookId，当前代码三个Show Festival调用均传参。同一期提示另用“角色+建号时间+册号+期末时间”key，先Mark再Show，海域写选册不会清它，不应每次重弹。互赠主窗全联盟心愿，奖励币是1009联盟币，不能换成230015黑五回收币；原主书架大奖点走UIBubbleTip.ShowItemTips，铭牌Title/皮肤进预览，不走UIItemInfo数量/使用。两MR代码全部直接/间接选册读者（各26命中、9文件）及准确commit行号见唯一入口下`离线核查_1612/离线核查结论.md`。此补充按leader要求只读完成，未新增实机或占Unity。

### 节日续册：轮次奖励与运行验收（11-20）

- 普通书架背景/入口上下文继续由KeepOriginalUI管；章奖统一取GetGroupRoundReward，节日页和手册预览须取同一轮。实测合流保住Album_bg_Normal02与手册17行首格绑定，不以整文件回退修复奖励。
- 续轮整本多资源行逐项显示图标、数量与时长；加速资源要同时保留“1h”和“x4”，不能只显示数量。黑五三轮实例：蓝64/紫26/橙18/1h×4；隐藏原外显模型/图标和加号，原生确认明确每卡扣1及余卡/券/币/包保留。
- 关闭开关补画面可在已授权的本地服中只改私有Book bytes开关，同步客户端/Game/Map/Center及MD5→ReloadGameServer→客户端ImportAsset+CCardGallaryBook.Reload，再回读双端开关和存档，不必为热配验收主动重连触发独立检疫开场。已有R3关闭态与旧首轮关闭态是不同覆盖，报告分开写；旧DLC实包不能由新客户端关开关替代。
- 同cfg/到期的自选券会聚合：领奖前11、领奖后15是新增4券；验证保留应检查旧到期键数量不减少且全量仅净增4。单纯切轮没有发券，此时要求整个限时实例映射完全相等。
- 源指纹用录前prepared overlay（SHA与实际叠加及交付源相同）；录后冻结副本只作归档，不能把新复制的mtime当源码新改，也不能拿已还原主仓的SHA证明候选。实例及连续片/还原/边界入口：`C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120\README.md`。

### ☠ FitTextSingleLine 别用在「靠溢出显示」的原生字框上（11-23 集卡册续册）
- 现象：按钮字「领取奖励/开启续册」缩成 18 号小字。原生 Button9 子 Text 字框只有 72×20，靠 HorizontalOverflow 显示「收取」40 号；`UIHelper.FitTextSingleLine` 按 `text.rectTransform.rect.width` 缩字 ⇒ 必缩到下限。
- 判据：调用前读运行时字框 size 与原生 fontSize（mOriginal*），字框宽 < 原生文字 preferredWidth 就是溢出型字框。
- 做法：按**父按钮宽 − 内边距**做单行缩字，上限=原生字号（实例 `UICardBookFestival.FitClaimLabel`，420−80，俄语最长 36 号 339px）。
- 同案：内容行从「铭牌+家具」变成「纯资源居中」时，原生按钮/已领取字的固定 x 偏移会压住格子数量 ⇒ 内容布局分支切换时，叠在上面的按钮/状态字一起跟着换位（续轮 (0,-128)=进度条位）。
- 取证小技巧：UnityMCP `manage_camera screenshot` 只能存项目目录内（会弄脏共享主仓）⇒ 用 execute_code 调 `ScreenCapture.CaptureScreenshot(@"D:\...\x.png")` 直接写盘外目录（工具见 `KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120\实机验收\自测_20261123\tools\shot.py`）。

- ☠11-23 集卡册续册：代码里给节点设 localScale 时，必须先存 prefab 原生缩放再乘（`orig * k`），不能写 `Vector3.one * k`。`done` 原生就是 0.8，写成 one×0.8 等于没缩，另一分支 one×1 反而把 R1 按钮放大了。实机图横比时没量出来，是 agy 评审前读节点数据（inspect-claim）才发现的。改缩放前先读目标节点的 localScale。

### 原生Editor生成器的程序集与包引用（11-24 小额随机转盘）

- `Assets/Editor`下无自有asmdef的脚本进入默认Editor程序集，不一定能引用X3的Framework/UI。手工CSC提供全套-r后0错不能证明原生可编译；生成器新增Editor-only asmdef显式引用Framework/Framework.Localization/UnityEngine.UI（使用业务类型再引GameMainLogic），以原生`scriptCompilationFailed=false`及实际加载版本补证。本案TFWText本来就在TFW.UI，不能靠乱加using修程序集边界。
- 原生文本模板会附带包组件。例如Gradient2的GUID `45facfdc6a639f041b007c036dc527b8`来自固定`com.tfw.unity-ui-extensions@2.2.7`。稀疏WT缺PackageCache时会被GUID门禁拦下；先核Git manifest锁定版本与实际包版本，再在自有WT接入该匹配缓存供只读检查，不改GUID、不伪造声明、不跳过门禁，不在WT另开Unity。
- 三prefab的原生缺失脚本0、UI层5、Root齐全，只是资源结构证据；不替代真实角色登录、Hub入口、购买演出、六态录屏和agy视觉对比。共享完整版本切换会引入非本功能资源导入成本，按排期预留还原窗口，不能用编译完成冒称视觉通过。
- 接手入口：`KB/产出-数值设计/X3_12月圣诞节/小额随机转盘_开发_20261124/共享Unity_A_执行与还原_20261124.md`；生成6文件SHA、原生资源检查、候选/原版协议与16:52还原回执均可追溯。

### 完整切换后的Play实载边界与偏好缓存还原（11-24）

- 小额随机转盘R2实际遇到：候选源码2682、Bee及后处理有新产物，Play却载旧GameMainLogic 2680；TCP/原生HTTP同PID同域回读一致。普通/清缓存重编和asmdef重导入未解，最终根因仍未核。先停购买并按档期还原，不用候选DLL替换绕过；下一档先核源码→Bee→后处理→ScriptAssemblies→Play的协议/MVID，再录业务状态。动态C#中const可能来自编译引用缓存，跨重编断言用运行时反射字段。
- 新QA改动PlayerPrefs后，直接恢复注册表不足以保证Unity内存缓存恢复。仅对本轮改过的五个key按原类型调用PlayerPrefs恢复/删除并Save，再核完整注册表SHA/值；原场景原本干净时重载其基线文件，清掉未标脏的GameBoot测试UUID/SID覆盖，不保存测试场景。
- 接管证据：`KB/产出-数值设计/X3_12月圣诞节/小额随机转盘_开发_20261124/共享Unity_A_R2_阻塞与还原_20261124.md`。R2已交回leader，六态与支付未验，不能作为成功验收配方。

### 原生窗口根Canvas契约与静态渲染边界（11-25 转盘R4）

- UIBase.InitCanvas/ShowSub读取窗口根Canvas；PreviewScene外包Canvas可以渲染图，却掩盖窗口根缺Canvas的运行错误。生成新窗口时复用同类UIActvSchedulePack根Canvas/CanvasScaler/GraphicRaycaster，再检查真实Hub ShowSub。UnityEngine.Object判空用`== null`，`??`不处理Unity假null。
- 全版本切换后显式Refresh可能被纹理导入/AssetPostprocessor占用数分钟；R4实测354.771秒（managed callback300223ms），超过HTTP240秒。先记录compilationStarted/Finished，再核rsp→raw→post→ScriptAssemblies→Edit/Play的协议、MVID、新类型，不能把HTTP超时当失败或排队ACK当完成，更不能盲重试/换DLL。
- 新QA清FastLoginKey/ID时还要按原类型核LoginFlag，旧FastLogin标记会使新UUID登录返回1001008。还原先用PlayerPrefs API恢复内存值，再全量核注册表，不打印凭据。
- 案例：`小额随机转盘_开发_20261124/R4_编译与购买联调_20261125.md`。本轮编译/购买有证据，但购买后被累充页切入，六态及完整流程未通过；不是视觉成功配方。共享归还后不得继续桥调用。

### 首充自动活动弹窗与支付演出生命周期（11-25 转盘离线修订）

- 初次充值会新开101108，UIModule.OnActivityOpenForNewbieRecharge与后续OnRechargeForNewbieRecharge是两条路径；前者直接PushActivityPanel、后者已有panelActive避让，不能只检查“充值事件监听”。转盘案例服务端先回结果、再总充值199、再开101108，宿主随后被替换。
- 需要暂缓自动弹窗用WndMgrEx出队guard（保留原Push），不是入队guard/清队列/吞事件；范围限定当前转盘及101108，生命周期配对注销并RetryPopupDequeue。记录被阻止的队首会使后续同队列项顺序等待，不能宣称全无副作用。
- Hub刷新默认RefreshChildCount会同步临时切页，再SwitchTab；同一个已显示转盘在自动刷新中应保留，不能反复ShowSub→OnShown清动画/重置结果基线。用WndMgr.GetSub查真实子页；WndMgr.Get不是子页查询。其它活动页、手动切页和新实例维持旧行为。
- 原生Item模板200px内的固定25px inset/36px数字不适合44px图标格；本实例按尺寸比例排icon和右下数量，不改公共ItemUnitView。克隆标题当正文要去掉继承的粗体/大描边/渐变。
- 本条已有离线CSC0与21项队列/保留条件回归，未有新原生六图或实机通过；入口：小额随机转盘_开发_20261124/离线修复_首次累充切页与v7布局_20261125.md。


### 状态暗化与离屏夹具覆盖（11-25 转盘Gemini R1）

- 锁定/已购卡片用独立黑色遮罩改变亮度，整卡CanvasGroup.alpha保持1；锁和勾放遮罩之后，才能压暗纸面而不透出背景/淡掉状态图标。发光选中框用细边/描边，不用实心品质底板覆盖浅纸正文。
- 浅底文字继承自标题模板时，检查BaseMeshEffect、FontStyle与渐变，不只改text.color；记录行可用分色时间/类别价格/道具名保留层次。原生Sprite语义必须核图：本案fenye2实际亮、fenye1实际暗，不能仅凭文件名或评审举例名认状态。
- PreviewScene夹具每个页面/弹窗根也必须stretch至目标画布，并显式设置跑动/停格/售罄所有互斥组；旧夹具缺隐藏购买组、无根拉伸会制造“缺暗罩/积分穿帮”。夹具截图只评静态，不证明生产交互。代码、生成器与夹具共同更新后仍须原生重生出新图，不拿旧图复用。
- 接手入口：`小额随机转盘_开发_20261124/Gemini_R1八项整改与R2出图待办_20261125.md`。本条为定位/实现经验，当前仍待原生复评及流程验收，不是视觉成功配方。

### Linear画布的遮罩亮度与程序集名门禁（11-25 转盘R2）

- X3当前ProjectSettings使用Linear空间；普通黑色Image的alpha与截图可见RGB降幅不相等。转盘R2的alpha0.75全屏罩实际同比背景RGB中位约0.488，不能看Inspector已有0.75就断言视觉够暗。按可见目标换算alpha并留原生Play复核；本案修改仍待R3视觉与流程验收，不列成功配方。
- 有缩放的礼盒丝带留白按最终变换算，不能只比较未缩放Rect。当前后排脚点666、盒高1855×144/1718、丝带局部y12、停格1.15，顶约501；引导底474，留27px。
- 离线CSC的输出文件名必须仍为GameMainLogic.dll（放不同构建目录），生产生成器按程序集名生成HudTypes/ErrCode；换成minimum-GameMainLogic.dll会出现53个假缺定义。源枚举需排除嵌套asmdef、Editor、Server~等Unity忽略目录。
- 接手入口：小额随机转盘_开发_20261124/Gemini_R2整改与含Play最小集_20261125.md；最小协议生成2681和客户端CSC0只是离线补证，非端到端运行闭包。


### 新协议活动的最小实机闭包与录前入口预检（转盘R6）

- 新协议功能要连客户端源码、生成协议、配置、三服代码一起验证，但不等于整仓切df。R6把本功能专属hunk整合到原58a3基线，在自己的稀疏WT官方导表/协议生成/构建后仅叠最小178文件；所有旧表行0改0删。其再生协议2681，不把完整df的2682当判据；用实际三层DLL/Edit/Play的协议、MD5、MVID同一性验真。
- WndMgrEx出队guard的101108限域方案已在新QA五笔真实金砖购买验证：买后始终回转盘；离页后101108累充正常补弹。保留队首与生命周期注销/Retry的设计不变，未吞事件；不能由此推广到所有礼包。
- 新QA仅SkipAllGuide和UIMain焦点检查不足以保证首次进活动没有缓存引导。R6开场约0–3秒残留绿箭头，之后清Hidden根才消失。后续应录前真实进出Hub预热、验证入口画面干净后再开录；只清当前QA的引导，不隐藏功能组件或全局屏蔽所有活动。R6残留已披露，不能当作干净录制的成功配方。
- 还原按原在途/运行闭包SHA、完整status/index、偏好、时钟、三服及原生旧协议核对；Library经原生重编MVID可变，禁止为了凑原MVID手换DLL或把变化伪报不变。
- 当前入口：`KB/产出-数值设计/X3_12月圣诞节/小额随机转盘_开发_20261124/R6_实机录屏与还原_20261125.md`。功能流程通过，视觉仍待Gemini r3；R6 owner已交回，授权过期。


### 原生道具数量样式与用户现场保留（转盘R8历史，字体已由R9纠正）

- 克隆Public/UIItemTemplate时，txt_count的BetterOutline与字体属于原生组件契约；本轮用户要求数量与UIItemReceive一致，数量实例保留原生柔和棕影，AlibabaPuHuiTi/象牙白/右下xN，不走通用标题的ExOutlineMix重建。该例外只管数量，标题/中奖字按各自获审样式。小图标按尺寸排count内边距，不改公共模板。
- 用户要亲自体验时，新QA金砖与未购次数须回读，不能为了收集旧六态而先买完。独立本轮主页/现场账本只证明所交未购主页；购买后运行态与视觉打分不继承上一轮。备份与自动磁盘急停保持到用户看完，再按明确授权还原。
- R8原生统计77个数量文本均Alibaba+BetterOutline、缺失脚本0/RawImage0；主页已自看，用户终审待进行。入口：小额随机转盘_开发_20261124/R8_四项精修与用户Play现场_20261125.md。


### X3原生字体必须核内置引用（转盘R9）

- 以现役prefab和FontDefaultReplacer为准：内置LegacyRuntime字体序列化为fileID10102、guid0000000000000000e000000000000000。R8把Alibaba当原生的判断被用户推翻；不能只核BetterOutline类型就声称字体原生。新标签继承原生sText.font，原生Item/txt_count与Buy/title不覆盖字体/材质/效果。
- 生成后扫描所有m_Font行非内置数必须0，再用AssetDatabase加载后及真实Play对象比对内置Font引用；嵌套prefab可能不在本文件重复写字体，单扫YAML不足以覆盖全部实例。R9两文件307行引用、861个文本实例均通过；用户终审尚未定稿，不能称视觉接受。
- 用户连续留Play改下一版时，原始还原备份保持唯一根；更新恢复脚本识别新归属，不重拍基线覆盖原像。E盘不足时将还原候选归档写D，避免“备份在但还原落盘失败”。原工具另存、原像manifest SHA核前后未变。
- 入口：小额随机转盘_开发_20261124/R9_原生字体与转盘比例_用户Play现场_20261125.md。


### 连续Play精修的底部空间与测试期（转盘R10）

- 调底部留白以真实GameView与RectTransform屏幕坐标为准；改AnchorBottom容器时同步卡高/行距/半高、选中框/遮罩、卡内Item与文本，避免只下移容器导致子节点越界。本轮按用户精确坐标：BottomPanel1224/h558、Packs1252/h266、卡288×124、行距136、Purchase1524/h198；实测Integral y1650..1704，未压底部绿色标签。
- 连续留Play几轮后原测试期可能到期；先核本单旧QA零交易与服务器实例，不把GM返回0当服务器实例已删。本轮GMRemoveByCfg只删旧个人实例，等原服务器实例自然结束后核空，再创建180分钟本地测试期；原像恢复备份和时钟不改。只证明本地GM行为，不推断线上问题。
- 本轮只验未购主页，5档留给用户；字体函数和记录生成同R9逐字不变、两prefab字体非内置0，R10视觉终审待看。入口：小额随机转盘_开发_20261124/R10_舞台放大与底部收口_用户Play现场_20261125.md。


### 原生字重、描边与子页可见性（转盘R11）

- 原生感要一起核font引用、FontStyle与字效。R11仅10102仍被用户指出页签/固定字过细：生成器Text默认Normal且删除BaseMeshEffect，Refresh又把未购Fixed设回Normal。生成和刷新必须一致；暗底25号Bold+BetterOutline(暖棕/2,-2)，亮底深字关闭描边，羊皮纸卡Price/Fixed/Range/Hint用Bold但不加粗描边。保留克隆的原生效果组件供按状态启停，不为统一字体删除它。
- 盒子alpha裁边后的Rect、运行态GetWorldCorners、接触阴影/高亮外扩一起核；调整卡高/行距时同步运行中心公式和选中框/遮罩。本例五格本体pairwise0、Subtitle/Tabs净空10，数量小格21号(-8,6)，原生数量字体/BetterOutline不替换。
- QA准备先关剧情再开Hub；对隐藏引导盲调CloseGuide可能扰动子页focus。IsActive/数据正确不代表Canvas启用与真的可见：同时核Canvas.enabled、真实购买控件raycast并看图。当前QA的Guide调度取消和注销监听不一定清掉FakeRoot已生成效果；本例只停用已定位的DK_Fx_UIGuide_002_23残留，不删除/修改公共引导资源、不停其它特效。它是QA清场配方，不是上线修复。
- 当前入口：[R11原生字重与叠层·保留未购Play](C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/小额随机转盘_开发_20261124/R11_原生字重与叠层修复_用户Play现场_20261126.md)。本轮主页、切页、空记录通过，购买后状态保留给用户；不继承R7的94分。


### 原生圆角卡面与运行前置（转盘R12追加）

- 小卡别照搬有内部装饰细线的ledger牌匾：窄卡Price/Range会被内线穿字。原生img_cm_bg_tanchukuang（20px切片）无内线；Selected用img_gift_xuanzhongkuang Sliced（32/64/34/58切片），替代四条手拼直角边。暗罩用相同卡面Sprite/尺寸/切片，让alpha轮廓一致；Selected不接射线。Row宽裕不压字可继续旧牌匾，不全局替图。
- UID已返回不代表UI已就绪；先等EventSystem.current及主界面初始化，再处理NPC/QA引导、用真实Hub Return/Open预热。已选中的Hub切换钮未必再次发回调，不能把点它当重开子页；最后核Canvas.enabled和真实按钮raycast，不手工强开Canvas冒充验收。
- GetSmallRandomWheel是客户端按需存档缓存，重登未RequestInfo会null。正常RequestSmallRandomWheel只读加载后再冻结余额/完整resultIds；不能把null当服务端丢档或重置QA。修改仅Editor生成器时，GML MVID可能不变，应验协议/磁盘一致和新Prefab精确字段，而不是强求业务DLL变MVID。
- 已在用户现场发生真实购买时，按最新追加授权保留进度；更新前等Spinning/Preparing均false、记录gold/resultIds，更新后核完整一致，不为“未购门禁”清档或加钱。当前例=[R12追加干净卡面/大奖29号与保留Play](C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/小额随机转盘_开发_20261124/R12_追加圆角卡面与大奖飘带_用户Play现场_20261126.md)，99302金砖/两笔已保留，仍待用户视觉终审。


### 独立命中爆发与双模式弹窗复原（转盘R13）

- 命中反馈用独立HitBurst层与独立Sequence，真实mSpinning停格才启动；静态已购回看不播。新动画、OnHidden、OnDestroyed统一Kill并归位，闪光/环/星芒/文字/星点同一时间轴；本例真实命中期间返回后旧页销毁、无激活爆发层。不要把静态高亮当动态验收。
- 一个弹窗复用概率与记录时，按模式同时还原摘要、Scroll/Viewport、行高/节距、节点可见性、图标列位置及滚动偏移；概率专属Name/Multi/Rate，不把概率数字塞进记录旧节点。概率→记录、空筛选→全部、空账号均需真切换检查。仅隐藏Filters不会回收上方空间。
- 新QA的UID/UUID确认后可先GM跳过序章，输入与主UI就绪后再点界面。CloseGuide(true)会调用DoReset，未初始化箭头的窗口可空引用；只清当前QA，按活动状态关闭并保留公共引导资源。Poco/桥在域重载期间暂时拒连，等真实服务就绪，不把失败后续命令当成功；非幂等GM/购买先回读，禁止整段重跑。
- 正式入口：[R13命中爆发与双弹窗](C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/小额随机转盘_开发_20261124/R13_命中爆发与双弹窗_用户Play现场_20261126.md)。本轮实机自验与21.77秒连续MP4通过；用户审美终审待现场看，高倍随机分支未强制构造，不继承历史评分。

- R13记录追加已验证：去时间需生成默认态与Refresh都SetActive(false)，保留purchasedAt仅排序；记录156/168、Total右齐到分隔线前18px，96方图标与标签间4px。概率行140/154独立，恢复记录时RandomItems显式回792/14，避免旧798/9混用。最新入口：小额随机转盘_开发_20261124/R13追加_结果记录去时间与紧凑排版_用户Play现场_20261126.md。


### UIParticle命中爆发接入与原生编译门禁（转盘R14，运行效果待验）

- 原生UI爆发放Root/RectMask2D之外的同级层，UIParticle.maskable=false、raycastTarget=false；克隆资源先核根Transform（本例开箱FX根scale为0，必须恢复1）与PS延迟/循环/自动播放，按实际Item世界中心定位。11系统/遮罩外/210scale3D已原生静态核实，真实渲染与爽感因磁盘急停仍未验，不能列视觉成功配方。
- 单页修改提供BuildBurstPage入口，禁止通用BuildAll顺带重生已锁定History。编辑器离线CSC引用须等同真实asmdef；本案生成器Editor程序集未引用Coffee，使用MaskableGraphic筛选组件全名+反射配置，未增程序集依赖。
- recompile接口success/exit0不是编译成功证明：核实际failed、协议、新MVID及raw/postprocessed/ScriptAssemblies与Edit域一致。后台delayCall未执行时先查委托列表，只迁移自己已确认的唯一回调到EditorApplication.update，不触碰MCP/Odin等回调。
- 磁盘触红线由唯一原像还原进程接管，先停QA准备与Play，禁止并发第二还原。owner交回后不再调桥；续测需要新授权及完整最小协议/服务端闭包，不能按仍保留Play的历史状态继续。入口：小额随机转盘_开发_20261124/R14_原生粒子命中强化_磁盘保护中止_20261126.md。


### R14_live原生粒子实机与抓帧边界（11-26）

- 已补真实购买：遮罩外原生开箱FX、maskable=false、根缩放1/scale3D210，在实际礼盒中心渲染出26粒子/8个可见UI渲染器，位置误差约1e-7；亮核/橙金喷发/星点肉眼清楚。静态回看与切页后粒子0/Tween空/Slots归零，非静态假播。用户11-26终审「可以了，很到位」；当前认可普通真实命中与整体界面，高倍随机分支未独立抽中，不继承旧评分。
- 单帧PNG压缩会卡命中帧；录制期间可保存实际GameView RGB24，之后无损转PNG。直接RT ReadPixels与Blit缩图录制器的DX11方向不同：本机前者无需vflip，后者仍需vflip，必须看文字方向。四连拍的实际时刻需从观察器记录，不用名义0.06/0.12/0.20/0.30代替；本案实为0.085/0.394/0.641/0.897秒。连续片输出30fps不等于原采集30，本案真实约19.5。
- 2680最小闭包的圣诞图标原资源映射存在、仅白名单漏新AO引用；只用MarkDisplayKeyAsValid对该精确键补内存，并反查已存在Sprite和路径，绝不关闭全局校验或把错误静默过滤。首段捕获到DK错误就保留判失败，修测试前置后新段0错才通过。
- 新QA拿到UID不等于FTE HUD已激活；quarantineskipall按实际UIQuarantineGameHud.IsActive选择分支，早发会跳错阶段。等真实HUD再一次完成本场，后续继续UI准备而非重发加钱/加等级。非幂等操作每次新订单独立标记并读余额/结果，不为重新取证清档。
- 原生重编可能在首次进Play时再跑一轮，必须以最终Play及三层磁盘新MVID同一性核准，不能沿用首轮Edit门禁的旧磁盘快照。留用户Play后的新还原根必须独立D，归属/监控/脚本都指新根，不能覆盖或误调用上一轮E原像。入口：D:/CodexEvidence/SmallRandomWheel_r14_live/README.md。

### R14终版标准录屏的绑定与判据（11-26）

- 售罄以现役`Root/Purchase/Unavailable`可见、原购买按钮隐藏、5张卡Bought及Remaining文案为准；旧`Root/SoldOut`节点始终隐藏，不能拿它作断言。UI观察器先用真实界面校准绑定，再录非幂等购买，不为错误断言重复造单。
- 基础布局零重叠和命中高亮终态分别审计：Slot0保持获审1.15倍时世界AABB可能出现约5px角部交集；按排版基础矩形检查零重叠时只读排除自身localScale，不改实机Transform，也不声称放大终态AABB仍全零。
- 新QA进入活动Hub仍可能触发弱引导；仅在本录制UID调用现役CloseGuide(false)/ActiveGuide(false)清理实际活跃引导，不能只隐藏旧箭头Root。录制结束移除自己的Editor回调。
- 录屏的转盘范围与离页后其它面板错误分账：本次5笔转盘实付/入账及101108延迟触发均过，但原基线UIActvCumRecharge初始化报10条缺节点/特效清理错误，片尾必须warn并保留原日志，不能写全片零错误；概率/记录片独立新审计0错。
- 正式两片为同一新QA32965，5笔199/499/999/1499/1999金砖，共5195、Item52003总42；源实际约21.3/20.8fps，输出30fps，连续GameView非拼片。复用工具、时间点、服务端对账及还原回执归口：`小额随机转盘_开发_20261124/实机验收录屏_R14终版_20261126/README.md`。
- 还原分别核文件SHA、协议MD5与Edit域MVID，不能互相替代。本次原像文件/24在途/偏好/三服均恢复，原生重编2680且最终无编译失败、磁盘与Edit域d71一致，但入场旧域fd16未复现；严格同MVID门禁未满足，已交leader如实记账，不能因版本2680就写“原MVID恢复”。按实际baseline清单取备份路径；本轮刻意未备份Library，不假定存在ScriptAssemblies原像，更不在交回后手换DLL或继续调桥。

### R15 总得合并、固定附赠与原生升级弹窗（2026-11-26）

- 展示合并不改服务端快照：静态格写 BaseNum*(1+multiplier)，保底/最高取倍率Min/Max；命中、累计、历史只用MainItemTotal(record,record.mainItem)。结算在专属RewardPop按itemID合并fixed/random后传原生UIItemReceive，不改公共prefab、不把钻石/VIP计入主材料。
- 附赠预览走UIHelper.GetPackEndowItems(packId,needIncludeGem:true)，过滤主材后按itemID合并；GuildGift预览道具不是背包直接到账的箱子。实发须核有盟玩家的UnionGiftData.giftDict：playerID/sourceCfgID/giftCfgID，不能用预览格冒充发货。
- Item2022会自动使用。VIP升级后Exp是本级余量，核总增量应加回已跨等级的CVip.Exp阈值；本轮10/25/50/75/100个100VIP道具实增1000/2500/5000/7500/10000点。原生VIP升级→VIP主页→返回必须真实操作保留，不能将2022余额0误判丢失。
- 录制自动化须等Poco controls目标ok，不能只看focus。领奖窗处于Hiding时仍会挡住已显示的VIP按钮。新QA先彻底排完升级/皮肤/NPC弹窗再录，非幂等失败不重发旧单；失败过程稿独立保留，新账号重录。
- R15正式DK依赖已写tableResInfo，不能沿用R14的精确键内存白名单补丁。配置导表在自有WT exit0；最小兼容叠加协议2681，不等于整分支生产包已验证。入口及模块决策/换皮清单：小额随机转盘_开发_20261124/实机验收录屏_R15终版_20261126/README.md。

### R16 图文附赠托盘与录屏前置（2026-11-26）

- 官方道具格嵌入“图标＋名称＋数量”的单元时，外层单元负责动态均分，内层原生Item保留品质框/Tips并隐藏重复角标；Name从CItem.Name本地化读取，Amount独立暖红文本。生成器须显式设置新名称与数量文本Bold，不能继承Text工厂默认Normal。816px空间实际3项各264宽、12px间距，长名BestFit17–22；1–4项由同一运行态公式排布。卡宽改动须同步Builder与Refresh动态居中公式。
- OpenActivityPanel返回不代表异步子页已完成加载；Hub父页和子页可能同时有focus，判断应核目标子页存在、Canvas启用与目标controls可交互。新QA先正常排完原生弹窗再录；预检失败先读订单/余额，不重放GM或支付。R16全过程保留真实VIP到账反馈，转盘范围和旧101108日志分账。
- R16只改两CS与主prefab，保护配置/服务端/历史概率弹窗/粒子不变。两片连续GameView及真实源帧率、5单资产对账与精确还原入口：`小额随机转盘_开发_20261124/实机验收录屏_R16终版_20261126/README.md`；视觉自验通过不替代用户最终审美确认。

### R17 单礼包与领奖后自动切档（2026-11-26）

- 只展示下一个未购档时，不能每次Refresh都无条件按completed推进：服务端结果在回放前已入账。mAnimatingRecord绑定购买档；ShowStopped清它之后，仍靠mSpinning保持mSelected；原生领奖Closed后才清旋转并选下一档。已售罄静态显示末档，分类各算独立进度。实际选择代码26回归加5单运行态持档/推进回读共同验证，不只测数学副本。
- 删除档位列表时，Prefab、OnLoad监听、Refresh、测试/录屏路径一起去旧Packs/Remaining引用；只隐藏旧节点会留下NRE。只运行BuildBurstPage，保护History/Public UIItemReceive及R14粒子。新精装金框/分割线有同名非Common图，显式Common/Shared路径防错误DLC依赖；文案受限时复用现有额外赠送key，不造裸key。
- 原生生成后可能又触发一次编译/域重载；入Play前重新核三层DLL与Edit域，再核Play实际MVID，不能沿用首个编译结果。本案当前实际兼容闭包2681，不当整支df/生产SDK已验证。可接管的状态决策、骨皮清单、两片连续录屏及还原边界：`小额随机转盘_开发_20261124/实机验收录屏_R17终版_20261126/_单礼包决策与接管.md`。


### HeroSkinChroma 原生控件与候选 Prefab 保护（2026-11-27）

- 自绘MaskableGraphic须显式RequireComponent(CanvasRenderer)，动态节点继承父UI层。缺Renderer时RectMask2D.PerformClipping会抛异常并中断整张Canvas重建，文本/数据存在仍可能整页只见模糊背景，不能当热更DLL问题。
- 原生Builder必须先加载候选分支原Prefab，不在共享旧Prefab上加节点后覆盖候选。本案曾漏带已有UIBtnObtainHero；修后核所有非stripped对象保留、既有路径原生可Find，stripped引用别名被Unity重分配不等于删实体。
- VerticalLayoutGroup会重写新增文本锚点/尺寸。绝对定位的提示须先LayoutElement.ignoreLayout=true再设anchors；本案旧值width=-100/mesh0，修后width920且实际绘出。Text.text/active不是渲染成功判据。
- 按钮先找真实带Sprite的bg：BtnGet根TFWImage无sprite，给根着色不改变蓝底。配色系列用Prefab内序列化的现役CommonNew橙金图，退出系列还原原sprite/color；锁图同样做原生Prefab依赖，别依赖未PathLoaded动态路径。
- 原生字体仍用LegacyRuntime/fileID10102；脚本meta GUID严格32位。HybridCLR对AOT泛型Contains方法组可拒绝，使用lambda包装，不跳过ILPP。源、ScriptAssemblies及实际域MVID共同核准，不用工具入口exit0替代。
- 无原皮QA只发染色道具，原生UnlockSkin会自动穿戴；若要拍使用按钮，走真实ChangeDress切回英雄默认SkinID，不能补发原皮或篡改拥有缓存。业务Ack包在EntityMessageNtf内，观察解包后仍调用原handler，不能把它当网络顶层消息注册。
- QA清场先走QuarantineGameManager.OnGameFinished及UIQuarantineDialog.Dismiss(true)的现役退出链。不要逐帧FindObjectsOfType扫描场景；本次仅改测试回调就从约8fps恢复约24fps采集。过程记录与真实采集帧率保留，输出30fps不等于采集30fps。
- 窄叠加摘要须把本案两Hero表与16语payload共18项一起核对，只替换相关键、保留其余基线摘要。恢复分别核源/24在途/逻辑索引/偏好回读、原生MVID/协议MD5、原三服exe参数cwd与时间偏移；交回后不再调桥。
- 本地混合基线的旁路错误要原样分账，不屏蔽后宣称全局0错。本案核心配色流程通过，仍保留两个无关状态Ack缺处理器及3条旧Heart Touch绑定错误；生产一致版本须另复验。
- 案例唯一入口：产出-数值设计/X3_12月圣诞节/英雄换装_配色UI优化_20261125/实机验收录屏_皮肤内切配色_20261126/README.md（含模块决策、换皮清单、连续实机、对账和还原回执）。


### 皮肤配色R2：区分绝对悬浮胶囊和正式内容行（2026-11-27）

- 来源胶囊挂SkinInfo顶右时必须先设LayoutElement.ignoreLayout=true，否则VerticalLayoutGroup会把370×40拖成856宽、塞入属性行下方；实机用屏幕边界核胶囊底到SkinInfo顶≥8px。该规则限绝对悬浮件，别推广到所有新文本。
- 买前预览的配色说明是Sp_Effect正式内容行，应保留参与动态布局，让原生金线框随内容展高；对比栏每次从缓存基准位置避让，原色/染色往返不累计偏移。本例实测间距30/56px，计数底部12px。
- R2原生框增加RailFrame/CompareFrame父层，Poco录屏路径随当前树更新。img_cm_biaoti的border=0只提示实看端盖，本例156×42目检正常而保留，不能推成全局禁用该图。
- 最新案例：产出-数值设计/X3_12月圣诞节/英雄换装_配色UI优化_20261125/实机验收录屏_皮肤内切配色_20261127_R2原生化/README.md。本案11:25健康2680还原许可仅属这轮用户授权，不替代其它任务的MVID门禁。
