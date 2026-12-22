# X3实时BI日志无serverid标签不能按应用标签筛服

- 日期：2026-10-30
- 现象：正常1510服数仓有任务，但Loki按serverid标签查user_activity也返回0
- 根因：应用日志带serverid，BI流只有host/tbName/fileTime，真实服号在管道分隔行第3列
- 处理：先无serverid标签取BI正对照确认结构，按activityCfgID过滤后从原始行解析服号与activity_type；旧标签过滤的0行作废
- 状态：已修正
