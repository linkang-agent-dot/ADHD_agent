# 新纪念卡预览界面

## 产物状态（接手先看这块）

| 文件 | 状态 | 说明 |
|---|---|---|
| `memorial-card-preview-flow-final.html` | **CURRENT · 待过稿** | 版本二 逐级流程版（2026-09-21），源=`index-flow.html`，构建=`build-flow-final.py` |
| `memorial-card-preview-final.html` | FINAL（已落 prefab） | 版本一 满级摘要简化版，已实装为 `UIMemorialCardPreview.prefab`，源=`index.html`，构建=`build-final.ps1` |
| `entry-concept*/`、`card-entry-icon-exact.html` | 过程稿 | 活动棋盘入口陈列台概念图；抽象卡册 ICON 方案已否决 |
| `preview-*.png` | 验收图 | 文件名含 `flow` 的属版本二，其余属版本一 |

☠ 版本二**不要拿去改详情升级页** `UIMemorialCard.prefab`——那边 2026-08-10 已定案删逐级横轨，原因见 `../_决策记录_纪念卡升级反馈.md`。


## 定位

面向玩家的纪念卡满级价值预览页。首屏固定展示最高级动态卡面，只展示属性、战力和“动态卡面 / 私密卡面”两项满级解锁内容；不是升级操作页，也不展示逐级过程。

## 入口包装

> 本目录只负责设计定稿与视觉资源。Prefab / Unity 实现由独立开发任务承接，不在本任务内修改。

- 入口放在活动棋盘中央上方展示位（转盘上方、建筑环内部），不占底栏页签，也不做裸 ICON 悬浮。
- 展示台视觉体量按首轮概念图约 `70%`：完整落在中央安全区内，不压左右建筑，不碰下方转盘吊环。
- 入口拆为两层：通用陈列底座 `StandBase` + 每套皮肤配置的真实卡面缩略图 `ConfigCardPreview`。
- 通用底座只承载点击热区、文字、红点挂点和装配关系；底座图本身无文字、无卡片、无常亮光效。
- “纪念卡”使用独立 `TFWText`；未查看时显示 `RedDot`；选中/可领取反馈由独立 `SelectFx` 控制。
- 点击整个陈列台打开本预览页；预览页自身不重复展示入口 ICON，只保留返回与规则。
- 每套皮肤直接替换真实卡面缩略图、卡面视频、poster、名称、属性和权益；底座结构复用。抽象卡册 ICON 方案已否决，因为只能表达“收藏/卡册”，无法一眼识别当前纪念卡。

## 真实口径

- 等级：6 级。
- 需求曲线：`1 / 3 / 6 / 12 / 20 / 20`，累计 62 张。
- 属性：猎人攻击累计 `+7.5% / +15% / +22.5% / +30% / +37.5% / +45%`。
- 战力：累计 `+3,000 / +6,000 / +9,000 / +12,000 / +15,000 / +18,000`。
- 权益：卡面获取 → 回忆① → 互动视频 → 回忆② → 私密卡面套装 → 动态终态＋满级回忆。

## 资源

- `assets/card_lv6_dynamic.mp4`：柳柳高级金卡第二卡面动态 FINAL，3 秒无缝循环。
- `assets/card_lv6_poster.png`：同卡面静态 FINAL，作为视频 poster 与静态预览。

## Unity 映射

- `MemorialCardPreviewRoot`
  - `TopBar`
  - `CardShowcase/DynamicCardPreview`
  - `CardShowcase/MaxLevelSummary/MaxLevelBenefits`：属性、战力、动态卡面、私密卡面四个 Cell

活动主界面入口设计分层（供开发参考，不在本任务落 Prefab）：

- `BoardRoot/MemorialCardStand`（`Button`，锚在棋盘中上展示位）
  - `StandBase`（`TFWImage`，通用透明底资源）
  - `ConfigCardPreview`（`TFWImage`，按皮肤配置真实竖卡缩略图）
  - `TxtLabel`（`TFWText`，纪念卡）
  - `RedDot`（`GameObject`，有新卡面/未查看内容时显示）
  - `SelectFx`（`GameObject`，聚光/选中反馈，默认关闭）

HTML 中全部信息节点独立，不把文字、属性或权益烤入卡面图。

动态卡面在 Unity 中使用 `RawImage + VideoPlayer`，静态 poster 作为首帧与低端机降级图。最终单文件为 `memorial-card-preview-final.html`，通过 `build-final.ps1` 从开发源生成。

## 最终验收

- 已移除六级轨道、逐级属性列表、六项权益列表，避免与满级摘要重复。
- 横屏浏览器验收：`preview-simplified-1224x900.png`。
- 竖屏 1080×1920 验收：`preview-simplified-1080x1920.png`。
- 最终单文件内嵌 1 个 MP4 与 1 个 poster，本地媒体引用为 0。

---

## 版本二：逐级流程版（2026-09-21，CURRENT 待过稿）

> 用户口径：界面对象就是这个活动内预览页，**数值口径不换**，要把这套**通用系统**优化成
> 「像流程图一样逐级递进、能滑动，同时最终等级始终看得见」。参考形态 = 竞品「基地直升」
> 的横向档位轨（面板逐级排开 + 底部一条可拖的进度轨）。

