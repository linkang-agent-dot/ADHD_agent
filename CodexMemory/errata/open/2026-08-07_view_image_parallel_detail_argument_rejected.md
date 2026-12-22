# 并行 view_image 的 detail 参数被拒

- 日期：2026-08-07
- 任务：检查赛米拉海盗船长两张现成主稿
- 现象：通过 `functions.exec` 并行调用两次 `view_image` 时，即使传入字符串 `detail:"original"` 仍被工具拒绝。
- 根因：当前嵌套调用包装对该参数的校验异常或并行转发不兼容。
- 处理：拆成单次调用并省略 detail，使用默认高精度查看；不重复同一失败调用。
- 状态：open

- 再犯 2026-08-28：view_image 调用被拒绝，只支持 high 或 original

- 再犯 2026-11-19：safe capture返回safe=false image=null，后续view_image仍读取同名路径失败
