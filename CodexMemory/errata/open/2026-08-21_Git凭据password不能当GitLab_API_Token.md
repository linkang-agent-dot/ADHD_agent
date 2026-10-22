# Git凭据password不能当GitLab API Token

- 日期：2026-08-21
- 现象：git credential fill 返回的 password 用 PRIVATE-TOKEN 调 /api/v4/user 得到 401，且 PowerShell 非终止错误后仍输出空 API_OK
- 根因：Git传输凭据与GitLab API token不是同一认证语义；未加 ErrorAction Stop 导致失败后继续
- 处理：不再复用Git credential做API；改查正式token来源或用已登录GitLab会话，并对Invoke-RestMethod加 ErrorAction Stop
- 状态：已修正

- 再犯 2026-08-27：创建gdconfig dev MR时前序API失败后脚本继续用空iid调用PUT，返回404
