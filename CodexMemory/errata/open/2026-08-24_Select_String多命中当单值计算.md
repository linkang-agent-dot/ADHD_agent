# Select-String多命中当单值计算

- 日期：2026-08-24
- 现象：读取UINpcDialogue条件行时直接把多个MatchInfo的LineNumber参与减法，触发op_Subtraction失败
- 根因：未先Select-Object -First 1缩成单个命中
- 处理：多命中搜索先显式选择目标命中或逐项处理，再做行号算术
- 状态：open

- 再犯 2026-12-03：只为定位 BUG 工作规范，按页头固定行数读取，把含凭证的认证示例带入工具输出。

- 再犯 2026-12-14：MatchInfo上调用Substring失败
