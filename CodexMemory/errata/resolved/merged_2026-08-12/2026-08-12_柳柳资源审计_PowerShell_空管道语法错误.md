# 柳柳资源审计 PowerShell 空管道语法错误

- 日期：2026-08-12
- 任务：核对KB定稿与游戏正式资源是否被旧版本覆盖
- 现象：将 foreach 输出对象后直接接管道，PowerShell ParserError: An empty pipe element is not allowed；未产生文件改动
- 根因：foreach 语句块的输出未先赋给数组，脚本末尾管道位置不合法
- 处理：改为先累积到结果数组，再统一 Format-Table；审计脚本失败不影响资源
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-13：下载返图命令在 foreach 闭合后直接使用管道，触发 empty pipe element ParserError

- 再犯 2026-08-13：PowerShell ParserError: empty pipe element

- 再犯 2026-08-21：在命令行顶层 foreach 块后直接追加管道，PowerShell 报 An empty pipe element is not allowed

- 再犯 2026-08-25：PowerShell ParserError: An empty pipe element is not allowed

- 再犯 2026-08-31：PowerShell ParserError: An empty pipe element is not allowed
