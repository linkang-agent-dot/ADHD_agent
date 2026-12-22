# ReloadGameServer成功但验收正则误判

- 日期：2026-08-21
- 现象：telnet 返回 errCode=0 和 reload game server finished，脚本只匹配 success 或 Reload Finished，错误exit1
- 根因：验收标记没有覆盖服务端真实返回文案
- 处理：以 errCode=0 且 reload game server finished 为成功条件，并继续用运行时配置值反查
- 状态：已修正

- 再犯 2026-08-28：ReloadGameServer日志显示reload[17] success，随后26080连接被拒绝
