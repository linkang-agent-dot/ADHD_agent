# 音量回执含numpy float32不能序列化JSON

- 日期：2026-11-13
- 现象：逐短语响度混音已输出mp4，但写JSON回执时报float32 is not JSON serializable。
- 根因：复用响度函数返回numpy标量，未转内建float就存回执。
- 处理：回执数值显式float转换后重跑混音和回执，原v1保留，验证v1.1输出。
- 状态：已修正

- 再犯 2026-11-19：只读矩形测量json.dumps遇int64无法序列化
