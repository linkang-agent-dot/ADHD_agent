# 建新QA只清FastLoginKey漏清LoginFlag

- 日期：2026-11-23
- 现象：4078新QA登录返回1001008，删除FastLoginKey后既有LoginFlag仍为非零，触发服务端flagSecret校验
- 根因：手工拆清登录偏好没有调用游戏已有ClearFastLoginFlags整体方法
- 处理：调用Utils.M.ClearFastLoginFlags统一清理再重试真实Login；原注册表已完整备份供还原
- 状态：已修正

- 再犯 2026-11-25：清FastLoginKey及ID后新QA仍1001008
