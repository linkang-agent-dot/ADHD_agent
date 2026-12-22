# 对话中断导致媒体任务遗留假 running

- 日期：2026-08-07
- 任务：凌霜至尊互动第一、二层正式视频
- 现象：两个 media-worker 在任务 JSON 写入 `running` 后因连续 turn abort 消失；`list_agents` 只剩 root，task 无 saved_to、无 backend、history 无记录，用户追问进度时仍显示 running。
- 根因：媒体任务派发与用户连续中断重叠，worker 生命周期终止，但任务状态没有终态回写；主对话仅看 JSON 会误以为仍在生成。
- 修正：恢复时同时核对 `list_agents + task.result + history.jsonl`；满足“无活跃 worker、saved_to 空、history 无 task_id”三项时，使用原 task_id 重置 pending、retry_count+1，并立即重派 worker。
- 状态：已按原 task_id 恢复重派。

- 再犯 2026-08-12：worker接管后先标running并通读多份长协议，GRFal网页长期0 running且server_task_id为空

- 归档 2026-08-12：已由基建修复（worker submit-first(Codex自修)），详见 CodexMemory\FIXLOG.md

- 再犯 2026-08-25：中断 media-worker 后按早先读取的 running 状态尝试 apply_patch 标 failed；worker 已在中断边界写成 success，补丁因上下文不匹配失败。

- 再犯 2026-11-03：3733关闭前只读状态查询遇10053，worker返回replayed=false
