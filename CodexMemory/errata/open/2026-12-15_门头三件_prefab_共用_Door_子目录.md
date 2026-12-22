# 门头三件 prefab 共用 Door 子目录

- 日期：2026-12-15
- 现象：probe_ref 按 Column 和 Wall 分目录找不到 Skin15
- 根因：按部件名推断分类目录
- 处理：枚举实际文件，三件均从 Prefabs/Door/Skin15 读取
- 状态：已修正
