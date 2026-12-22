# Unity MCP强制刷新在PlayMode切换期超时

- 日期：2026-08-27
- 现象：refresh_unity已触发资产刷新，但wait_for_ready返回refresh_timeout_waiting_for_ready。
- 根因：编辑器处于PlayMode transition且状态曾过期，刷新能够触发但无法在工具等待窗内达到ready。
- 处理：不要重复触发刷新；先读editor state和console确认是否已完成，再等待现有PlayMode稳定，必要时仅停止Play后刷新。
- 状态：已修正

- 再犯 2026-08-28：refresh_unity已触发资源刷新但返回refresh_timeout_waiting_for_ready
