# LoopScrollRect 契约（Content LayoutGroup + UIItemTemplate 复用）

## 契约（照抄，非风格）

X3 弹窗 / 界面里凡是"可滚动横 / 纵列表"（奖励槽、任务列表、排行等），走**同一套契约**：

### Prefab 侧

```
Scroll (LoopHorizontalScrollRect 或 LoopVerticalScrollRect)
├── Viewport (Image + Mask, transparent alpha=0.01)
│   └── Content (RectTransform + LayoutGroup)
│       └── <template>  (SetActive=false, 作模板复用)
```

**关键**：`Content` 节点上必须挂 **`HorizontalLayoutGroup` / `VerticalLayoutGroup` / `GridLayoutGroup`** 三者之一——`LoopScrollRect` 通过 `LoopLayoutAdapter` 读 Content 上的 LayoutGroup 拿 spacing / padding / cell size 决定 item 排布。**缺 LayoutGroup 时 item 全叠在 Content 原点 (0, 0)**。

三种 adapter 定义：[`LoopLayoutAdapter.cs`](../../../../Assets/TFWCore/Script/UIExtensions/LoopScrollRect/Runtime/LoopLayoutAdapter.cs)
- `LoopGridLayoutGroupAdapterBase` (Grid 布局,固定 cellSize)
- `VerticalLayoutGroupAdapterBase` (纵向,child size 由 template 决定)
- `HorizontalLayoutGroupAdapterBase` (横向,同上)

LayoutGroup 参数建议：
- `childControlWidth = childControlHeight = false`（child 尺寸走 template 而非 LayoutGroup 覆盖）
- `childForceExpandWidth = childForceExpandHeight = false`（不强制拉伸）
- `spacing` = 视觉需求（如 15）
- `childAlignment` = 起始对齐（如 `MiddleLeft`）

### Content sizeDelta 与滚动手感

- `Content.sizeDelta = (slotCount * slotWidth + (slotCount - 1) * spacing, slotHeight)`
- **Content 宽 = Viewport 宽 → 一屏装下，无滚动**
- **Content 宽 > Viewport 宽 → 溢出，触发可滑动手感**（如设计稿要求"最后一格露一半"暗示可滑，把 slotCount 计数多算 1-2 让 Content 溢出）

### Item 模板：优先复用 UIItemTemplate.prefab

X3 通用 item 展示 widget（[`UIItemTemplate.cs`](../../../../Assets/Scripts/UI/Warehouse/UIItemTemplate.cs)）已提供 `Refresh` 多重载：
- `Refresh(long id, long amount, long hideAmount = 0)` — item id + 数量
- `Refresh(int rewardID)` — reward id
- `Refresh(EndowItemData data)` — endow 结构
- `Refresh<T>(T idVal)` — 泛型 IIDVal

Builder 里 `PrefabUtility.InstantiatePrefab("Assets/Res/UI/Prefab/Public/UIItemTemplate.prefab")` 到 Content 里作模板 → SetActive(false) → 运行时 `mLoopScroll.Create<UIItemTemplate>(mGoUIItemTemplate, ProvideData, WidgetContainer)` 复用。

**避免手搓 RewardItem inner class**（除非奖励槽有 UIItemTemplate 不覆盖的特殊 UI 需求，如"已领取"遮罩、序号标签、动画特效）。

### 业务侧调用

```csharp
protected override void OnLoad()
{
    OnAutoLoad();
    mLoopScrollRewards.Create<UIItemTemplate>(mGoUIItemTemplateReward, ProvideRewardData, WidgetContainer);
}

private void RefreshView(bool refill = false)
{
    mLoopScrollRewards.totalCount = rewards.Count;
    mLoopScrollRewards.RefreshCells(refill);
}

private void ProvideRewardData(UIItemTemplate model, int index)
{
    if ((uint)index >= (uint)rewards.Count) { return; }
    var (itemId, count) = rewards[index];
    model.Refresh(itemId, count);
}
```

## 先例（≥10 支持）

grep `LoopHorizontalScrollRect|LoopVerticalScrollRect|Create<UIItemTemplate>` 在 `client/Assets/Scripts/UI/Actv/` 命中 10+ 文件，代表性先例：

- [`ActvTaskTemplate.cs`](../../../../Assets/Scripts/UI/Actv/ActvTaskTemplate.cs) 的 `OnLoad` — LoopHorizontalScrollRect + Create<UIItemTemplate> + ProvideData 全流程
- [`UIActvDiamondRebate.cs`](../../../../Assets/Scripts/UI/Actv/UIActvDiamondRebate.cs) — LoopVerticalScrollRect + 自定义 GotoItem widget
- [`UIActvBattlePassScore.cs`](../../../../Assets/Scripts/UI/Actv/UIActvBattlePassScore.cs)
- [`UIActvBuildup.cs`](../../../../Assets/Scripts/UI/Actv/UIActvBuildup.cs)

## 无头造 prefab 时的写法

