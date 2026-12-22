# Prefab静态节点计数漏算stripped嵌套实例

- 日期：2026-11-12
- 现象：初版inspection只数完整RectTransform，Rewards显示0子节点；实际m_Children引用4个stripped嵌套Slot，均有PrefabInstance尺寸和缩放覆盖。
- 根因：手写YAML窄解析遗漏stripped头及嵌套实例，不能据完整RectTransform数量断言真实子数量。
- 处理：修改前已校正：以m_Children计数、读取PrefabInstance父链与属性覆盖，实测4格200宽×0.62；据此适配布局而非按空容器处理。
- 状态：已修正

- 再犯 2026-12-16：解析领奖窗中断，转盘购买控件容易误读成不可购遮罩
