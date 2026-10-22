# 误判配置合并pending JSON顶层结构

- 日期：2026-08-24
- 现象：读取scripts/.merge_conflicts_pending.json时直接ExpandProperty conflicts报属性不存在
- 根因：未先读取当前JSON真实schema，沿用摘要中的结构猜测
- 处理：先读取顶层键与文件级对象结构，再按实际schema解析；后续所有共享状态文件read-before-use
- 状态：已修正
