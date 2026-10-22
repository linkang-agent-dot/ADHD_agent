# 嵌套 PowerShell 导致中文路径乱码

- 日期：2026-08-07
- 任务：向 58MB 自包含 HTML 写入凌霜六格结构
- 现象：把 Unicode 脚本通过管道交给第二个 `powershell -Command -` 后，中文路径变成乱码，所有 ReadAllBytes 失败。
- 根因：当前 shell 到嵌套 Windows PowerShell 的管道编码不一致。
- 处理：不再二次启动 PowerShell，直接在当前 shell 中执行同一段机械替换；写回成功并复核 HTML 结构。
- 状态：open

