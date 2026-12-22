# GitLab API 环境变量在当前 Codex 运行时未加载

- 日期：2026-08-06
- 任务：为航海奖励随机修复创建 target=dev 的 MR。
- 现象：`$env:GITLAB_TAP4FUN_TOKEN` 为空，无法调用 GitLab API。
- 根因：知识库记录该 PAT 已持久化，但当前托管 PowerShell 会话未继承该用户环境变量。
- 处理：不读取或复制明文凭据，改用已认证 SSH 通道的 GitLab push option 创建 MR。
- 状态：open。

- 再犯 2026-08-13：两个feature分支推送完成后尝试通过GitLab API创建目标dev的MR，发现GITLAB_TAP4FUN_TOKEN为空。

- 再犯 2026-08-18：推送客户端 feature 后直接调用 GitLab API 建 MR，当前进程未注入 GITLAB_TAP4FUN_TOKEN，调用立刻失败

- 再犯 2026-08-19：分支推送成功后直接尝试 GitLab API 创建 MR，当前 Codex 进程未设置 GITLAB_TAP4FUN_TOKEN，调用在发请求前失败。

- 再犯 2026-08-19：分支已推送，调用GitLab API建MR时只检查$env:GITLAB_TAP4FUN_TOKEN，当前进程为空而失败。

- 再犯 2026-08-20：审计 X3 worktree MR 状态时环境变量 GITLAB_TAP4FUN_TOKEN 为空，API 查询无法执行

- 再犯 2026-08-20：直接读取 GITLAB_TAP4FUN_TOKEN 查询 MR，当前会话环境变量为空导致命令失败。

- 再犯 2026-08-20：创建 gdconfig MR 前检查发现 GITLAB_TAP4FUN_TOKEN 未注入，API 请求无法按标准变量发起

- 再犯 2026-08-26：当前进程 GITLAB_TAP4FUN_TOKEN 为空，首次 API 预检误报 token missing。

- 再犯 2026-08-27：MR前首次只检查env:GITLAB_TAP4FUN_TOKEN，返回空

- 再犯 2026-10-30：读取MR成功，但personal_access_tokens/self返回404
