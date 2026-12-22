# AWM logs带json参数仍需识别实际日志格式

- 日期：2026-11-21
- 现象：awm logs job --tail 40 --json退出0，但对stdout整段json.loads报JSONDecodeError。
- 根因：当前CLI logs输出实际为带前缀文本，不保证整段JSON对象；help列json参数不等于该命令输出已结构化。
- 处理：先尝试解析再按文本日志逐行提取START_NATIVE和包含id/captured的JSON事件，仅显示本轮联合job白名单字段，不回显原始日志。
- 状态：已修正
