# 近周工作扫描不能只读 Codex event_msg.user_message

- 日期：2026-12-16
- 现象：初扫只统计到 Claude 和 Agy 的指令
- 根因：本机新版会话使用 response_item.message.user，旧事件格式缺失
- 处理：补查本人 history.jsonl 时间范围并与实际产物对照，统计仅作抽样
- 状态：已修正
