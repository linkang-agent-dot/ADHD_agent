# SS异构交接记录缺少resource_key字段

- 日期：2026-11-20
- 现象：上一轮只将name改可选仍假设resource_key齐全，遇原记录缺字段再次KeyError。
- 根因：未落实异构记录逐条核形状，仍按多数记录套结构。
- 处理：先打印全部目标记录字段及已绑定original_detail_record形状；从原AssetBundle精确m_Container绑定GameObject根或已核原请求取资源键，不按目录/相邻记录猜。
- 状态：已修正
