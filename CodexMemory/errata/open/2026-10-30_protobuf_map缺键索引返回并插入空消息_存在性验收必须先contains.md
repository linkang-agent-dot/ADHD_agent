# protobuf map缺键索引返回并插入空消息，存在性验收必须先contains

- 日期：2026-10-30
- 现象：集卡册闭包快检直接访问Configs[106113]得到空对象；已通过的partial只证明相对client live不丢行，不能证明该live本身具备AO106113等闭包。
- 根因：protobuf message map索引器在缺键时创建默认空消息，打印字典不等于ID存在；缺失在源live与snapshot双方时，差分保留审计也不会发现。
- 处理：闭包验证先assert key in map，再读取字段；完整闭包检查与非目标差分保护分开。旧33文件包标CLOSURE_BLOCKED/SUPERSEDED，不喂；从df11权威精确补AO106113/奖励/道具，并跨client/Game/Map/Center核对真实磁盘bytes。
- 状态：已修正

- 再犯 2026-11-03：直接查询TFWConfig/Protobuf/endow.proto报不存在
