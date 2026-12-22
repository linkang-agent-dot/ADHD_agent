# 复制原生prefab不能把源模板外部GUID解析视为已验证

- 日期：2026-11-09
- 现象：新Shop prefab提交闸发现45fac遗留渐变m_Script无meta；此前48项仅验证了局部fileID闭合
- 根因：已入库旧模板自身存在悬空脚本，整体复制保留了旧欠债，局部引用检查不能代替外部GUID检查
- 处理：精确确认HEAD和index均无旧GUID meta；仅新Shop标题组件换用现役UIGradient及同类金字参数，保持所有其他YAML文档不变；同步组装源和交付SHA。未改旧模板及index。
- 状态：已修正
