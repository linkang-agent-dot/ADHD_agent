# PowerShell 误解析 node -e 中的正则

- 时间：2026-08-07
- 场景：用 Node 内联脚本核对 HTML 的 DOM id 引用。
- 错误：双引号命令中的 JavaScript 正则含 `[^\"]`，PowerShell 先行解析并报 `Missing type name after '['`。
- 影响：该项 DOM 引用验证未执行。
- 正确做法：在 PowerShell 环境中优先直接用 PowerShell `[regex]` 完成此类文本核对；若必须用 Node，使用 here-string 或把脚本保存为受控工具文件，避免复杂多层转义。
- 状态：open