```csharp
using UnityEngine.UI;      // LoopHorizontalScrollRect / HorizontalLayoutGroup / ScrollRectExtend

private static void BuildRewardScroll(RectTransform parent, float slotWidth, float slotHeight, float spacing, int slotCountForContentSize)
{
    var scroll = CreateChild(parent, "Scroll", stretch: false);
    // ... anchor/offset 设 Scroll 尺寸

    var scrollRect = scroll.gameObject.AddComponent<LoopHorizontalScrollRect>();
    scrollRect.horizontal = true;
    scrollRect.vertical = false;
    scrollRect.movementType = ScrollRectExtend.MovementType.Clamped;  // 注意: ScrollRectExtend 不是 ScrollRect

    var viewport = CreateChild(scroll, "Viewport", stretch: true);
    var viewportImg = viewport.gameObject.AddComponent<Image>();
    viewportImg.color = new Color(1f, 1f, 1f, 0.01f);
    viewport.gameObject.AddComponent<Mask>().showMaskGraphic = false;
    scrollRect.viewport = viewport;

    var content = CreateChild(viewport, "Content", stretch: false);
    content.anchorMin = content.anchorMax = new Vector2(0f, 0.5f);
    content.pivot = new Vector2(0f, 0.5f);
    content.sizeDelta = new Vector2(slotCountForContentSize * slotWidth + (slotCountForContentSize - 1) * spacing, slotHeight);

    // 关键: HorizontalLayoutGroup 必挂, 否则 item 全叠原点
    var hlg = content.gameObject.AddComponent<HorizontalLayoutGroup>();
    hlg.childAlignment = TextAnchor.MiddleLeft;
    hlg.spacing = spacing;
    hlg.childControlWidth = hlg.childControlHeight = false;
    hlg.childForceExpandWidth = hlg.childForceExpandHeight = false;

    scrollRect.content = content;

    // 挂 UIItemTemplate 模板
    var srcPrefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Res/UI/Prefab/Public/UIItemTemplate.prefab");
    var tmpl = (GameObject)PrefabUtility.InstantiatePrefab(srcPrefab, content);
    tmpl.name = "UIItemTemplate";
    tmpl.SetActive(false);
    var tmplRt = (RectTransform)tmpl.transform;
    tmplRt.sizeDelta = new Vector2(slotWidth, slotHeight);
}
```

asmdef 引用：`LoopScrollRect.Runtime` GUID `174b432621f01fb418be26ffc6c90e22`（`LoopHorizontalScrollRect` / `LoopVerticalScrollRect` / `ScrollRectExtend`）+ `Framework` GUID `8b8d8e6e...`（`TFWImage`）。

## namespace 陷阱

`LoopHorizontalScrollRect` **在 `UnityEngine.UI` namespace**（不是 `UnityEngine.UI.Extensions`）—— X3 定制放在 `TFWCore/Script/UIExtensions/LoopScrollRect/Runtime/` 但 namespace 保留 `UnityEngine.UI`。**引 using 前先 grep 类定义找 namespace**，别推断。

同理 `ScrollRectExtend.MovementType` 是自定义 enum（不是 `UnityEngine.UI.ScrollRect.MovementType`）。**机制**：[`ScrollRectExtend.cs`](../../../../Assets/TFWCore/Script/UIExtensions/LoopScrollRect/Runtime/ScrollRectExtend.cs) 的类声明是 `ScrollRectExtend : UIBehaviour` —— 它**不继承 `UnityEngine.UI.ScrollRect`**，是完整替代品；同文件 `movementType` 属性 setter 类型本身就是 `ScrollRectExtend.MovementType`，所以 `scrollRect.movementType = ScrollRectExtend.MovementType.Clamped` 直接赋值合法，不涉及类型转换。

## UISaveData 侧

```yaml
- Path: <UIName>/Root/Actv/Bottom/RewardBg/Scroll
  CmpData:
  - Gene: 1
    Name: LoopScrollRewards
    Type: LoopHorizontalScrollRect   # 不是 ScrollRect
- Path: <UIName>/Root/Actv/Bottom/RewardBg/Scroll/Viewport/Content/UIItemTemplate
  CmpData:
  - Gene: 1
    Name: GoUIItemTemplateReward
    Type: RectTransform              # 导出为 GameObject 引用, 主 partial 走 Create<UIItemTemplate>(mGo..., ...) 复用
```

## 反面案例

- **改用 LoopScrollRect 时删了 Content 的 LayoutGroup**（以为 Loop 自己 layout）→ item 全叠 (0, 0) 重叠
- **6 项固定奖励用 6 个 mGoReward1..6 slot + WidgetContainer.AddSingle 手挂**：能跑但违反"优先复用 UIItemTemplate"惯例，且失去滚动能力
- **Content 宽算得刚好 = Viewport 宽**：视觉上装满一屏但**无滚动**（设计稿要求"最后一格露一半"是可滑动暗示，需 Content 宽超 Viewport）

## 附：LoopScrollRect 不是 UnityEngine.UI.ScrollRect 的子类

继承链是 `LoopVerticalScrollRect → LoopScrollRectBase → ScrollRectExtend`（TFW 自体系，2026-09-01 实证：`LoopScrollRectBase.ScrollRectExtend.cs`）。**运行时验证想代码驱动滚动时，`GetComponent<ScrollRect>()` 取不到该组件**（返回 null → NRE），要用 `LoopScrollRectBase`/具体类型取，或直接改 Content 的 anchoredPosition。
