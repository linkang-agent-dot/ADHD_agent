# 递归扫描整个 TEMP 为找截图触发无权限目录噪音

- 日期：2026-08-10
- 任务：定位 X3 海妖皮肤美需 HTML 的验证截图
- 现象：`Get-ChildItem $env:TEMP -Recurse` 虽找到目标截图并最终 exit 0，但扫描到 `tmpaelog3cq` 时报告 Access denied。
- 根因：已知验证目录仍对整个 TEMP 做递归搜索，扩大了无关权限面。
- 处理：后续直接复用已知 isolate 绝对路径，或只枚举 TEMP 第一层的 `x3_siren_artbrief_verify_*` 目录，不再递归全 TEMP。
- 状态：open

- 再犯 2026-09-01：普通权限下执行fsutil volume diskfree C盘返回Access is denied
