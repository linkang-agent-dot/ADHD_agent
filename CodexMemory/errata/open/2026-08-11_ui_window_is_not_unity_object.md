# UIBase 窗口误当作 UnityEngine.Object 查询

- 日期：2026-08-11
- 任务：X3 纪念卡运行时 UI 版本/坐标取证
- 现象：`Object.FindObjectOfType<UIMemorialCard>` 编译失败，且 `UIBase.GameObject` 为不可访问成员。
- 根因：X3 的 UI 窗口类不是 MonoBehaviour/UnityEngine.Object；其承载 GameObject 由框架私有管理，不能用 Unity Object 泛型查询或直接访问保护字段。
- 处理：从场景中的 RectTransform/GameObject 反查 `UIRoot/UIMemorialCard...` 层级；窗口类型版本只用 `typeof(...).GetField` 反射确认。
- 状态：已修正

- 再犯 2026-08-12：探针使用Object.FindObjectOfType后，编译报UnityEngine.Object与object歧义并引发泛型级联错误。

- 再犯 2026-08-12：为测试探针增加场景对象兜底时触发CS0311，UIMemorialCard不能作为FindObjectOfType泛型参数。

- 再犯 2026-10-29：FindObjectsOfType<UICardBookFestival> 编译失败，UICardBookFestival 不是 UnityEngine.Object

- 再犯 2026-10-31：取证脚本读取已清空的TFWImage sprite名称时UnassignedReferenceException，录屏已正常封存为失败短片

- 再犯 2026-11-03：R4只读桥诊断先按.gameObject再按.GameObject取UI代理均编译失败。

- 再犯 2026-11-03：本页隐藏宿主标题代码host.GameObject在离线编译报两项CS1540

- 再犯 2026-12-08：R7 游戏里已正确显示反击和技能伤害，但采集器因标签读成空字符串，拒绝保存 1080x1920 画面
