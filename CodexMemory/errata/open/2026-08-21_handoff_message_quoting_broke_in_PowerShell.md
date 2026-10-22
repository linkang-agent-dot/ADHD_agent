# handoff message quoting broke in PowerShell

- 日期：2026-08-21
- 现象：checkpoint message with complex punctuation was split into extra arguments
- 根因：cross layer PowerShell to Python argument quoting was not simplified
- 处理：retried with one simple ASCII message and checkpoint succeeded
- 状态：已修正
