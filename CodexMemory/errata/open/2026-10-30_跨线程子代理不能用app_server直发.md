# 跨线程子代理不能用app-server直发

- 日期：2026-10-30
- 现象：向01a18877子代理用send_message_to_thread返回direct app-server input is not allowed
- 根因：未先识别目标multi-agent v2子代理类型
- 处理：不重试队列绕过；改用已知canonical collaboration接口，未知时仅读取已有持久化交接
- 状态：已修正
