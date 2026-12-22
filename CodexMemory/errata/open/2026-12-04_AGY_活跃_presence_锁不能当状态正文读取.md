# AGY 活跃 presence 锁不能当状态正文读取

- 日期：2026-12-04
- 现象：重启后只读盘点窗口时，活跃 AGY 的 presence .lock 直接 read_text 返回 PermissionError，提前结束了同批检查。
- 根因：当前进程持有锁，锁文件存在性只供观察，正文读取不是会话状态接口。
- 处理：只用目录元数据与最新进程相互核对；会话状态与最后活动从只读 conversation_summaries.db 确认，逐项处理可选锁。
- 状态：已修正
