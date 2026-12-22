# GRFal check-task 安全失败覆盖已落盘返图

- 日期：2026-08-12
- 现象：媒体 worker 仅依据 /api/tasks/<id> 与 check-task 返回的 safety-failed envelope 判定无返图；用户指出精确结果 ID 后，才在 /api/outputs 与 /api/output/meta 找到两张已成功落盘的 720x1280 图片。
- 根因：GRFal 异步生成的输出先成功登记到 outputs/meta，随后任务 result 被迟到的安全策略失败 envelope 覆盖；worker 没有在失败终态前交叉查询 outputs 时间窗和 output meta，也未打开任务中心核对。
- 处理：精确按结果 ID 反查任务中心，下载两张候选到返图台账和 output_dir，实测并 view_image，修正 task 为 success；今后 check-task 报 safety failed 也必须按 server task 创建/完成时间窗查询 /api/outputs，并用 /api/output/meta 对 prompt/media/server_task_id，确认无返图后才能写 failed。
- 状态：open

- 再犯 2026-08-12：双参考三路任务中，worker 报首轮拥堵/安全拦截，但用户指出 UI result 1786501893.789671-0 已出图。

- 再犯 2026-08-12：仅用Test-Path探测GRFal脚本路径时因命令文本含后端签名被PreToolUse拦截

- 归档 2026-08-12：已由基建修复（grfal_rescue+§9.4），详见 CodexMemory\FIXLOG.md

- 再犯 2026-08-28：规格修正任务未调用后端，worker仅凭前一轮gpt返回720x1280就断言再次生成必挂；但同后端历史任务20260827-202028-f0f6已实证返回1360x2048。

- 再犯 2026-11-09：media-worker按现有grfal_rescue.py任务ID抢救，旧/api/async/status返回410 Gone。
