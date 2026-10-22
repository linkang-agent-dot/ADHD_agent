# PowerShell Add-Type内联C#需显式引用System.Drawing.Common

- 日期：2026-08-25
- 现象：补充System.Drawing.Common后仍因System.Private.Windows.GdiPlus/System.Private.Windows.Core等依赖缺失而编译失败
- 根因：PowerShell 7内联C#引用System.Drawing依赖链不完整，单补一个程序集不够
- 处理：停止用Add-Type内联C#做图像扫描，改用现有System.Drawing对象或已安装图像库；不继续追依赖链
- 状态：已修正
