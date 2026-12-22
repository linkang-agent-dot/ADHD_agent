# GameBoot私有字段反射漏BindingFlags

- 日期：2026-11-20
- 现象：内存设置测试服时GetField返回null，尚未改状态
- 根因：gameServerID实际为private序列化字段，使用默认public反射
- 处理：按已读源码指定Instance|Public|NonPublic，继续使用内存值不保存场景
- 状态：已修正
