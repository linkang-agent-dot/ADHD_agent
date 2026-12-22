# UnionActivityMeta.Data只允许域内访问

- 日期：2026-11-26
- 现象：替身测试通过，但整体Hotfix编译对数据修复模块的Data访问报CS0122
- 根因：真实ServerEntityMetaBase.Data是protected，替身曾公开Data
- 处理：将权限判定及联赛线赋值移入UnionActivityMeta部分类型，对模块只暴露窄预检和阶段写入方法，重跑完整编译
- 状态：已修正

- 再犯 2026-11-26：真实Hotfix编译 UnionActivityMeta 新文件的Config未解析，替身放在另一个命名空间
