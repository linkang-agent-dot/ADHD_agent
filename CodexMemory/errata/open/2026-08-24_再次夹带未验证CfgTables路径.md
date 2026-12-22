# 再次夹带未验证CfgTables路径

- 日期：2026-08-24
- 现象：rg MechaSkin时夹带不存在的CSShared Common Cfg CfgTables目录导致os error 3
- 根因：未遵守刚确认的先rg --files定位规则，继续凭目录名猜测
- 处理：后续只对已由rg --files返回的CfgProtos MechaSkin.cs定点读取
- 状态：open

- 再犯 2026-11-25：CSShared/Common/ErrCode的文件清单无ErrCodeCommon，仍读猜测路径报错

- 再犯 2026-11-25：rg搜索猜测CSShared/Protobuf目录失败

- 再犯 2026-11-25：本轮字段只读检索CSSharedHotfix/Common/Cfg不存在
