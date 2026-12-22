# 柳柳纪念卡｜升级解锁反馈 UI/UX 美化执行单

> 给接手 agent：你的目标不是继续在截图上“挪几个像素”，而是把当前临时拼装的升级解锁反馈，收成一套符合 **X3 视觉语言、多语言适配和运行时交互标准** 的正式界面。

## 1. 本单范围与成功标准

只处理纪念卡升级后出现的“新内容解锁”大反馈层，覆盖以下五种解锁内容：

1. 专属回忆 I
2. 专属回忆 II
3. 第二卡面
4. 第一卡面动态版
5. 第二卡面动态版

完成时必须同时满足：

- 使用 X3 项目内已有的正式 UI 组件/资源，不得再引用 X2 按钮或凭印象自造视觉语言。
- 所有玩家可见文字走 `Text_MemorialCard_Unlock_*` 本地化 Key，无硬编码中文或英文。
- 中文清晰可读；英文、德文、俄文等长语言不出框、不遮挡、不缩成小字。
- 弹窗底部说明区与双按钮完整位于反馈层安全区域，不与底层纪念卡操作栏视觉重叠。
- 主按钮、次按钮一眼可分；“暂不查看”不会比“查看回忆/卡面/动态”更抢眼。
- 1080×1920 运行态下，从真实升级流程触发并截图验收；不能只调用测试展示函数证明。

## 2. 用户已确认的问题

原始截图暴露四类问题：

- `LEVEL UP · NEW CONTENT`、`解锁 · 专属回忆 1` 等像开发占位文案，正式感不足。
- 说明文字过小，且固定字号没有长语言适配。
- 说明条与双按钮整体过低，压到下层纪念卡界面的按钮区域。
- 双按钮使用了错误项目的视觉资产；用户明确指出“这套是 X2 的，不是 X3 的”。

不要把问题缩减成单纯的坐标调整。

## 3. 当前实现与文件入口

客户端主文件：

`C:\x3-project\client\Assets\Scripts\UI\Date\UIMemorialCard.ContentUnlockFeedback.cs`

当前反馈层不是 prefab，而是 `EnsureContentUnlockFeedback()` 在运行时通过 `MakeFeedbackImage / MakeFeedbackText / MakeFeedbackButton` 拼装。由此带来：

- 组件样式容易跨项目误用；
- 所有坐标和字号写死；
- 本地化依赖赋值时把 Key 交给 `TFWText` 解析；
- 缺少正式 prefab 的 Safe Area、布局组件和多语言边界约束。

接手后先判断两种落地方式：

### 推荐：正式 prefab 化

新建纪念卡解锁反馈 prefab，复用 X3 现成按钮 prefab/组件，并让代码只负责填内容、绑点击和切换状态。这是可维护性最好的最终方案。

### 可接受：保留运行时拼装，但完全按 X3 组件参数重构

若时间不允许 prefab 化，至少做到：资源来源正确、文本 Key 化、BestFit 有下限、不同语言实测、布局不依赖中文长度。

禁止继续沿用“先拼一个看起来差不多的按钮，再靠截图微调”的方式。

## 4. X3 视觉组件参考

优先检查并复用以下 X3 现有实现：

- 纪念卡获得确认界面：
  `Assets/Res/UI/Prefab/MemorialCard/UIMemorialCardNew.prefab`
- X3 通用双按钮弹窗：
  `Assets/Res/UI/Prefab/Map/UIConfirmPopup.prefab`
- 通用按钮逻辑：
  `Assets/Scripts/UI/Common/Box/UIConfirmPopup.cs`
  `UICommonButtonUnit`
- 纪念卡主界面：
  `Assets/Res/UI/Prefab/MemorialCard/UIMemorialCard.prefab`

当前 WIP 已将按钮图临时换为：

- 次按钮：`Assets/Res/UI/Spirits/CommonNew/img_cm_anniu3_orange.png`
- 主按钮：`Assets/Res/UI/Spirits/CommonNew/img_cm_anniu3_geen.png`

这两个是 X3 `CommonNew` 资产，可以作为最低限度修正，但不要直接视为最终选型。请对照 `UIMemorialCardNew.prefab`、`UIConfirmPopup.prefab` 的实际层级、字体描边、点击反馈和尺寸后再决定。若已有合适的嵌套按钮 prefab，优先整体复用，不只抽一张 png。

## 5. 文案与本地化

配置 worktree：

`C:\X3\gdconfig-liuliu-final`

当前分支：

`feature/liuliu-memorial-final`

