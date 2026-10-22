# apply_patch 零上下文追加 JSONL 失败

- 日期：2026-08-11
- 任务：x3-media worker 追加 `state/history.jsonl`
- 现象：使用 `@@ -849,0 +850,1 @@` 的零上下文 hunk 追加行时，`apply_patch` 将 hunk 头当成上下文并校验失败。
- 根因：本环境的 `apply_patch` 不接受这种无上下文、仅靠行号的追加写法。
- 处理：JSONL 运行台账改用专用追加命令；普通文本补丁仍先读取稳定短上下文再用 `apply_patch`。
- 状态：已修正
