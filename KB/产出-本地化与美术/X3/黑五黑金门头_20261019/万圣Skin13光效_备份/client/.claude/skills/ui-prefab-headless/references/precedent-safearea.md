# UISafeArea Root 契约

## 契约（照抄，非风格）

X3 弹窗 / 界面 prefab 顶层结构必须为：

```
<UIName> (顶层, RectTransform stretch, layer=5)
└── Root (RectTransform stretch, TFW.UISafeArea)
    ├── (可选) BG               ← 整屏遮罩
    ├── (可选) <业务内容容器>    ← 如 Actv / Content / Animation
    ├── <子节点 1>
    └── <子节点 2>
```

- **Root 是顶层的 immediate child**，挂 `TFW.UISafeArea` 组件（`GameBoot.Install` asmdef，GUID `e47822d5ab4185148825e61a887f892d`）
- **非全屏 UI 元素放 Root 下**，运行时 UISafeArea 会按设备 safeArea 调整 Root 的 anchorMin/Max，子元素跟随收缩，避开刘海屏顶端 notch 与底端 home indicator
- UISafeArea SerializeField 默认值：`ConformX=false, ConformY=true, MirrorX=false, MirrorY=false`（竖屏应用只关心 Y 轴让位），无需手工设

## 先例（≥3 支持）

grep `guid: 00e653008fad045a78c9272d42d15a96` 在 `client/Assets/Res/UI/Prefab/Activity/` 下命中 14+ prefab，代表性先例：

- [`UIActvDiamondRebate.prefab`](../../../../Assets/Res/UI/Prefab/Activity/UIActvDiamondRebate.prefab) — `UIActvDiamondRebate/Root [UISafeArea]/{BG, Actv/...}`
- [`UIActvHeroChampionRoad.prefab`](../../../../Assets/Res/UI/Prefab/Activity/UIActvHeroChampionRoad.prefab)
- [`UIActvMainPanel.prefab`](../../../../Assets/Res/UI/Prefab/Activity/UIActvMainPanel.prefab)
- [`UIActvWonderList.prefab`](../../../../Assets/Res/UI/Prefab/Activity/UIActvWonderList.prefab)
- 本次新增 [`UIReturnPlayerWelcome.prefab`](../../../../Assets/Res/UI/Prefab/ReturnPlayer/UIReturnPlayerWelcome.prefab)

## 无头造 prefab 时的写法

Builder 里挂 UISafeArea 需要 asmdef 引用 `GUID:e47822d5ab4185148825e61a887f892d`（GameBoot.Install），`using TFW;` 后：

```csharp
private static RectTransform BuildSafeAreaRoot(Transform top)
{
    var root = CreateChild((RectTransform)top, "Root", stretch: true);
    root.gameObject.AddComponent<UISafeArea>();  // 默认字段 ConformY=true 足矣
    return root;
}
```

## 反面：先例陈迹别照抄

⚠️ **旧版拿 `UICombinationPack.prefab` 当「没有 Root [UISafeArea] 层」的反面陈迹，举证不成立**（2026-08-27 实测修正）：它**有** `UISafeArea`，只是挂载节点名叫 `Animation` 而不是 `Root` —— 而 `Animation` 正是顶层的 immediate child，**结构上与本契约等价**（复核：`grep -c 00e653008fad045a78c9272d42d15a96 client/Assets/Res/UI/Prefab/Recharge/UICombinationPack.prefab` = 1，再沿 `m_GameObject` 反查节点名）。

**契约的实质是「顶层 immediate child 挂 `UISafeArea`」，不是「那个节点必须叫 Root」** —— 判断一个 prefab 合不合规要查组件挂载位置，不能按节点名字搜。新造 UI 仍建议统一命名为 `Root` 以便检索。

**局部可参考、整体别照抄**：`UICombinationPack` 在 [`precedent-button-interaction.md`](precedent-button-interaction.md) 里被列为按钮三件套主先例、在 [`button-catalog.md`](button-catalog.md) 里也被引用 —— 那些**元素级**契约仍然有效；**顶层结构也并不违规**（见上：它挂了 `UISafeArea`，只是节点名为 `Animation`），只是命名不统一。新造 UI 顶层照 §"UISafeArea Root 契约"走并统一命名为 `Root`。

## 全屏 BG 的例外

UISafeArea 源码注释建议：如果 UI 里有全屏背景图（要贯穿到 notch 后面），应把 UISafeArea 挂在 Root 的 **immediate child** 上，Root 外层直接放 BG；X3 项目实际惯例是 **BG 也挂 Root 下**（会跟随 SafeArea 收缩、notch 区域露底色），本 skill 遵从项目惯例，不采纳源码建议。
