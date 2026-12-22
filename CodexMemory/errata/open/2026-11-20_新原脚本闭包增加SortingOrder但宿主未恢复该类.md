# 新原脚本闭包增加SortingOrder但宿主未恢复该类

- 日期：2026-11-20
- 现象：SS977 U2D首测缺2个NexgenDragon.RendererSortingOrderModifier，U2D两组件实际已加载且构造正确。
- 根因：沿用仅恢复SortingLayer的旧宿主，未在编译前对新闭包所有原脚本类做完整集合核对；旧BuildingLightCustom特定根限制也不覆盖新原HUD栏。
- 处理：保留原failed作业/输入和真实卸载回执，不放宽missingScript检查；按原ARM64补Order原字段和方法，原HUD/3/4排序与原inactive逐帧验证，再以新冻结输入重测。
- 状态：open
