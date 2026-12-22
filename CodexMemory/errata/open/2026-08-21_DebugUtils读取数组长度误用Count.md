# DebugUtils读取数组长度误用Count

- 日期：2026-08-21
- 现象：CItemObtain.Value运行时为System.Int32[]，eval读取.Count报MissingMemberException。
- 根因：把配置数组当List使用。
- 处理：运行时反射查询数组长度统一使用.Length；完整值直接读取Value序列化。
- 状态：已修正

- 再犯 2026-09-01：eval读取CChainPack.PackList.Count时报MissingMemberException，实际字段是System.Int32[]
