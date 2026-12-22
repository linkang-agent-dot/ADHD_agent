# handoff 状态全量枚举碰到失效路径

- 日期：2026-08-10
- 任务：接管纪念卡美术清单 task-checker handoff
- 现象：递归读取全部 `handoffs/**/state.json` 时，PowerShell 在一个历史乱码/失效路径上报对象不存在。
- 根因：为定位当前 session 过度枚举全部历史 handoff；历史目录存在路径编码或索引漂移。
- 处理：根据当前任务目录后缀和恢复消息中的 agent 名，锁定当前 session `8b278ab5`，直接执行 claim；今后优先按当前任务目录过滤，不扫全历史。
- 状态：open

- 再犯 2026-11-22：读取未经存在性确认的current-session.txt，复合命令因可选文件不存在返回1
