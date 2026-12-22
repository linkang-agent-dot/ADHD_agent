# MCP stdio helper 被 Windows PowerShell 5 误执行

- 日期：2026-08-11
- 任务：X3 纪念卡升级 UI Unity MCP 验证
- 现象：用 `powershell -File mcp_stdio_call.ps1` 调 helper 时，`ProcessStartInfo.ArgumentList` 为 null，脚本在初始化参数阶段失败。
- 根因：helper 使用较新 PowerShell/.NET API，Windows PowerShell 5 不支持；当前终端本身是 pwsh，却被显式降级启动了 `powershell.exe`。
- 处理：直接在当前 pwsh 中用调用运算符执行脚本，或显式使用 `pwsh -File`，不再用 `powershell -File`。
- 状态：已修正

- 再犯 2026-08-12：PowerShell统计mipmapEnabled时对空匹配直接调用Trim，导致重复空值异常和噪声输出

- 再犯 2026-08-13：在 Windows PowerShell 5 执行时 ProcessStartInfo.ArgumentList 为 null，脚本第13行失败

- 再犯 2026-08-13：pwsh 7 执行 mcp_stdio_call.ps1 -ListTools 约53秒后退出1且无 stdout/stderr

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）

- 再犯 2026-08-17：运行态直接执行CActvOnline.I(102808).GroupId，返回MissingMember，无法读取配置行

- 再犯 2026-08-27：运行时UI射线取证代码调用Transform.GetHierarchyPath导致编译失败。
