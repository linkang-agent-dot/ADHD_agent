# 本机PowerShell未暴露make命令需用官方recipe等价入口

- 日期：2026-11-06
- 现象：只读核查server make g环境时make --version提示命令不存在，dotnet 8.0.419可用
- 根因：Makefile存在不等于当前PowerShell PATH包含make；需先shutil.which或Get-Command确认后再调用
- 处理：已读server/Makefile g recipe；报告给出dotnet run --project server/Tools/ProtogenCli/ProtogenCli.csproj -v q -- client绝对路径等价官方命令，不安装工具不运行生成器
- 状态：已修正
