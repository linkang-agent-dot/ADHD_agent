# 失败业务Ack未开放GetState重试导致界面无恢复入口

- 日期：2026-11-25
- 现象：Roll/Recover失败Ack后待请求清空且未同步，CanRetry为false，UI按钮全灰
- 根因：只处理释放mutation，没有显式设置状态读取可重试态
- 处理：失败Ack丢弃被拒包并设mReadRetryable=true；红测命中恢复入口断言，修复后13例113断言全绿，Roll/Recover均覆盖不重发拒绝包和新请求水位
- 状态：已修正
