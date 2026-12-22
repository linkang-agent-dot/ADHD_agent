# 按钮交互三件套契约

## 契约（照抄，非风格）

X3 弹窗 / 界面里凡是"可点节点"（Btn 前缀 GO），走**同一套三件套**：

### Prefab 侧

| 组件 | 必须挂在 prefab 上？ | 命名空间 / asmdef | 作用 |
|---|---|---|---|
| `TFWImage` 或 `Image`（背景 sprite）| **是** | `TFW.UI` / `UnityEngine.UI` | 决定按钮外观 + 命中矩形（Raycast 目标）|
| `TFW.UI.ButtonScale` | **是** | `TFW.UI` / `Framework` asmdef | 点击音效（`clickAudioEvent` 100100 通用 UI 点击音）+ 按下缩放反馈。**缺了它按钮点得动，但既无声也无反馈** |
| `TFW.EventTriggerListener` | **是 —— 运行时冗余，但设计期必需**（见下） | `TFW` / `Framework` asmdef GUID `8b8d8e6e...` | 点击派发（比 Unity `EventTrigger` 更轻，无 GC）|

### ⚠️ `EventTriggerListener` 是「运行时冗余、设计期必需」—— 别因为"运行时会自动补"就不挂

**运行时确实不需要它预先存在**，有三条自动补挂路径（实证 2026-08-27 读源码）：

| 补挂路径 | 位置 |
|---|---|
| `UIHelper.AddListener` 取不到就 `AddComponent` —— codegen 产物走的正是这条 | [`UIHelper.Event.cs`](../../../../Assets/Scripts/UI/Tools/UIHelper.Event.cs) 的 `AddListener` |
| `ButtonScale` 的 `[RequireComponent(typeof(EventTriggerListener))]` —— 在 Editor 里挂 `ButtonScale` 时 Unity **自动**连带补上 | [`ButtonScale.cs`](../../../../Assets/TFWCore/Script/UIExtensions/Component/ButtonScale.cs) 类声明上方 |
| `ButtonScale.Awake()` 运行时兜底（同时认 `EventTriggerListenerWithoutDrag`）| [`ButtonScale.cs`](../../../../Assets/TFWCore/Script/UIExtensions/Component/ButtonScale.cs) 的 `Awake()` |

**但 prefab 上仍然必须挂它**，否则导出记录会被清掉。`CheckAndFixData` 拿 SaveData 里登记的 `Type` 去 prefab 节点上取组件，取不到就**删掉整条组件记录**（[`UISaveData.cs`](../../../../Packages/com.tfw.ui-code-generator@0.1.9/Editor/UISaveData.cs) 的 `CheckAndFixData`，搜 `for missing component`）：

```csharp
var comp = trans.GetComponent(cmpData.Type);   // cmpData.Type == "EventTriggerListener"
if (comp == null)
{
    cmpDatas.RemoveAt(j);                      // 组件不在节点上 → 删掉这条记录
    if (cmpData.Gene) { Debug.Log("...for missing component [...]"); }
    continue;
}
```

后果链：**记录被删 → codegen 不再生成 `mBtnXxx` 与 `AddListener` → 按钮彻底失效**。且它**延迟触发** —— 只要没人在 Unity 里打开过该 prefab（`CheckAndFixData` 挂在 `PrefabStage.prefabStageOpened` 链上），当前一切正常；下一个打开它并生成代码的人才会踩到。

> **活体案例（实证 2026-08-27）**：`UIManufacture.asset` 有 4 条 `Type: EventTriggerListener` 记录，其中 `BtnMealGallery` 那条对应的 prefab 节点**只有** `RectTransform + CanvasRenderer + TFWImage`，没挂 `EventTriggerListener`。按钮当下能用（Auto 产物是早先生成的），但任何人打开一次该 prefab 生成代码，导出记录就会被删掉。
>
> **全局佐证**：SaveData 里 `Type: EventTriggerListener` 记录 **2634** 条，prefab 里该组件 **3676** 个 —— 组件数始终 ≥ 记录数。复核：`git grep -c "Type: EventTriggerListener" -- 'client/Assets/Editor/UITools/SaveData/*.asset'` 与 `git grep -c "guid: 1da2a900e79078449848779d2f553a64" -- 'client/Assets/Res/UI/Prefab/*.prefab'`

**推论**：现成按钮 prefab（如 `UIBtnPriceGreen`）"自带"这两个组件不是巧合 —— 要么是挂 `ButtonScale` 时 Unity 按 `RequireComponent` 连带加的，要么是不加就会被 `CheckAndFixData` 清掉。两条路都指向同一个结论：**照挂**。

**别用 Unity 内置的 `UnityEngine.EventSystems.EventTrigger`** —— 项目基线是 `EventTriggerListener`。

### UISaveData 侧

按钮节点导出配置：

```yaml
- Path: <UIName>/Root/<BtnName>
  LocalID: <prefab GO localID>
  CmpData:
  - Gene: 1
    Name: <BtnName>            # 无 Go 前缀，如 "BtnClose" 而非 "GoBtnClose"
    Type: EventTriggerListener # 关键：触发 codegen 走 events 分支
```

### Codegen 产物

