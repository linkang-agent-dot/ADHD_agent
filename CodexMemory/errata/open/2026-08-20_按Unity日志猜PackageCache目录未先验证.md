# 按Unity日志猜PackageCache目录未先验证

- 日期：2026-08-20
- 现象：直接使用日志中的PackageCache哈希路径读取MCP源码，目录已变化导致Select-String找不到文件
- 根因：未按非工作区可选路径先Test-Path或rg --files验证存在
- 处理：先rg --files client/Library/PackageCache按文件名定位当前真实路径，再读取接口
- 状态：已修正

- 再犯 2026-08-25：rg 同时搜索 Display_Video.asset 和猜测的 DisplayKey\\Path_UI.asset，后者不存在导致 os error 2

- 再犯 2026-11-24：ProtogenCli的csproj声明链接ProtogenCore，但直接Select-String读WT源文件时不存在
