# Git凭据password不能当GitLab API Token

- 日期：2026-08-21
- 现象：git credential fill 返回的 password 用 PRIVATE-TOKEN 调 /api/v4/user 得到 401，且 PowerShell 非终止错误后仍输出空 API_OK
- 根因：Git传输凭据与GitLab API token不是同一认证语义；未加 ErrorAction Stop 导致失败后继续
- 处理：不再复用Git credential做API；改查正式token来源或用已登录GitLab会话，并对Invoke-RestMethod加 ErrorAction Stop
- 状态：已修正

- 再犯 2026-08-27：创建gdconfig dev MR时前序API失败后脚本继续用空iid调用PUT，返回404

- 再犯 2026-09-01：当前进程GITLAB_TAP4FUN_TOKEN为空，首次权限探测停止

- 再犯 2026-09-01：当前 PowerShell 的 GITLAB_TAP4FUN_TOKEN 为空，MR API 预检返回 TOKEN_MISSING

- 再犯 2026-11-03：GitLab raw接口返回LFS指针，lfs=true仍为指针；LFS batch用PRIVATE-TOKEN返回401。

- 再犯 2026-11-20：GitLab user身份断言把linkang1021当username，实际API返回username=linkang id=1021

- 再犯 2026-11-22：主线程直接调用gitlab_mr.py show，返回缺GITLAB_TAP4FUN_TOKEN

- 再犯 2026-11-23：按token/password关键词排除行仍回显了curl -u中的认证示例

- 再犯 2026-12-03：x3_mr_effect_check.py 在 PowerShell 进程直接执行时 KeyError GITLAB_TAP4FUN_TOKEN

- 再犯 2026-12-11：读取 X3 MR API 返回 404 Project Not Found，但 SSH 可以正常读取远端仓。
