# QA登出后退出Play校验需允许零UID

- 日期：2026-11-13
- 现象：成功GMLogout后PlayerID已清零，旧守卫拒绝退Play
- 根因：守卫假定登出后仍保留登录UID
- 处理：仅允许零或本次QA，并同时校验本次唯一UDID，再退出Play
- 状态：已修正

- 再犯 2026-12-08：2690 Play 已启动且一次性 QA UUID 匹配，但 UID 与 Logic.G.ServerID 均为0，脚本的预登录服务ID门拦住了原生创建角色按钮
