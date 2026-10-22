# 新纪念卡预览界面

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
