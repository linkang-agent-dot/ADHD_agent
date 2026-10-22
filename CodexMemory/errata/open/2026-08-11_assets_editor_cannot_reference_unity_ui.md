# Assets/Editor 工具直接引用 UnityEngine.UI 导致编译失败

- 日期：2026-08-11
- 任务：X3 纪念卡升级新增功能按钮换图
- 现象：`MemorialCardUpgradeTestTool.cs` 编译报 CS0234，`UnityEngine.UI.Image` 在当前 Editor 程序集中不可见。
- 根因：该工具位于裸 `Assets/Editor` 的 Editor-only 程序集，项目程序集引用边界未包含 UGUI 运行时类型；直接强类型引用会破坏编译。
- 处理：通过现有组件的运行时类型名找到 `TFWImage`，再用 `SerializedObject` 写 `m_Sprite/m_Type/m_Color`，不新增程序集依赖。
- 状态：已修正
