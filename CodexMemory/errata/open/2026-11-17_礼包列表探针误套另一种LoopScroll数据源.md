# 礼包列表探针误套另一种LoopScroll数据源

- 日期：2026-11-17
- 现象：只读行ID探针将dataSource转TFWLoopScrollRectSource得到null，读取抛空引用
- 根因：该列表实际用UI.LoopScrollHelper+LoopScrollHelperSource，而非另一路TFW数据源
- 处理：先回读实际类型和Sources字段，再按实际源码遍历真实PackItem，未改界面或数据
- 状态：已修正
