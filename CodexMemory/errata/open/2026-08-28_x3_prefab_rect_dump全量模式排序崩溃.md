# x3_prefab_rect_dump全量模式排序崩溃

- 日期：2026-08-28
- 现象：对UIMonopolyAchievementPkg.prefab不带grep运行x3_prefab_rect_dump.py时，sorted(rows, reverse=True)比较dict触发TypeError
- 根因：工具排序tuple在前置字段相同后落到dict字段，Python 3不可比较dict
- 处理：当前任务改用带--grep的窄查询或直接解析YAML；后续工具应显式key排序，避免dict参与比较
- 状态：已修正

- 再犯 2026-11-20：汇总脚本对no_replacement_source_audits直接set，因元素是dict报TypeError；未写最终核对产物、未改源。

- 再犯 2026-11-21：新批只读预检构造历史媒体时dict显式label与preview_image已有label重复而TypeError，未apply未发布
