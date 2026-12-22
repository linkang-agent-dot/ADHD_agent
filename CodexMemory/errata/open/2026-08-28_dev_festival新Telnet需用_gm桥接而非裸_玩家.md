# dev_festival新Telnet需用!gm桥接而非裸@玩家

- 日期：2026-08-28
- 现象：向3080 dev_festival Telnet发送裸@29002 GMAddServerActivityByCfgId时被Roslyn当C#脚本编译，20条均报CS1646，未执行活动变更。
- 根因：当前分支TelnetModule的GM桥接语法已变为!gm @<playerId> <cmd args...>；旧x3_gm.py示例沿用裸@前缀。
- 处理：后续按!help实测接口改发!gm @29002 GMAddServerActivityByCfgId；执行后以ServerActivity数据库实例复验。
- 状态：已修正
