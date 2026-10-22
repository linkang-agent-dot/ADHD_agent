# PowerShell foreach 后直接管道导致解析错误

- 日期：2026-08-10
- 任务：批量 ffprobe 海妖视频规格
- 现象：在 `foreach {...} | Format-Table` 形式下出现 `An empty pipe element is not allowed`。
- 根因：该内联脚本的 foreach 输出未先作为集合表达式收拢，管道解析失败。
- 处理：改为 `$rows=@(foreach(...){...}); $rows | Format-Table` 后成功取得全部时长与规格。
- 状态：open
