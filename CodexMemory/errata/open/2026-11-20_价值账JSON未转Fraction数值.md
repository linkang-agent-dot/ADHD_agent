# 价值账JSON未转Fraction数值

- 日期：2026-11-20
- 现象：期望值精确计算成功但导出JSON报Fraction不可序列化
- 根因：before_boxes仍含Fraction，只有最终expectation做了浮点转换
- 处理：序列化边界逐项转换成数值；计算过程保留Fraction避免概率误差
- 状态：已修正
