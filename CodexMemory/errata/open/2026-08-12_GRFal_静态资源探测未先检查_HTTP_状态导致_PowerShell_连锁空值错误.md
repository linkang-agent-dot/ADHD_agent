# GRFal 静态资源探测未先检查 HTTP 状态导致 PowerShell 连锁空值错误

- 日期：2026-08-12
- 现象：Invoke-WebRequest 请求带 Bearer 的 /umi.57f1d891.js 返回 404 后，后续仍访问空响应对象，产生多条 null 错误；随后按 UI/API 路由继续排查。
- 根因：误把登录页引用的前端静态路径当作当前后端可直接提供的资源，且命令未用 try/catch 在首次 HTTP 异常处截断。
- 处理：后续所有 GRFal 端点探测先用 try/catch 只记录 status/location/body 摘要；只有请求成功才解析 Content/Headers。状态：已修正。
- 状态：open

- 再犯 2026-08-31：Invoke-WebRequest响应头Content-Length为String[]，转Double报错
