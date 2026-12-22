# 运行验收滚动前未核实现役LoopScroll组件

- 日期：2026-10-30
- 现象：补录阶段列表用Unity ScrollRect找不到滚动组件
- 根因：复用UIActvTaskTemplate使用LoopVerticalScrollRect，误猜标准ScrollRect且混入未经验证TFW路径
- 处理：先读实际组件类型、totalCount和公开ScrollToCellWithinTime签名；只对9行列表滚动到第8号
- 状态：已修正
