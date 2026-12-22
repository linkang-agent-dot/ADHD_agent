# Trino GROUPING SETS要求列引用

- 日期：2026-11-23
- 现象：将date_format表达式直接放入GROUPING SETS被Trino拒绝。
- 根因：GROUPING SETS仅接受输入列，不能在分组集合内计算表达式。
- 处理：在上游CTE先计算日期列，再按该列做GROUPING SETS。
- 状态：已修正

- 再犯 2026-11-26：日报排查中 TSV 读取固定首行产生 StopIteration，Trino GROUPING SETS 用列序号被拒