涉及文件：

- `tsv/i18n/LocalLanguage__配置.tsv`
- `tsv/i18n/Text__Text.tsv`

当前 WIP 已新增 18 个 Key：

- `Text_MemorialCard_Unlock_Header`
- `Text_MemorialCard_Unlock_Memory1Title`
- `Text_MemorialCard_Unlock_Memory2Title`
- `Text_MemorialCard_Unlock_SecondFaceTitle`
- `Text_MemorialCard_Unlock_DynamicTitle`
- `Text_MemorialCard_Unlock_Dynamic1Title`
- `Text_MemorialCard_Unlock_Dynamic2Title`
- `Text_MemorialCard_Unlock_MemoryAdded`
- `Text_MemorialCard_Unlock_ContentAdded`
- `Text_MemorialCard_Unlock_MemoryFallback`
- `Text_MemorialCard_Unlock_SecondFaceHook`
- `Text_MemorialCard_Unlock_DynamicHook`
- `Text_MemorialCard_Unlock_Dynamic1Hook`
- `Text_MemorialCard_Unlock_Dynamic2Hook`
- `Text_MemorialCard_Unlock_Later`
- `Text_MemorialCard_Unlock_ViewMemory`
- `Text_MemorialCard_Unlock_ViewFace`
- `Text_MemorialCard_Unlock_ViewDynamic`

简中文案当前口径：

| 位置 | 文案 |
|---|---|
| 顶部眉题 | 解锁新内容 |
| 回忆一标题 | 解锁专属回忆 · 第一幕 |
| 回忆二标题 | 解锁专属回忆 · 第二幕 |
| 回忆标签 | 新的专属回忆已收录 |
| 次按钮 | 暂不查看 |
| 回忆主按钮 | 查看回忆 |
| 卡面主按钮 | 查看卡面 |
| 动态主按钮 | 查看动态 |

`Text__Text.tsv` 已填 16 个外语列的 WIP 翻译，但尚未完成正式 i18n 审计和运行时多语言截图。接手 agent 必须：

1. 先读 `x3-translation-automatic` skill；
2. 核查用词是否与既有 `Text_MemorialCard_Content_*` 一致；
3. 对本次改动运行 `i18n_leak_audit.py --tsv <本worktree的Text__Text.tsv> --changed`；
4. 生成并同步客户端 i18n bytes 后再验 UI，不能只看 TSV。

注意：标题的罗马数字和分隔符在各语言中可能变长；不要用手工插空格来制造字距。

## 6. 布局和适配要求

基准画布：竖屏 1080×1920。

### 信息层级

从上到下必须清楚呈现：

1. 解锁类型眉题
2. 本次解锁标题
3. CG/卡面预览
4. 一句内容说明
5. 次操作 / 主操作

标题和按钮是决策信息；说明只是补充，不能抢过标题，也不能小到失去信息价值。

### 字号与多语言

- 中文运行时可读字号不得低于当前纪念卡界面的主要按钮字号观感。
- 标题、说明和按钮允许 BestFit，但必须设合理最小字号；不允许为了塞下德语把字缩到不可读。
- 单行按钮文本优先；超长语言应先用更宽的安全文本区和合理翻译，再考虑缩放。
- 说明文字允许两行，保持完整语义；不能溢出说明底板。
- 检查中文、英文、德文、俄文、泰文至少五种显示。

### 底部安全区

- 弹窗自己的说明板和按钮必须形成一个完整的视觉组。
- 与底层纪念卡按钮即使隔着遮罩也不能产生“叠在一起”的错觉。
- 不要只把按钮往上挪；预览图、说明板、按钮三者要重新分配纵向空间。
- 关闭/稍后操作需明显但弱于主按钮。

### 交互

- 反馈层必须拦截底层点击。
- 主按钮行为保持当前逻辑：回忆进入对应回忆；第二卡面切换到第二卡面；动态切到对应动态状态。
- 次按钮只关闭反馈层，不应改变当前卡面选择。
- 连续升级时每一级反馈不能互相覆盖或丢失。

## 7. 当前 WIP 改动状态

以下改动已经存在于共享工作区，**不要先回滚，也不要重写整文件**：

### 客户端 WIP

`UIMemorialCard.ContentUnlockFeedback.cs` 当前已做：

- 硬编码文案替换为 `Text_MemorialCard_Unlock_*` Key；
- 说明区由 y=-548 上移到约 y=-476；
- 双按钮由 y=-742 上移到约 y=-630；
- 说明字号从 20/24 提升到 28/30；
- 按钮字号提升到 38；
- 标题/说明/按钮增加 BestFit 最小字号；
- 临时按钮资源切到 X3 `CommonNew` 橙/绿按钮。

