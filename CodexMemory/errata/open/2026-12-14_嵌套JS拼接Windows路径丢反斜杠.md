# 嵌套JS拼接Windows路径丢反斜杠

- 日期：2026-12-14
- 现象：Set-Location路径不正确
- 根因：字符串嵌入eval二次转义
- 处理：运行时取路径或直接传workdir
- 状态：已修正
