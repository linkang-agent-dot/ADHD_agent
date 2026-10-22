# X3 9 月英雄品质提升：三界面元素与 Demo 装配说明

> 唯一目标：把已确认的三套界面拆成可独立替换、可点击验证的 UI 层，不重新设计原界面公共骨架。

## 元素确认闸门（拆图后、拼 Demo 前）

拆出的 PNG 不能直接进入 HTML。每个元素必须先完成一次“组件定义确认”，至少固定以下信息：

1. 所属界面与正式组件名。
2. 交互职责，以及明确不承担的职责。
3. 普通 / 选中 / 锁定 / 已解锁等状态。
4. 原生像素、设计展示尺寸与允许缩放范围；禁止用 CSS 强拉低像素图补尺寸。
5. 是否已经烤在基底图中；已烤死时只叠透明热区，不重复叠视觉图。
6. 最终装配资源；误拆、参考裁片一律标为 `REFERENCE / 不装配`。
7. 单个 UI 切图是不可再拆的原子资源：HTML 禁止在按钮、ICON、徽章内部覆盖文案、边框、底色或小图标。原图的小瑕疵可接受；缺状态时生成一张新的完整 UI 图，不在前端拼零件。
8. 完整 PNG 带透明留白时，点击热区必须按“原图目标像素坐标 → `object-fit: contain` 实际缩放与居中偏移 → 页面坐标”换算；禁止直接按外层容器百分比目测。

确认状态只使用：`待定义` → `待确认` → `已确认` → `已装配`。任何元素未到“已确认”，不得进入正式 Demo。

## 1. 抽奖界面

### 基底保留

- 原马戏福箱场景、顶部货币、排行榜奖励、福箱、奖励轨道、底部导航。
- 原抽奖操作只保留一个主按钮热区。

### 独立元素层

| 元素 ID | 用途 | 状态 |
|---|---|---|
| `video_preview_control` | 抽奖展示位唯一形态切换按钮；整张原图直接使用，HTML 不覆盖内部文案 | 原图状态；已确认 |
| `gacha_form_switch_legend` | 英雄主页式分段钮的误拆参考，不属于抽奖页 | `REFERENCE / 不装配` |
| `gacha_form_switch_supreme` | 英雄主页式分段钮的误拆参考，不属于抽奖页 | `REFERENCE / 不装配` |
| `supreme_set_entry` | 打开公共至尊套装弹窗 | `n/3` |
| `obtain_condition_panel` | 展示排行榜与抽奖来源 | 只读 |
| `draw_button` | 原抽奖主操作 | 可点击 |
| `supreme_set_popup` | 三组件、来源、状态、总进度；完整 UI 图整体使用，内部不以 DOM 重画 | 公共弹窗；已确认 |

## 2. 英雄主页

### 基底保留

- 英雄资讯原界面、人物展示、属性面板、左右公共入口、底部导航。

### 独立元素层

| 元素 ID | 用途 | 状态 |
|---|---|---|
| `form_switch_legend` | 切回传说展示 | 普通 / 选中 |
| `form_switch_supreme` | 切到至尊首帧预览 | 普通 / 选中 |
| `supreme_set_round_entry` | 查看至尊套装缺项 | `n/3` |
| `exclusive_interaction_round_entry` | 进入专属互动首界面 | 锁 / 解锁 |
| `supreme_set_popup` | 与抽奖页完全共用 | 公共弹窗 |
| `component_skin` | 高级皮肤组件 | 未获得 / 已获得 |
| `component_avatar_frame` | 主题头像框组件 | 未获得 / 已获得 |
| `component_title` | 至尊头衔组件 | 未获得 / 已获得 |

## 3. 专属互动

### 基底保留

- 女仆俱乐部首界面、人物、心动游戏入口、公共导航。
- 不新增第二层菜单页；三个互动入口直接放在心动游戏旁。

### 独立元素层

