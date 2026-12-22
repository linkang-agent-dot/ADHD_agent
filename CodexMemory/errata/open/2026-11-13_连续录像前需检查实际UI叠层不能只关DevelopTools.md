# 连续录像前需检查实际UI叠层不能只关DevelopTools

- 日期：2026-11-13
- 现象：01/02初片有UIGMButton和检疫NPC气泡，手动卡标题被遮，独立亲看拒收；产品ACK与布局正常。
- 根因：DevelopTools禁用只关FPS，GM是独立Loading层UIGMButton；UIQuarantineDialog可能IsActive与实际根显示不一致，按IsActive检查漏了残留。
- 处理：先读实际Text父链确认对象，原生instant Dismiss/Hide并保存根active状态后隐藏残留；去掉同步PNG watcher，再录新文件保留旧片并标废弃。
- 状态：已修正
