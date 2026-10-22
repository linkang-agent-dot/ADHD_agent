# 纪念卡 ContentActions 首轮编译错误

- 日期：2026-08-11
- 错误 1：同时 `using TFW` 与 `using UnityEngine.EventSystems` 后，`EventTriggerType` 在两个命名空间间歧义。
- 错误 2：把 Prefab 序列化字段名 `languageKey` 当成 `TFWText` 的公开 C# 属性；组件没有该公开成员。
- 根因：照搬生成命令的 SerializedProperty 名称到业务 C#，且没有沿用 Auto UI 的命名空间组合。
- 修复：只给 `PointerEventData` 建类型别名，让 `EventTriggerType` 明确解析为 TFW；动态按钮初始 languageKey 已在 Prefab 中设置，业务层不重复赋值。
- 防线：业务 C# 不能据 MCP `set_property` 字段名推断公开 API；先搜同类运行时代码或保留 Prefab 初始序列化值。

## 2026-08-11 视频比例修复补充

- 现象：给 `QuickPlayer.aspectMode` 设置 `AspectRatioFitter.AspectMode.FitInParent` 后编译报 CS0103。
- 根因：当前文件没有 `using UnityEngine.UI`，直接使用短类型名。
- 处理：改为 `UnityEngine.UI.AspectRatioFitter.AspectMode.FitInParent`，减少为单个枚举额外引入命名空间的歧义。

- MCP 运行态几何探针又误把 `DisplayUGUI` 当作带 `rectTransform` 属性的 `Graphic`；实际该封装未公开该属性。改为从 `display.transform` 显式转换 `RectTransform`，不再猜第三方组件公开 API。
