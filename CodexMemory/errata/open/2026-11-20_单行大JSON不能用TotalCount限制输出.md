# 单行大JSON不能用TotalCount限制输出

- 日期：2026-11-20
- 现象：读取TopForce source_entries.json前4行实际回显约200万字节，工具截断输出。
- 根因：JSON是单行，按行数不能限制体积。
- 处理：后续只用Python解析后打印匹配条目/字段/计数，完整恢复索引落D文件，不再直接回显单行大JSON。
- 状态：已修正