`CustomTemplateRunner.GetEvents` 会为 `Type: EventTriggerListener` 的节点生成：

```csharp
// Auto_UIXxx.cs 里：
protected GameObject mBtnXxx;   // 类型是 GameObject，不是 Button 或 EventTriggerListener

private void OnAutoLoad()
{
    // ...
    UIHelper.AddListener(EventTriggerType.Click, GameObject, "Root/BtnXxx", OnBtnXxxTrigger, out mBtnXxx);
}
```

### 业务主类桩

业务主类必须实现（命名严格 `On<BtnName>Trigger`）：

```csharp
private void OnBtnXxxTrigger(GameObject go, PointerEventData data)
{
    // 业务逻辑
}
```

- **不需要在 OnLoad 里手挂 `UIHelper.AddListener`** —— codegen 已在 `OnAutoLoad` 里挂上
- 签名固定 `(GameObject, PointerEventData)`，UIHelper.AddListener 的 delegate 强类型要求

## 先例

- [`UICombinationPack.prefab` BtnBuyAll](../../../../Assets/Res/UI/Prefab/Recharge/UICombinationPack.prefab)（多档礼包一键全购按钮）
- [`Auto_UICombinationPack.cs`](../../../../Assets/Scripts/UI/Gen/Auto_UICombinationPack.cs) 里 `UIHelper.AddListener(EventTriggerType.Click, GameObject, "Animation/BtnBuyAll", OnBtnBuyAllTrigger, out mBtnBuyAll)`
- [`UICombinationPack.asset`](../../../../Assets/Editor/UITools/SaveData/UICombinationPack.asset) 里 `Name: BtnBuyAll, Type: EventTriggerListener`
- 本次新增 [`UIReturnPlayerWelcome.prefab`](../../../../Assets/Res/UI/Prefab/ReturnPlayer/UIReturnPlayerWelcome.prefab) BtnClose / BtnViewActivity

## 无头造 prefab 时的写法

Builder 里挂按钮三件套：

```csharp
using TFW;      // EventTriggerListener
using TFW.UI;   // ButtonScale / TFWImage

private static void BuildButton(RectTransform root, string name, string spritePath, Vector2 pos, Vector2 size)
{
    var rt = CreateChild(root, name, stretch: false);
    rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
    rt.pivot = new Vector2(0.5f, 0.5f);
    rt.anchoredPosition = pos;
    rt.sizeDelta = size;

    var img = rt.gameObject.AddComponent<TFWImage>();
    var sprite = AssetDatabase.LoadAssetAtPath<Sprite>(spritePath);
    if (sprite != null) { img.sprite = sprite; }

    // 这行可省：下一行 AddComponent<ButtonScale> 会按 [RequireComponent] 自动带上它
    rt.gameObject.AddComponent<EventTriggerListener>();
    rt.gameObject.AddComponent<ButtonScale>();
}
```

SaveDataBuilder 里目标节点：

```csharp
var targets = new (string relPath, string exportName, string cmpType)[]
{
    ("Root/BtnClose", "BtnClose", nameof(EventTriggerListener)),
    ("Root/BtnViewActivity", "BtnViewActivity", nameof(EventTriggerListener)),
    // 非按钮节点走 nameof(TFWText) / nameof(RectTransform) 等
};
```

## 反面案例

- **手写 Auto 类里挂 `UIHelper.AddListener(EventTriggerType.Click, mGoBtnClose, ...)`**：字段类型如果错成 GameObject 但导出为 `RectTransform`，codegen 会生成 `mGoBtnClose` 前缀而非 `mBtnClose`，风格与先例背离
- **只挂 `EventTriggerListener` 不挂 `ButtonScale`**：点击响应，但**无音效、无按下反馈**（[`UIHelper.Event.cs`](../../../../Assets/Scripts/UI/Tools/UIHelper.Event.cs) 的 `AttachButtonScale` 文档注释原话："只挂 EventTriggerListener 的节点点得动但既无声也无反馈"）
- **导出了 `Type: EventTriggerListener` 却没在 prefab 节点上挂该组件**：当下能用（`AddListener` 运行时补挂），但**下一个打开该 prefab 的人会把导出记录弄丢** —— `CheckAndFixData` 取不到组件就删记录，之后 codegen 不再生成 `mBtnXxx`。**这是最隐蔽的一种**：改的人看不到症状，踩到的人不知原因。判据见上方「运行时冗余、设计期必需」
- **按钮点了没反应时的两个方向，别搞混**：① 导出记录还在但**路径不命中** → Console 有 `AddListener child is null! childPath:<路径>`；② 导出记录**已被删** → Console 没有任何报错，`Auto_*.cs` 里干脆没有那句 `AddListener`。**先看 Auto 产物里那句在不在，再看 Console**
- ⚠️ **旧版本文档曾写「只挂 `ButtonScale` 不挂 `EventTriggerListener` → 按下有缩放但点击不响应」，这条是错的**（2026-08-27 按源码更正）：`ButtonScale` 带 `[RequireComponent(typeof(EventTriggerListener))]` 且 `Awake()` 里还有兜底，这个组合在物理上构不成。留此行是因为旧说法可能已在团队里流通
