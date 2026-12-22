# 误用 DebugUtils client.py 的 console 子命令

- 时间：2026-08-06
- 场景：恢复主 GameServer 后想复核 Unity Console 状态。
- 现象：`client.py console --help` 报 invalid choice；该客户端只有 ping/invoke/invoke-chain/describe/recompile/eval。
- 修正：Console 检查应使用技能文档指定的独立 Console/API 路由，而不是猜测 `client.py` 子命令。
- 教训：已知 CLI 能力以 `--help`/技能文档为准，不根据其他调试工具的命名类推子命令。

- 再犯 2026-08-12：10 次轮询脚本未能在 40 秒内得到有效结果，工具调用超时。

- 再犯 2026-08-17：client.py ping 超时后，同一 exec 中后续 UIActvVoyage 源码检索没有执行

- 再犯 2026-08-17：steps中传C:\路径时被冒号拆成参数C，Unity尝试读取client\C

- 再犯 2026-08-19：已查看全局 --help 后仍凭记忆使用 --expr，实际要求 --code

- 再犯 2026-08-19：调用client.py status报invalid choice。

- 再犯 2026-08-20：链式调用只保留最后一步并报目标类型或实例错误

- 再犯 2026-08-25：client.py describe --max-members 200 报 unrecognized arguments

- 再犯 2026-08-28：client.py invoke 报缺少 --type/--member

- 再犯 2026-08-31：同一复合命令里先 ping 遇 WinError 10054，后续 eval 虽返回 ok 但目标为 null，状态不可信。
