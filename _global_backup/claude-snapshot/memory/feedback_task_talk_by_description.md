---
name: feedback_task_talk_by_description
description: 跟用户聊活动任务时只说任务描述（如「海妖集结」「使用高级木板」），不报 TaskType 编号/行 ID
metadata:
  node_type: memory
  type: feedback
  originSessionId: b0076eba-e325-434c-a314-a103b9bbb2fb
  modified: 2026-10-20T06:42:12.514Z
---

和用户讨论任务（任务池、积分、删改）时，直接用任务描述称呼，不在正文里挂 TaskType 编号（4003/1100…）或行 ID。

**Why:** 用户 10-20 在公会远航赛任务讨论中明说「你这种跟我聊任务都直接说任务描述就行」——编号对用户是噪音，要回查才知道是什么。

**How to apply:** 回复/表格的「任务」列只写描述；编号只留在脚本、配置注释、MR 描述这类给程序/接手人的地方。同理适用于道具（说道具名不说 ID）。关联 [[feedback_plain_language]]。
