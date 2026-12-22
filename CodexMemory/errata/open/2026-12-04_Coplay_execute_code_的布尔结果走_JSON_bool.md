# Coplay execute_code 的布尔结果走 JSON bool

- 日期：2026-12-04
- 现象：QA 的 HUD 已就绪，但录制启动条件拿原生 JSON 布尔和字符串 True 比较而一直等待。
- 根因：ExecuteCode.SerializeResult 对 primitive 原样返回，只有某些脚本才显式返回字符串。
- 处理：检查实际工具返回形状，读布尔用 is True 或兼容两种已经观察到的形状，再启动有副作用的录制。
- 状态：已修正
