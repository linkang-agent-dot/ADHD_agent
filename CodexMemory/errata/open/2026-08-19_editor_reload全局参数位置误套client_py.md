# editor_reload全局参数位置误套client.py

- 日期：2026-08-19
- 现象：把--project放在editor_reload.py子命令前，CLI将工程路径误识别为cmd并报invalid choice
- 根因：client.py与editor_reload.py的参数解析位置不同；文档示例要求editor_reload.py status --project，而不是全局参数前置
- 处理：固定使用 python editor_reload.py status --project <工程子串>，调用前按当前脚本--help或文档示例核对
- 状态：已修正

- 再犯 2026-08-28：status --project传Windows反斜杠路径，发现的project_path是正斜杠且带Assets，匹配失败
