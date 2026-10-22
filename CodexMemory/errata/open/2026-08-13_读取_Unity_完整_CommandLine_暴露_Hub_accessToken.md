# 读取 Unity 完整 CommandLine 暴露 Hub accessToken

- 日期：2026-08-13
- 现象：为解析 Unity 项目路径直接输出 Win32_Process.CommandLine，参数中包含 Unity Hub 临时 accessToken。
- 根因：未先在 PowerShell 内对敏感参数脱敏，只考虑了项目路径解析。
- 处理：以后进程命令行只在脚本内提取白名单字段；任何输出前统一遮蔽 token/key/password/accessToken 参数，禁止直接 Select CommandLine。
- 状态：已修正
