# PowerShell foreach 语句块后直接接管道触发空管道解析错误

- 日期：2026-08-10
- 任务：跨目录搜索今天产出的 9 月时间轴 HTML
- 现象：`foreach (...) { ... } | ForEach-Object` 被 PowerShell 判定为 `An empty pipe element is not allowed`。
- 根因：把 `foreach` 语言结构当成可直接进入管道的表达式使用。
- 处理：先用数组变量收集各 root 的 `rg --files` 结果，再单独把数组送入管道处理。
- 复发：同一轮后续查询 CreationTime 时再次写成 `foreach {...} | Sort-Object`，说明尚未把修正落实为固定写法；后续本轮所有多 root 查询先显式初始化 `$items=@()` 并在循环内追加。
- 状态：open

- 再犯 2026-08-20：用于提取历史会话片段的PowerShell命令被PreToolUse的ps-foreach-pipe规则拦截

- 再犯 2026-08-26：检索皮肤道具配置时，foreach循环体内对数组直接接Where-Object管道，被ps-foreach-pipe门禁拦截

- 再犯 2026-08-28：卡91大富翁闭环校验命令被ps-foreach-pipe闸门拦截
