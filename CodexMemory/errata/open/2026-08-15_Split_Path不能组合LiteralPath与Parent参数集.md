# Split-Path不能组合LiteralPath与Parent参数集

- 日期：2026-08-15
- 任务：列出即梦最终成片目录
- 现象：Split-Path -LiteralPath path -Parent报参数集无法解析
- 根因：当前PowerShell的Split-Path参数集中Parent不能与LiteralPath组合
- 处理：改用Split-Path -Path path -Parent；完整视频解码验证本身已通过
- 状态：已修正
- 强制新建理由：true
