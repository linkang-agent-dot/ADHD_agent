# 查DebugUtils文件时rg零匹配再报exit1

- 日期：2026-08-14
- 现象：在已验证路径内按文件名筛选，无匹配却让工具返回失败
- 根因：仍用 rg 的退出码表达是否命中，没有显式归一化
- 处理：后续此类可空检索改用 Get-ChildItem -ErrorAction SilentlyContinue 或 PowerShell Select-String 后显式输出 NONE
- 状态：已修正
