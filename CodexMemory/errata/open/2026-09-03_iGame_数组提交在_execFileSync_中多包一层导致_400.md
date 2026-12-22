# iGame 数组提交在 execFileSync 中多包一层导致 400

- 日期：2026-09-03
- 现象：submitActivity 13 条均返回 400；脚本使用 JSON.stringify(JSON.stringify(array))，igame-query 解析后收到字符串而非数组。
- 根因：Windows execFileSync 已按单个 argv 传递 JSON，不需要按 shell 场景再做第二层 stringify。
- 处理：改为 JSON.stringify(array)，重新提交 13 条全部 success，并逐条 getData 核验。
- 状态：已修正
