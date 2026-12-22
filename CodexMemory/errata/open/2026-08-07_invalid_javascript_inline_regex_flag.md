# Node 内联校验使用了无效 JavaScript 正则

- 时间：2026-08-07
- 场景：语音移除后的最终 JS 语法复验。
- 错误：误写 Python/PCRE 风格 `/(?i)/`，JavaScript 不支持内联大小写标志，导致校验命令自身 SyntaxError。
- 影响：HTML 未受影响；需要用正确的 Node 命令重跑。
- 正确做法：JavaScript 正则使用尾部 `i` 标志（如 `/pattern/i`），语法检查命令不要混入与目标无关的测试表达式。
- 状态：open

- 再犯（由 2026-08-07_powershell_inline_node_regex_escaping.md 合并，2026-08-11）

- 再犯（由 2026-08-07_powershell_parsed_inline_node_regex.md 合并，2026-08-11）

- 再犯（由 2026-08-11_node_inline_backtick_shell_collision.md 合并，2026-08-11）
