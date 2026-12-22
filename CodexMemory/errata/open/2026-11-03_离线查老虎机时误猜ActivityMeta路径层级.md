# 离线查老虎机时误猜ActivityMeta路径层级

- 日期：2026-11-03
- 现象：直接查询Entity/Player/ActivityMeta.SlotMachine.cs不存在。
- 根因：知道类名就拼目录，未先文件枚举。
- 处理：改rg --files -g *SlotMachine*.cs得到Entity/Player/Activity子目录；后续只用已枚举的精确路径。
- 状态：已修正

- 再犯 2026-11-09：git grep已给出Entity/Player/Activity/ActivityMeta.cs后仍读取CSSharedHotfix不存在路径

- 再犯 2026-11-25：rg查询背包出售时Entity/Player/Shop目录不存在
