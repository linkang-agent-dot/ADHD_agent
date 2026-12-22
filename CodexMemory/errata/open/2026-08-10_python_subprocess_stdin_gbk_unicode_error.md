# Python 向 Node stdin 写入中文/Emoji 时使用 GBK 失败

- 日期：2026-08-10
- 场景：剥离 data URI 后将 HTML 脚本交给 `node --check -`。
- 现象：Python `subprocess.run(..., text=True)` 的 writer thread 报 GBK 无法编码锁形 Emoji，随后子进程超时。
- 原因：Windows 默认文本编码为 GBK；脚本含 Emoji，且未显式指定 subprocess 编码。
- 修正：`subprocess.run` 显式传 `encoding='utf-8'`；同时先打印剥离前后长度，确认 data URI 确实被缩短后再启动 Node。
- 防复发：Windows 下跨进程传递非 ASCII 文本，始终显式指定 UTF-8。

- 再犯 2026-10-30：捕获verify_transparency输出后print触发UnicodeEncodeError

- 再犯 2026-11-09：轮询响应含Unicode替代符，打印到GBK控制台报UnicodeEncodeError，响应已落盘
