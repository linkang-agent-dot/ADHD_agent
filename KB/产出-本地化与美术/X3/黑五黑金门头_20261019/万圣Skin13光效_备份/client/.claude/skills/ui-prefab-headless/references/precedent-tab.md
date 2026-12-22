# 契约：页签（Tab）

**先例**：`UIRecharge.UIRechargeTab`。全库用到 `TabGroupController` 的 prefab 复核：`git grep -l 'guid: 31edb634c36674444842dd0eb3e9b719' -- '*.prefab' | wc -l`（2026-08-27 基线 **85 个** —— ⚠️ 本文旧版写「8 个」，低了一个数量级，据此推广的结论都要重新验）。

## 容器（TabGroupController）

- 命名空间 `UI`；`gridRoot` **应显式赋值** —— ⚠️ 但**不是「全库无一例外」**：旧版据 8 个样本断言「8/8 无一留 null」，扩到全量后发现确有留空的实例（复核：`git grep -h 'gridRoot: {fileID: 0}' -- '*.prefab' | wc -l`，非 0）。留空时靠 `ChildGroupController` 的运行时兜底，**能跑但不该依赖**：兜底逻辑一旦变更，留空的那些会集体失效
  - tab 是直接子节点时 gridRoot 指自身
  - tab 在 ScrollRect content / 独立 Layout 下时 gridRoot 指子容器
- `prefabsBar` 静态预摆 tab 可留 null
- `ChildGroupController.OnInit` 遍历 gridRoot 现有子节点收集，自动取首子做模板；**索引 = 兄弟顺序**

## 单 Tab 根三件套

1. 透明热区 `TFWImage`（sprite 空、color a=0、raycastTarget=1）
2. `EventTriggerListener`（命名空间 `TFW`）
3. `ButtonState`（命名空间 `UI`）；selectRoot / noSelectRoot / noneRoot 引用赋子节点

## 子节点顺序（契约）

**Normal → Select → Red**，带上锁态时 **Normal → Select → Lock → Red**（Lock 插在 Select 后、Red 前）

- Select 排后 = 渲染在上层（uGUI 兄弟顺序 = 绘制顺序）
- `SetStyle(None)` 路径会单独点亮 noneRoot(=Normal)
- 顺序错则选中态被遮挡

## 上锁态（ButtonStyle.Lock）

**先例**：`UIShipEquipMain.prefab` 的 `Root/Wearhouse/Bg_pages/Tabs/tab_group/tabs/*/Lock`（6 个页签全带）。

`ButtonStyle.Lock` 的全部效果是 `ButtonState.SetStyle` 的 `case ButtonStyle.Lock:` 分支里一句 `if (lockRoot != null) lockRoot.SetActive(true)`；`lockRoot` 未在 Inspector 指定时由同类 `OnInit` 兜底 `transform.Find("Lock")`。

**⚠️ 缺 Lock 节点 = Lock 样式静默失效**：谓词返回 false 仍能拦住点击并弹提示（走 `CheckButton` → `CanTriggerEvent`），但**没有任何锁的视觉**，表现像"点不动的正常页签"。实证 2026-08-27 复核 `UIShipMain.prefab`（**修正旧版「三个页签都无 Lock」的说法，实际只有一个缺**）：`TabEquip` 与 `TabRefit` 的子节点是 `Normal / Select / Lock / Red`（既有 Lock，顺序也正合上面的契约，`lockRoot: 0` 会被 `Find("Lock")` 正常兜底）；**只有 `TabLevel` 是 `Normal / Select / Red`，真的缺 Lock** → 只有它需要补节点。复核：解析该 prefab 各 `Tab*` 节点的 `m_Children` 看有无名为 `Lock` 的子节点。

结构（照抄先例）：

```
Lock              RectTransform(stretch 0,0~1,1, pivot 0,0.5) + LayoutElement(ignoreLayout=1)
└ Mask            RectTransform(stretch) + CanvasRenderer + TFWImage
                    sprite=null / color=(0.084905684,0.082102194,0.082102194,0.7529412) / type=1 / raycastTarget=1
```

- 先例的 Mask **只有纯色遮罩、无锁图标**（`m_Sprite: {fileID: 0}`，uGUI 在无 sprite 时按 color 填满 rect）
- 需要锁图标时在 Mask 下加居中 `Icon`：船只模块用 `Assets/Res/UI/Spirits/ShipEquip/img_cm_ship_icon_lock.png`（**64×80**，旧版写 32×40 是错的，2026-08-27 实测修正；Simple / preserveAspect / raycastTarget=0，与 `UIShipHeroUnLockUnit/Lock/Lock` 同资源保持界面内统一）；全库最通用的是 `img_cm_lock`（复核：`git grep -l 'guid: 85dc7072c78a0634c802e37e01d18224' -- '*.prefab' | wc -l`，2026-08-27 基线 **35 个 prefab** —— 旧版写「8 处」低估了 4 倍）
- `lockRoot` 保持不序列化（先例也是 `0`），靠运行时 `Find` 接管

## 业务接入

```csharp
tabGroup.AddAnyButtonClickEvent(index => ...);
tabGroup.SwitchTab(0);
```

选中切换由框架 `SelectByIndex` 驱动。
