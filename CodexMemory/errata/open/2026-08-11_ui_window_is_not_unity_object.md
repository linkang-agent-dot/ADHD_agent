# UIBase 窗口误当作 UnityEngine.Object 查询

- 日期：2026-08-11
- 任务：X3 纪念卡运行时 UI 版本/坐标取证
- 现象：`Object.FindObjectOfType<UIMemorialCard>` 编译失败，且 `UIBase.GameObject` 为不可访问成员。
- 根因：X3 的 UI 窗口类不是 MonoBehaviour/UnityEngine.Object；其承载 GameObject 由框架私有管理，不能用 Unity Object 泛型查询或直接访问保护字段。
- 处理：从场景中的 RectTransform/GameObject 反查 `UIRoot/UIMemorialCard...` 层级；窗口类型版本只用 `typeof(...).GetField` 反射确认。
- 状态：已修正

- 再犯 2026-08-12：探针使用Object.FindObjectOfType后，编译报UnityEngine.Object与object歧义并引发泛型级联错误。

- 再犯 2026-08-12：为测试探针增加场景对象兜底时触发CS0311，UIMemorialCard不能作为FindObjectOfType泛型参数。
