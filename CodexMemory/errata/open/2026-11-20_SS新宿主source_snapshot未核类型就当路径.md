# SS新宿主source_snapshot未核类型就当路径

- 日期：2026-11-20
- 现象：把V13 input.source_snapshot列表传Path触发TypeError
- 根因：沿用旧schema单路径假设，读取前未核形状
- 处理：先读列表元素形状及路径/SHA映射，再按冻结源实际字段适配；不改变源input
- 状态：已修正
