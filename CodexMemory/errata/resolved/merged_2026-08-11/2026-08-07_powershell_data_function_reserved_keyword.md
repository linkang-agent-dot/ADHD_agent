# PowerShell 使用 Data 作为函数名触发解析错误

- 日期：2026-08-07
- 任务：重写皮肤产物看板单文件 HTML。
- 现象：内联 PowerShell 定义 `function Data(...)` 后，在 `$x=Data 'path'` 处报 `The Data section is missing its statement block`。
- 根因：`data` 是 PowerShell 语言关键字，不能当作普通函数调用名使用。
- 处理：函数改名为 `ToDataUri` 后重跑。以后自定义函数避开 `data`、`filter`、`class` 等语言关键字。
- 状态：open
