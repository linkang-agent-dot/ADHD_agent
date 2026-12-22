# PowerShell循环拼client.py eval表达式引号被错误转义

- 日期：2026-08-12
- 现象：在ForEach-Object中用反斜杠转义双引号拼Unity表达式，argparse收到拆开的UIRoot参数并连续报unrecognized arguments。
- 根因：PowerShell不以反斜杠转义双引号，构造的--code参数在传给Python前已被错误拆词。
- 处理：将表达式先赋给变量，内部字符串使用单引号，随后把整个变量作为一个--code参数传入；循环失败属于同一命令批次，立即停止旧写法。
- 状态：open

- 再犯 2026-08-12：从 Unity client 根目录执行 editor_reload.py status 时误传 --project-path，CLI 报 unrecognized arguments

- 再犯 2026-08-12：把 eval --code 与 recompile 串行执行时，PowerShell 将 C# 字符串引号拆坏，eval 报 unrecognized arguments；随后 recompile 独立执行成功。

- 再犯 2026-08-12：打包脚本提示 unrecognized arguments，后续误读了旧 final 文件时间

- 再犯 2026-08-13：再次把 Select-Object -First 误写成 Select-Object-First，引发后续 Unity 句柄空值连锁报错。

- 再犯 2026-08-13：读取LocalizationMgr值时--code被拆分，client.py报unrecognized arguments

- 再犯 2026-08-17：Assembly.LoadFrom反射表达式经--command传入时被PowerShell拆成多个unrecognized arguments

- 再犯 2026-08-17：GetMeta activity 表达式被argparse拆成额外参数

- 再犯 2026-08-18：client.py eval 直接跟表达式被 argparse 拒绝

- 再犯 2026-08-19：循环调用client.py eval时，UIRoot表达式被argparse拆成额外参数并连续报unrecognized arguments

- 再犯 2026-08-19：GetMeta activity 表达式被 shell 拆成额外参数，client.py 报 unrecognized arguments

- 再犯 2026-08-19：client.py eval 收到 activity 后半段作为额外参数，argparse 报 unrecognized arguments

- 再犯 2026-08-19：--code里的GetMeta字符串被PowerShell拆成额外参数，client.py报unrecognized arguments

- 再犯 2026-08-20：AssetPathToGUID 的 --code 表达式用反斜杠转义双引号后，argparse 把资源路径识别为额外参数。

- 再犯 2026-08-20：执行 client.py recompile --timeout 180 被 argparse 拒绝为 unrecognized arguments

- 再犯 2026-08-21：client.py eval 的中文绝对路径被 PowerShell 拆成额外参数

- 再犯 2026-08-21：PowerShell 调 client.py eval 时误用反斜杠转义双引号，argparse 将 C# 表达式拆成多参数

- 再犯 2026-08-26：client.py eval --code 中直接拼CaptureScreenshot双引号路径，argparse报unrecognized arguments。
