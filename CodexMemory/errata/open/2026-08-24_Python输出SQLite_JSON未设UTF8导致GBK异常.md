# Python输出SQLite JSON未设UTF8导致GBK异常

- 日期：2026-08-24
- 现象：stdin Python读取Codex SQLite后输出含不可编码字符，UnicodeEncodeError。
- 根因：未执行sys.stdout.reconfigure(encoding='utf-8', errors='replace')，违反Windows Python输出编码规则。
- 处理：后续所有可能输出中文/异常字符的Python入口先设UTF-8。
- 状态：已修正
