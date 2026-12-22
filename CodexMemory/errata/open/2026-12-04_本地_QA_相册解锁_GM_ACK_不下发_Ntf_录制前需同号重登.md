# 本地 QA 相册解锁 GM ACK 不下发 Ntf，录制前需同号重登

- 日期：2026-12-04
- 现象：3080 的 GM ACK 已解锁角色 1008 和相册 1077，但客户端在当前会话继续等待，最终超时。
- 根因：GMUnlockFunction 写服务端 Data 和事件但不下发 UpdateFunctionUnlockNtf。
- 处理：核 ACK 后先退出并还原偏好，再使用同 QA nonce 重登确认真实客户端可见入口，再录制。不用本地伪造解锁状态。
- 状态：已修正
