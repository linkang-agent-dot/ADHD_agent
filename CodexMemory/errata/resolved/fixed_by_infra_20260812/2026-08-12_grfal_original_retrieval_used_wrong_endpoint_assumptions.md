# GRFal 原图定位时错误假设日志权限与任务列表上限

- 日期：2026-08-12
- 任务：从 GRFal 直接下载用户点名的赛米拉成功卡面原图。
- 现象：先调用日志接口但当前 token 缺少 `grfal:logs:read` 返回 403；随后请求 `/api/tasks?limit=500`，超过接口允许的最大值 200；又错误探测了不存在的 `/openapi.json` 路由。
- 根因：未先用低权限任务列表接口验证数据边界，直接猜测日志权限和分页上限。
- 处理：改用带现有 bearer token 的只读 `/api/tasks?limit=200` 与 `/api/tasks/{task_id}`；后续严格遵守 limit≤200，不触发重新认证、不重复生成。
- 状态：已修正

- 归档 2026-08-12：已由基建修复（grfal_rescue+§9.4），详见 CodexMemory\FIXLOG.md

- 再犯 2026-08-20：为核对用户点名结果 ID 尝试读取 /openapi.json，返回 404 Not Found
