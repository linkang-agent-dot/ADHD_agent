# 契约：进度宝箱条

**先例**：`UIActvDailyRank.ClassBoxItem` / `Box1`；`Auto_UIActvDailyRank.ClassBoxItem.cs` 绑定路径实证。

## 结构

Chest 根[透明热区 + `EventTriggerListener`] → 子节点：

- `effectroot`：`Utils.EffectDisplay`
  - DK = `DK_Fx_UIGoods_quality_orange`
  - fill = 1
  - uiParticleScale = 60
  - 默认 inactive
- `box_close`：未领时 active
- `box_open`：已领时 inactive
- `txt_num`：`TFWText` + `BetterOutline`（**BetterOutline 是全局命名空间**）

## 三态刷新（`UIActvDailyRank.ClassBoxItem.cs` 的 `RefreshView()`）

| 节点 | 显示条件 |
|---|---|
| effectroot | finished && !received |
| box_close | !(finished && received) |
| box_open | finished && received |

点击行为：可领 → 领奖；否则 → `UIBubbleTip` 奖励预览。

## 硬坑

- **EffectDisplay 带 `[ExecuteAlways]`**：`AddComponent` 瞬间 `OnEnable` 已自建 `EffectRoot` 子挂点 —— **勿手建**（重复）
- **displayKey 是嵌套私有字段**：写法 `SerializedObject.FindProperty("displayKey.displayKey")` 点路径

## 进度条（TFWSlider）

- 用 `TFWSlider`（**非裸 Slider**）
- codegen 生成 `mTFWSliderXxx` 绑定（先例 `UIActivityCalendarUnit.cs` 里 `mTFWSliderSlider.value = ...` 直赋）
- 三层结构：Background（暗轨）+ Fill Area / Fill
- Fill anchors `(0,0)-(0,1)`；fillRect 绑定
- 无 Handle；interactable = false
