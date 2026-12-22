# 服务端REPL顶层await未实测不能直接套用

- 日期：2026-11-13
- 现象：Center65原生Ark方案顶层await在实际REPL编译CS0103，未发出任何部署请求
- 根因：将Roslyn脚本一般能力外推到当前TelnetModule ContinueWith实现，未先确认本版顶层await语法边界
- 处理：保留失败历史，改用现役AsyncJobModule.RunJobAsync<string>包Func<Task<string>>，只内层await，原生RPC不中断主线程，并逐项journal验收；v2待root执行验证
- 状态：已修正
