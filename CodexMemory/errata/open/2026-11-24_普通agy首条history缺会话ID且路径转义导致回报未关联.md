# 普通agy首条history缺会话ID且路径转义导致回报未关联

- 日期：2026-11-24
- 现象：真实普通窗口已返回pong，worker仍等待transcript确认
- 根因：首条history无conversationId，Windows路径在原生transcript双重转义，严格字符串比较未命中
- 处理：基于PID持有presence锁和真实transcript精确提示关联；比较归一化路径转义；恢复只观察processing不重放，记录最小step避免重复路径匹配旧轮次
- 状态：已修正
