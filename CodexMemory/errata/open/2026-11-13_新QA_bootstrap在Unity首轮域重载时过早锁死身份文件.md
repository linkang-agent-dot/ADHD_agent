# 新QA bootstrap在Unity首轮域重载时过早锁死身份文件

- 日期：2026-11-13
- 现象：首个只读桥请求WinError10053，尚未登录但预先创建qa.json使one-shot标记无法重试
- 根因：只读请求未用Bridge重连，且将身份分配等同登录成功
- 处理：只读请求允许幂等重连；uid0复用同一UDID，已登录UID拒绝重复boot；副作用请求仍不自动重发
- 状态：已修正

- 再犯 2026-11-13：rec.start子进程连接6401后，原Bridge下一次send WinError10053
