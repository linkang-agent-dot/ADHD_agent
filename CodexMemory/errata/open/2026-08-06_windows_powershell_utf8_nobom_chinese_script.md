# Windows PowerShell 误读 UTF-8 无 BOM 脚本中的中文路径

- 日期：2026-08-06
- 任务：至尊 Demo 单文件构建
- 现象：用 `powershell -File` 执行 UTF-8 无 BOM 的构建脚本后，中文文件名被按 ANSI 解码成乱码，后续读写路径连续失败；脚本又未 fail-fast，命令最终仍返回 0。
- 根因：Windows PowerShell 5 对无 BOM `.ps1` 的默认编码与 PowerShell 7 不同，同时首个 `Get-Content` 未指定 `-ErrorAction Stop`。
- 处理：含中文字面量的 UTF-8 无 BOM 脚本统一用 `pwsh -File`；关键输入读取添加 `-ErrorAction Stop`。
- 状态：open，待构建脚本复跑成功。


- 再犯 2026-08-13：检查 Unity Editor.log 文件头时使用 Get-Content -Encoding Byte，参数转换失败

- 再犯 2026-08-17：在本机查询C盘容量时 Get-Volume 无法加载 Microsoft.Windows.Storage.Core

- 再犯 2026-11-04：辅助msgid统计漏首行，报3222，独立复核实为3223；零同号冲突结论不变。

- 再犯 2026-11-12：上传与HTTP200成功，线上整体SHA比较失败。

- 再犯 2026-11-17：AWM任务20261117-124627-5683ed同步成功但run.ps1被远端Restricted策略拒绝
