# PowerShell ConvertFrom-Json 因大小写键冲突失败

- 时间：2026-08-06
- 场景：解析 DebugUtils `client.py eval` 返回的 GiftData JSON，准备筛选当前玩家的连锁礼包。
- 现象：`ConvertFrom-Json` 报错，原因是对象同时包含 `EndTime` 与 `endTime`；PowerShell 默认按不区分大小写的属性名处理，两者冲突。
- 绕道：改用 `ConvertFrom-Json -AsHashtable`，保留大小写不同的键，再按 Hashtable 访问字段。
- 教训：解析游戏运行时 JSON 时，只要上游可能含仅大小写不同的字段，PowerShell 应默认使用 `ConvertFrom-Json -AsHashtable`，不要先转 PSCustomObject。

- 再犯 2026-08-20：调用jq解析历史会话JSONL时系统提示命令不存在

- 再犯 2026-08-20：读取 ToolTrigger JSON 后按外层数组遍历，单触发项被展开为四个标量，访问 t[3] 得到 null array

- 再犯 2026-10-31：只读before_purchase快照时ConvertFrom-Json因gift中EndTime与endTime同存失败

- 再犯 2026-11-06：只读候选JSON的原始TSV行保留空字符串列名，PowerShell默认ConvertFrom-Json报空属性名错误