该版本已通过 Unity C# 编译（2026-08-12，`hasErrors=false`，87.86s），但 **尚未取得新布局的运行态截图**，因此只能算 WIP，不是验收完成。

### 配置 WIP

上述两个 i18n TSV 各新增 18 行，尚未提交。接手前先运行：

```powershell
git -C C:\x3-project\client status --short
git -C C:\X3\gdconfig-liuliu-final branch --show-current
git -C C:\X3\gdconfig-liuliu-final status --short
```

共享工作区还有用户和其他任务的改动；只处理本单相关文件，禁止回滚其他改动。

## 8. 实机验收路径

DebugUtils HTTP 桥：

`C:\x3-project\.claude\skills\DebugUtils\scripts\client.py`

标准步骤：

```powershell
cd C:\x3-project\client
python ..\.claude\skills\DebugUtils\scripts\client.py ping
python ..\.claude\skills\DebugUtils\scripts\client.py recompile --timeout 300
```

编译或进入 Play Mode 会触发 domain reload，21891 短暂 connection refused 属正常窗口；先轮询 `ping` 恢复再继续，不要立刻判失败或重复触发 reload。

运行态必须走玩家真实流程：

1. 登录本地测试玩家；
2. 将柳柳高级纪念卡 ID `87` 重置为 LV1，并给足升级数量；
3. 从酒馆回忆 → 纪念卡册 → 柳柳卡详情进入；
4. 点击真实“一键升级”；
5. 分别截取回忆 I、第二卡面、回忆 II、动态 I、动态 II 的解锁反馈；
6. 至少切换中/英/德/俄/泰五种语言复查关键状态。

### 8.1 详情页入口按钮多语言自适应（2026-08-12）

- `ContentActions` 不再强制四等分：按当前语言的 `preferredWidth + 64px` 计算期望宽度，在 925px 总宽内按可压缩空间比例收缩，短文本共享剩余宽度；最低宽 150px、最高期望宽 340px，长文本保留 Best Fit / 两行作为兜底。
- “第一卡面”移除代码硬编码，统一使用 `Text_MemorialCard_Content_FirstFace`；`Text__Text.tsv` 已补齐 16 个目标语言，`LocalLanguage__配置.tsv` 已补中文本地映射。
- 英文运行态证据：`运行时验收_20260812/content_actions_en_adaptive.png`。四按钮均在容器内，`Switch to Animated` 自动两行，无截断或相互覆盖。
- 验证：i18n leak audit block=0；Unity recompile `hasErrors=false`。

不要用 `ShowContentUnlockFeedbackForTest(level)` 作为最终证据；它只能用于快速调布局。

### 资产重置说明

- 本次正式柳柳纪念卡只有 ID `87`，对应物品 `180087`、升级组 `1019`。
- 普通附属卡 ID `86` 当前未建卡，不要误操作邻近 ID。
- Editor-only helper `MemorialCardMeta.SetUpgradeTestState(cardId, level, number)` 修改的是 `MemorialCardMeta` 纪念卡本体持有态，不是普通背包道具。
- 用户当前要求是“删除纪念卡本体后重新发”，不要把 `180087` 当作普通道具发送来替代纪念卡持有态。

## 9. 验收清单

### 必须通过

- [ ] 客户端编译 `hasErrors=false`
- [ ] X3 按钮/组件来源有明确证据，不含 X2 资产
- [ ] 玩家可见文案无硬编码
- [ ] i18n leak audit 通过
- [ ] 中文、英文、德文、俄文、泰文不出框
- [ ] 说明文字清晰可读，不靠过小字号塞入
- [ ] 说明板和双按钮不与底层操作栏重叠
- [ ] 主次按钮视觉权重正确
- [ ] 反馈层拦截底层点击
- [ ] 五种解锁内容均由真实升级流程触发成功
- [ ] 点击主按钮后进入/切换到正确内容
- [ ] 关闭后回到纪念卡详情且状态正确

### 交付证据

- 一张中文回忆解锁截图；
- 一张最长语言标题/按钮适配截图；
- 一张第二卡面或动态解锁截图；
- 本次客户端和配置 diff；
- 编译、i18n 审计和运行态检查结果。

## 10. 禁止事项

