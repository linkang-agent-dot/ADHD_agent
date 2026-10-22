# Python 输出 UI 脚本文本时 GBK 无法编码箭头字符

- 日期：2026-08-10
- 场景：剥离大体积 data URI 后打印纪念卡 Demo 的 JavaScript 逻辑用于界面终审。
- 现象：Python stdout 遇到 `⇄` 字符时报 `UnicodeEncodeError: gbk`。
- 原因：Windows 控制台默认 GBK，源码含不在 GBK 编码范围内的 UI 符号。
- 修正：脚本入口执行 `sys.stdout.reconfigure(encoding='utf-8')` 后再输出。
- 防复发：凡读取并打印前端/本地化源码，默认把 Python stdout/stderr 配成 UTF-8。
