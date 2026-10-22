# 停止GameServer后空进程校验返回非零

- 日期：2026-08-12
- 任务：释放DLL锁并编译纪念卡服务端GM
- 现象：三个目标进程均已停止，末尾Get-Process未找到任何对象导致整体命令exit1
- 根因：PowerShell将预期的空结果/进程不存在作为非终止错误影响LASTEXITCODE展示
- 处理：以CIM前置清单和后置无进程为成功证据；后续校验使用SilentlyContinue并显式输出布尔值
- 状态：open
- 强制新建理由：true
