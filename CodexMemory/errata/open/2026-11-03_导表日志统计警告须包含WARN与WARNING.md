# 导表日志统计警告须包含WARN与WARNING

- 日期：2026-11-03
- 现象：精确df11本地导表exit0后初报342条警告；独立复验补出1条HeroSkin-Club WARN素材检查跳过。
- 根因：统计正则只匹配warning和Table WARNING，漏掉非Table模块使用WARN标签的记录。
- 处理：重扫完整日志包含WARN与WARNING，共343：342条unused import加1条稀疏WT素材检查跳过。同步所有proof和KB数字，明确该素材检查未执行，不冒称其通过。
- 状态：已修正
