# 混合索引记录缺project导致只读筛选KeyError

- 日期：2026-11-17
- 现象：筛选八款索引的DW40001/40002时用r[project]，尾部历史活动参考无该字段触发KeyError。
- 根因：已知索引混入legacy参考记录，字段非所有记录必填。
- 处理：只读筛选改用r.get(project)和r.get(skin_id)，不改源记录。
- 状态：已修正
