# PowerShell 内联 Node 正则转义失败

- 时间：2026-08-07
- 任务：纪念卡 HTML 的 JS 与 DOM 引用检查。
- 现象：把含双引号与正则字符类的 Node 代码直接塞进 PowerShell 双引号参数，PowerShell 提前解析 `[^\"]` 并报 ParserError。
- 根因：跨 PowerShell→Node 两层字符串转义，命令构造不稳。
- 处理：改用 PowerShell 单引号 here-string 通过 stdin 传给 `node -`，文件路径放任务专用环境变量，避免双层转义。
- 状态：open
