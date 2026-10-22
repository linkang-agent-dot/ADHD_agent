# GitLab MR 中文标题更新误用表单 Body

- 日期：2026-08-27
- 现象：MR 创建成功后，PUT 更新中文标题返回 at least one parameter must be provided。
- 根因：已知该 GitLab 中文标题更新需 JSON PUT，却使用了默认 form body，服务端未解析到 title。
- 处理：先查询 source_branch 找回已创建 MR，再以 ConvertTo-Json + application/json;charset=utf-8 执行 PUT 并复核标题。
- 状态：已修正