| 元素 ID | 用途 | 状态 |
|---|---|---|
| `UI-10_专属互动_首界面三入口_v3` | 共饮 / 耳语 / 亲昵三入口完整首界面 | 完整 UI 图；已确认 |
| `UI-11_耳语选中未解锁_互动信物0of1_v1` | 耳语选中后的完整锁态界面 | 完整 UI 图；已确认 |
| `UI-12_亲昵选中未解锁_互动信物0of1_v1` | 亲昵选中后的完整锁态界面 | 完整 UI 图；已确认 |
| `interaction_common_purple/gold/iridescent` | 单独 ICON 拆图仅用于资产核对，不再在 HTML 内拼成完整界面 | `REFERENCE / 不装配` |
| `selected_glow_gold` | 耳语选中反馈 | 选中时显示 |
| `selected_glow_iridescent` | 亲昵选中反馈 | 选中时显示 |
| `locked_overlay_panel` | 当前互动未解锁说明 | 锁态显示 |
| `lock_badge` | 锁定状态层 | 独立覆盖 |
| `unlock_item_icon` | 互动信物 | 道具图标 |
| `item_progress_row` | 道具需求 | `0/1` 等动态值 |
| `get_item_button` | 道具不足时跳获取 | 可点击 |
| `unlock_button` | 道具足够时消耗并解锁 | 可点击 |

## Demo 装配规则

1. 三个页签各自维护一个 `screen`，不可把专属互动再拆成第二菜单页。
2. 基底图只承担人物、场景和公共导航；所有新增功能元素使用独立 PNG 元素层。
3. 抽奖形态仅两档：传说 / 至尊；界面不出现 `$19.99` 或第三档。
4. 抽奖主操作仅一个按钮；至尊待机替换原 500 美元展示位。
5. 抽奖页与英雄主页共用同一套 `supreme_set_popup` DOM 和状态数据。
6. 专属互动复用同一抽象 glyph，仅品质边框变为紫 / 金 / 彩。
7. 耳语、亲昵未解锁时，点击入口后留在首界面，显示中央锁态与 `互动信物 0/1`；有道具后按钮切换为“消耗 1 个解锁”。
8. Demo 最终交付为单文件 HTML，所有图片使用 `data:image/...;base64` 内嵌。

## 公共件与目录边界

- `01_抽奖界面/supreme_set_popup_final.png` 是公共至尊套装弹窗的唯一完整视觉资产；抽奖页与英雄主页共用同一弹窗实例，只允许在关闭位置叠透明热区，不再用 DOM 重画内部卡片、锁态、进度条或按钮。
- 英雄主页的至尊套装、专属互动圆形入口已经画入 `UI-04/UI-05` 完整基底，HTML 只保留透明点击热区，不再叠第二份 ICON。
- 专属互动使用 `UI-10/UI-11/UI-12` 三张完整界面按状态切换；三枚互动入口和中央锁态内部只保留透明热区，不再组合独立 ICON、锁、文案、道具行或按钮切图。
- `01_抽奖界面/skin_tab_legend_final.png`、`skin_tab_supreme_final.png` 是首轮从效果图误识别出的圆形入口裁片，标记为 `REFERENCE / 不装配`。
- `01_抽奖界面/gacha_form_switch_*` 是英雄主页式分段钮的误拆参考，标记为 `REFERENCE / 不装配`；抽奖页正式切换件只使用原 UI 的 `video_preview_control_nobg_trimmed.png`。
- `02_英雄主页/supreme_set_popup_final.png` 仅保留为拆图核对样本，标记为 `REFERENCE / 不重复装配`。
- 抽奖页的传说/至尊切换视觉与英雄主页同族，但资源分别落在各自目录；Demo 不跨目录引用功能元素。

## 配置与文本映射

| UI 元素 | 读取配置 / 状态 | Text Key |
|---|---|---|
| 抽奖传说/至尊切换 | `SupremeSkinShow.tier`、`name_key` | `TXT_Supreme_Form_Legend` / `TXT_Supreme_Form_Supreme` |
| 至尊套装入口与总进度 | `SupremeSet.complete_rule`、服务端组件拥有态 | `TXT_Supreme_Set_Progress` |
| 三组件名称与来源 | `SupremeSetComponent.item_id`、`source_type` | `TXT_Supreme_Component_*` / `TXT_Supreme_Source_*` |
| 三档互动名称 | `SupremeInteractionLayer.name_key` | `TXT_Supreme_Interaction_Name1/2/3` |
| 互动锁态 | `unlock_item_id`、`unlock_item_count`、拥有态 | `TXT_Supreme_Interaction_LockedTitle` |
| 信物进度 | 背包数量 / `unlock_item_count` | `TXT_Supreme_Interaction_ItemProgress` |
| 获取 / 解锁按钮 | 是否满足信物数量 | `TXT_Supreme_Interaction_GetItem` / `TXT_Supreme_Interaction_UnlockCost` |
