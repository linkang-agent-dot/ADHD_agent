# APK原bundle比物化表大小多UnityRaw前缀

- 日期：2026-11-19
- 现象：原APK中noise bundle成员比物化表size多8字节，直接断言原成员大小相等失败
- 根因：APK保留UnityRaw前缀，物化索引统计UnityFS payload
- 处理：只在内存剥8字节对证payload大小；原成员原样保留且单文件仍小于4MiB；同时核同APK world prefab payload与当前原源逐字节相等
- 状态：已修正
