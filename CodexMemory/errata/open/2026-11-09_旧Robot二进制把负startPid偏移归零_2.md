# 旧Robot二进制把负startPid偏移归零

- 日期：2026-11-09
- 现象：已找到实际原因，前次归因为旧二进制差异不准确；REPL重定向stdin还触发Console.CursorTop异常，目标消息未消费。
- 根因：当前Program.cs第187行也有Math.Max(0,startPlayerID)，批量负offset不能定位低ID；交互REPL要求真实控制台。
- 处理：隔离.NET8 host复用既有Login用例，直接new Robot(16657)，明确EXPLICIT_LOGIN_OK并核GM6167及Mongo消息6→0；不改游戏源码。
- 状态：已修正
