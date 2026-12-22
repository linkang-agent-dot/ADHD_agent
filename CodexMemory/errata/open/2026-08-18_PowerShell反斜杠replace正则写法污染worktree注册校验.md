# PowerShell反斜杠replace正则写法污染worktree注册校验

- 日期：2026-08-18
- 现象：使用replace运算符配单个反斜杠转正斜杠触发大量Invalid regex，Registered被误判false；首次记录时参数文本又以短横线开头被argparse误识别
- 根因：PowerShell replace运算符左侧是正则，单反斜杠不是合法模式；errata参数值不应以短横线开头
- 处理：路径字符替换使用字符串Replace方法；errata文本参数不用短横线开头
- 状态：已修正

- 再犯 2026-08-19：worktree删除前注册校验使用 -replace 反斜杠，正则模式无效并在首个删除前退出

- 再犯 2026-08-20：worktree 清理复查用 -replace 转换反斜杠时正则模式无效，产生多条 InvalidOperation

- 再犯 2026-09-01：rg 报 regex parse error: unclosed group
