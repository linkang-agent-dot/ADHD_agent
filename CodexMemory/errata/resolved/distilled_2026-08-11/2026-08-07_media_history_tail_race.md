# media history 尾行校验并发竞态

- 日期：2026-08-07
- 任务：验证 x3-media 任务 `20260807-190244-c3e6` 的 history 追加结果
- 现象：用 `Get-Content -Tail 1` 断言最后一行必须属于当前 task，因其他并发 worker 随后追加记录而误报 `history mismatch`。
- 根因：`history.jsonl` 是多 worker 共享追加日志；当前任务记录存在不代表它仍是物理尾行。
- 处理：改为在 history 全文中按 `task_id` 精确搜索并解析匹配行，不再假设当前 worker 的记录位于最后一行。
- 状态：open
