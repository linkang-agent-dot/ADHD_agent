# GitHub下载遇Windows吊销服务离线

- 日期：2026-11-17
- 现象：curl访问GitHub API失败CRYPT_E_REVOCATION_OFFLINE
- 根因：Schannel无法连接证书吊销检查服务，非GAMELAB鉴权问题
- 处理：先核curl支持ssl-revoke-best-effort，再保留证书链校验以best-effort重试
- 状态：已修正

- 再犯 2026-11-17：lua.org源码curl因CRYPT_E_REVOCATION_OFFLINE失败

- 再犯 2026-11-17：公开WOS图鉴curl遇CRYPT_E_REVOCATION_OFFLINE，Fandom返回403且web工具不可读取
