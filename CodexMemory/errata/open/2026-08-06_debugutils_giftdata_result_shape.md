# 误判 DebugUtils GiftData 返回结构

- 时间：2026-08-06
- 场景：用 `ConvertFrom-Json -AsHashtable` 解析 GiftData 后筛选连锁礼包。
- 现象：直接访问 `$parsed['result'].Values` 后按礼包字段索引，出现 `Cannot index into a null array`。
- 原因：没有先确认 HTTP eval 响应与序列化字典的实际层级/字段形态，就假定 `result` 本身是礼包字典。
- 修正：先只输出顶层及 `result` 的键和类型，再按已确认层级做窄查询。
- 教训：解析 DebugUtils 大对象时先做结构探针（类型、键名、少量样本），不要依据终端展示猜层级。

- 再犯 2026-08-27：读取manifest时假设存在variants和rows数组导致Cannot index into a null array
