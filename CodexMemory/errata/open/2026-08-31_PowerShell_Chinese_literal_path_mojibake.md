# PowerShell Chinese literal path mojibake

- 日期：2026-08-31
- 现象：Python could not open a KB script because the Chinese literal path was mojibaked by the shell command layer.
- 根因：Passed a Chinese absolute path directly through Windows PowerShell 5.1 command text.
- 处理：Resolve the script by ASCII root plus Get-ChildItem, then pass the resulting FullName object to Python.
- 状态：已修正

- 再犯 2026-09-03：调用 Python alpha bbox 分析时使用 python - <<'PY'，PowerShell 解析失败。

- 再犯 2026-10-30：准备执行Unity Builder时Python字符串中的D反斜杠x3被当作十六进制转义，脚本编译前退出

- 再犯 2026-11-09：只读分析视频时Pillow的d.text绘制时间标签，被GUI闸门按界面text修改拦截

- 再犯 2026-11-24：读取UIActv通配符路径报os error123

- 再犯 2026-11-25：csv.reader嵌套Path.open表达式SyntaxError

- 再犯 2026-12-03：Pass11 定向探查 Builder 与 ItemUnitView 误用星号路径，报 os error 123