- 产物：`index-flow.html`（开发源）→ `build-flow-final.py` → `memorial-card-preview-flow-final.html`（自包含单文件，1.1MB）
- 验收截图：`preview-flow-开局定位下一级_1080x1920.png`、`preview-flow-滑到满级_1080x1920.png`（隔离目录渲染，本机路径残留 0）

### 与版本一（满级摘要简化版）的取舍

| | 版本一 简化版 | 版本二 逐级流程版 |
|---|---|---|
| 首屏 | 只有满级终态 | 满级终态**固定不动**（顶部 28.6%），下面才是流程 |
| 逐级信息 | 已删（与满级摘要重复） | 回来了，但**每级一张独立面板**，不是一行行列表 |
| 滑动 | 无 | 横向 scroll-snap，节点居中吸附 |
| 最终等级 | 就是首屏 | 首屏 + 流程末节点（金色终点态）双处 |

版本一删逐级轨是因为「六级轨道 + 逐级属性列表 + 六项权益列表」三块信息互相重复；这版把三块
合成**一个节点面板**（卡面槽 + 解锁内容 + 属性/战力 + 需卡），重复消失，所以逐级信息可以回来。

### 通用系统怎么体现

`index-flow.html` 里只有一个 `CARD_CONFIG`，换卡/换节日只改它：

- `levels` 数组长度 = 等级数 —— **T1 普通卡 4 级 / T2 高级卡 6 级同一套模板**，节点、箭头、
  底部轨道站点、累计需卡都按它自动生成，不用改结构。
- 每级 `{need, attr, power, type, title, desc, artKey}`；`type` = `face/memory/dynamic`，
  决定角标文字与占位图标。
- `currentLevel / ownedCards` 决定每个节点是 已达成 / 下一级 / 未解锁（锁罩 + 「升至 LV.x 解锁」），
  以及底部轨道亮到哪一站；打开页面时自动定位到**当前等级的下一级**。
- 位图统一走顶部隐藏资源池 `<img id="art_xxx">`，配置里只填 key。原因见 `build-flow-final.py` 文件头。

### Unity 映射（供 prefab 增量改造）

现役 `UIMemorialCardPreview.prefab` 的 `TopBar / DynamicCardPreview / MaxLevelSummary` 保留不动，新增：

- `LevelFlow`（`RectTransform`）
  - `LevelFlowScrollRect`（`ScrollRect`，Horizontal，Inertia + Snap）
    - `LevelFlowContent`（`HorizontalLayoutGroup`）：`LevelNodeItem` × N（**一个模板预制体按等级数实例化**）+ 箭头
      - `NodeHead`(`TxtNodeLevel`/`TxtNodeState`) · `NodeBody`(`NodeArt` + `NodeUnlock`) · `NodeStats`(`StatAttribute`/`StatPower`) · `NodeCost`
- `LevelProgressRail`：`RailTrack`(`Slider`) + `RailFill` + `RailHandle` + `RailStopN`(`Button`) + `TxtRailCurrent`

滑动与轨道双向联动（拖轨道 = 滚列表，滚列表 = 亮轨道），Unity 侧用 Slider.onValueChanged ↔ ScrollRect.horizontalNormalizedPosition 互推即可。

### 节点卡面槽的图从哪来（2026-09-21 已全部换成真图，零新美术）

六个槽位全部取自工程现有资源 `client/Assets/Resources/MemorialCardUpgrade/Liuliu/`，
用 2:3 裁切成 300×450 放在 `assets/flow/`：

| 节点 | 槽位图 | 源文件 | 裁切 |
|---|---|---|---|
| LV1 获取卡面 | `art_face1.jpg` | `liuliu_t2_face1.png` (680×1024) | 居中，几乎无裁 |
| LV2 专属回忆① | `art_memory1.jpg` | `liuliu_t2_memory_1.png` (576×1024) | **底对齐**，保住画面下方的牵手 |
| LV3 第二卡面 | `art_face2.jpg` | `liuliu_t2_face2.png` | 居中 |
| LV4 专属回忆② | `art_memory2.jpg` | `liuliu_t2_memory_2.png` | **底对齐**，保住递戒指的手 |
| LV5 动态卡面① | `art_face1.jpg` | 同 LV1（动态首帧=第一卡面） | + 「▶ 动态」角标 |
| LV6 动态卡面②·终态 | `art_face2.jpg` | 同 LV3（动态首帧=第二卡面） | + 「▶ 动态」角标 |

动态两级刻意复用对应静态卡面首帧 —— 这就是实装形态（静态首帧 + 3 秒循环视频），不是缺图占位；
靠左上角「▶ 动态」角标与静态级区分。回忆 CG 是竖构图，**换别的卡时注意 anchor**：主体在下半部就传 `bottom`，
否则 cover 会把手/道具裁掉（切图逻辑在 README 同目录的切图片段，重切直接改 `crop23(..., anchor=)`）。

### 待确认

- 「本级 +7.5% / +3,000」的增量口径按等差算；若后续等级曲线改成非等差，`CARD_CONFIG` 里照填累计值即可，增量自动算。
