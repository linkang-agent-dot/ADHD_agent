# 契约：锚定与嵌入让位

**先例**：`UIRecharge` 顶层实证。

## 全屏窗骨架

- Root 全 stretch
- Top 栏水平 stretch + 锚顶（h = 112）
- Pages 全 stretch
- BgDown + TabScroll 锚底（h = 140 / 200）

⚠️ **本行旧版写「全库无 `Screen.safeArea` 处理（grep 零命中）—— 刘海靠设计留白」，是错的**（2026-08-27 修正）：实际有 **4 处**命中，全在 `client/Assets/GameBootLogic/Install/UI/SafeArea/` 下 —— `UISafeArea.cs` 里的 `var safeArea = Screen.safeArea`、`UISafeAreaMask.cs` 里 `IsNeedBottomMask` / `IsNeedTopMask` 的 `Screen.safeArea.yMin/yMax` 判据（复核：`git grep -n "Screen.safeArea" -- '*.cs'`）。

**当前契约是组件化的安全区收缩，不是「靠设计留白」** —— 详见 [`precedent-safearea.md`](precedent-safearea.md)。旧说法与那份文档直接矛盾，以 `precedent-safearea.md` 为准。

## 商城内嵌页让位

- 顶 inset **112**（资源栏）—— ✅ 2026-08-27 实测：`UIRecharge.prefab` 的 `Top` 锚顶横向拉伸、`m_SizeDelta.y = 112`
- 底 inset **212**（页签栏 200 + 12）—— ⚠️ **构成已验证、应用实例未找到**：`TabScroll` 锚底、`m_SizeDelta.y = 200` 属实（另 `BgDown` 为 140），但那 `+12` 与下面的公式**本会话未能在任何嵌入页 prefab 上复核到** —— 查过的 `UIWeekSpecialPack` / `UICombinationPack`，其 `Root`/`Bg` 都是全拉伸 `sizeDelta=(0,0)`，没有按公式内缩。**用这两个数前先在你的目标先例上实测一次**，别直接套

## 取舍

- **有贴边元素的区块**用水平 stretch（banner 贴右上 / 标题贴左缘）
- **绝对坐标设计的区块**（进度条刻度）用定宽居中锚顶 —— 拉伸会破坏对位

## 贴边文本／图标：anchor 与 pivot 必须同边

anchor 压到某条边后，**pivot 仍是默认 (0.5,0.5) 会让半个 rect 溢出该边被裁**。`anchoredPosition` 量的是 pivot 到 anchor 的距离：pivot 居中时 `x=44` 表示 *中心* 距边 44，宽 340 的文本框左边缘落到 -126（屏外）。

| 位置 | anchorMin/Max | pivot | anchoredPosition 语义 |
|---|---|---|---|
| 左上·左对齐 | (0,1) | **(0,0.5)** | x = 左边缘距屏左；y = 中心距屏顶（负）|
| 右上·右对齐 | (1,1) | **(1,0.5)** | x = 右边缘距屏右（负）|
| 左下 | (0,0) | **(0,0.5)** | y = 中心距屏底（正）|
| 右下 | (1,0) | **(1,0.5)** | — |

实证：`UIWonderGoddessGallery` 首版四处贴边文本（TxtLit / TxtAwaken / TxtBarTitle / TxtBarValue）均用 pivot(0.5,0.5)，无头渲染后「已点亮 2」「联盟」「觉醒值进度」「/ 33」各被裁掉半截；pivot 改同边后一次通过。

**配套**：右对齐文本框**宽度须贴合文案**（`"联盟觉醒值 N"` ≈ 7 字 × 30 → 226）。框过宽时右对齐会在框内左侧留大片空白，锚到"框左边缘"的同组图标被推离文字上百像素。

## 换算公式

**前提**：X3 全局参考分辨率 `1080×1920` —— [`WndMgr.cs`](../../../../Assets/TFWCore/Script/UIBase/WndMgr.cs) 里 `scaler.referenceResolution = new Vector2(1080, 1920)`，全项目新造 UI 脚手架的 `CANVAS_SIZE` 均照此值（复核：`grep -n referenceResolution client/Assets/TFWCore/Script/UIBase/WndMgr.cs`）。故半屏高 = 1920 / 2 = 960。

- center 锚 → 锚顶：`y' = y - 960`
- center 锚 → 垂直 stretch：
  - `sizeDelta.y = -(顶inset + 底inset)`
  - `pos.y = (底inset - 顶inset) / 2`

参考分辨率下几何逐像素不变。
