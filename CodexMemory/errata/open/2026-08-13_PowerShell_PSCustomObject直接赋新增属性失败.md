# PowerShell PSCustomObject直接赋新增属性失败

- 日期：2026-08-13
- 现象：更新nodes.resolved时向原本没有image属性的PSCustomObject直接赋值，触发property cannot be found，但脚本仍继续写盘。
- 根因：ConvertFrom-Json得到的对象不能通过普通赋值新增不存在的属性。
- 处理：写前重新读取当前文件；新增属性统一用Add-Member -NotePropertyName -Force，完成后逐节点断言。
- 状态：已修正
