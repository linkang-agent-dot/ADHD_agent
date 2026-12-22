# Playwright route回调默认参数会被Request位置参数覆盖

- 日期：2026-11-20
- 现象：新分卷专项lambda route,text=raw收到第二个Request，fulfill把Request当正文导致超时。
- 根因：Playwright按回调签名传route和request，默认参数不是可靠闭包捕获。
- 处理：使用仅一个route形参的命名闭包；专测重跑且回执记录测试脚本SHA，交付target仍绑定主页面/媒体/新分卷入口，测试工具本身不冒充UI源。
- 状态：已修正