- 禁止复用 X2 按钮、X2 prefab 或 X2 命名体系。
- 禁止仅凭截图猜组件来源。
- 禁止为了适配把正文或按钮缩成小字。
- 禁止硬编码中文/英文。
- 禁止只在中文下调完就宣告完成。
- 禁止用直接展示测试函数替代真实升级流程验收。
- 禁止回滚共享工作区中的其他改动。
- 禁止把普通道具数量当成纪念卡本体资产数量。

## 11. 相关资料

### 2026-08-12 整图视觉候选（已确认并局部接入）

- 原始候选：`UIUX候选_v1/柳柳纪念卡_解锁反馈_整图效果候选_v1.png`（生成器实返 `941×1672`，仅作视觉参考）。
- 1080×1920 视觉基准：`UIUX候选_v1/柳柳纪念卡_解锁反馈_整图效果候选_v1_1080x1920视觉基准.png`（等比例规范化、不裁切；用于后续坐标讨论，仍非正式切图资源）。
- 目的：只用于确认信息层级、空间比例、按钮位置与通用 X3 深棕金视觉；不是可直接投产的整屏贴图。
- 已锁结构：解锁类别小标题 → 内容主标题 → CG → 收录状态标题 → 剧情正文 → 双按钮；双按钮整体下移并保留底部安全区。
- 用户确认边界：只接入红框标出的“顶部双层标题区”和“下方双层说明区”；通用橙/绿按钮图片与尺寸不改。
- 正式切图：`UIUX候选_v1/切图_FINAL/img_memorial_unlock_header_v1.png`、`img_memorial_unlock_description_v1.png`。两图已去除 AI 烤字，运行时继续由 `TFWText` 承载本地化文本。
- 尺寸规则：说明框保持 `744×280`；CG 不拉伸，外框高 `1010`、内边距 `9`，宽度按当前 Sprite 宽高比动态收缩（范围 `420..744`），避免固定 744 宽产生左右棕色空边。
- 按钮规则：继续使用现役通用橙/绿 `380×126` 图片，仅把中心下移到 `y=-735` 以避让加高后的说明框。
- CG 外框补线：`Outline` 不保证缩框后的底边可见；最终在反馈根节点追加独立 `6px` 金色 `PreviewBottomBorder`，中心 `y=-403`、位于 CG 下沿外侧，宽度随动态框宽同步变化。
- 详情页四入口：用户追加要求整行略上移；`ContentActions` 底部锚点由 `y=170` 调整为 `y=194`，按钮图片、尺寸、间距与状态逻辑不变。升级态与上方控件的静态净间距由约 `35px` 变为约 `11px`，仍不重叠。
- 说明区最终位置：说明框、说明标题、正文和双按钮整体下移 `42px`；CG 下沿与说明框上沿间隔 `12px`，说明框与按钮间隔 `22px`，不再遮住底线。
- 稳定运行图：`运行时验收_20260812/解锁反馈_说明区下移42px_稳定帧.png`；四入口上移证据：`运行时验收_20260812/详情页_四入口上移24px_稳定帧.png`。
- 当前状态：**用户已定稿确认。** 两块素材、CG 外置底边、说明区下移与详情页四入口上移均已接入，编译 `hasErrors=false`；中央 CG、按钮资源和业务行为未换。
- L1 UX 审核：8 pass / 3 warn / 1 block；原始尺寸阻断已通过 1080×1920 视觉基准消除。保留提醒：底部留白需实机复核、长语言需扩展验证、入退场与按钮路径需运行态验证。
- L1 UX 运行态复审：8 pass / 3 warn / 0 block。CG 框已随图缩放、无明显空边且 CG 未拉伸；说明框与按钮约 35px 间距，按钮下缘约 170px 安全区。warn 仅保留通用橙/绿按钮与深棕金面板的风格差异、主次权重有限、长语言极值尚待验证。
- L1 UX 最终间距复审：6 pass / 0 warn / 0 block。外置金线完整可见；CG/说明框 `12px`、说明框/按钮 `22px` 间距成立；按钮底部安全区和两行正文均通过。

- 纪念卡案子唯一入口：同目录 `00_唯一入口.md`
- X3 GUI 控件知识：`C:\ADHD_agent\KB\方法论\活动程序开发\X3客户端GUI知识.md`
- X3 实机验证：`C:\ADHD_agent\KB\方法论\活动程序开发\X3客户端功能实机验证_DebugUtils桥.md`
- 本次错误记录：`C:\ADHD_agent\CodexMemory\errata\open\2026-08-12_155900_纪念卡升级解锁弹窗本地化与底部UI重叠.md`
