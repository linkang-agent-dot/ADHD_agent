# Blender 导入 FBX 后主动设置活动网格

- 日期：2026-12-15
- 现象：空场景导入后 context.object 为 None
- 根因：导入器选中对象但不一定设置 active
- 处理：从 selected_objects 获取 MESH 并显式设置 view_layer.objects.active
- 状态：已修正
