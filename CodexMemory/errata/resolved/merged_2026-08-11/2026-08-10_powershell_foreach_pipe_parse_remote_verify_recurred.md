# PowerShell foreach 管道解析错误复发于远端验收

- 日期：2026-08-10
- 任务：验收提亚马特视频资源是否与 x3-project 远端一致
- 现象：再次写出 `foreach {...} | Format-Table`，触发 `An empty pipe element is not allowed`。
- 根因：虽然本会话早前已记录同类错误，但没有在后续命令模板中实际应用 `$rows=@(...)` 的固定写法。
- 处理：立即改为 `$rows=@(foreach(...){...}); $rows | Format-Table`；后续 PowerShell 批量对象输出一律先赋值集合，禁止 foreach 右侧直接接管道。
- 状态：open
