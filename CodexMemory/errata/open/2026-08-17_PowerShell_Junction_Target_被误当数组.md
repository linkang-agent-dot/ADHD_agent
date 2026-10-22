# PowerShell Junction Target 被误当数组

- 日期：2026-08-17
- 现象：用 link.Target[0] 创建 junction 时只取到字符 C，18 次报 target 非绝对路径
- 根因：本机 FileSystemInfo.Target 返回 string 而非 string[]，下标访问取首字符
- 处理：对 Target 直接强转 [string] 并先 Test-Path，再创建 junction
- 状态：已修正
