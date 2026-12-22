# 还原DLL字节后Reload回执未代表运行时已恢复

- 日期：2026-11-23
- 现象：31文件和DLL SHA全对，Reload errCode0仅3ms，但QA GiftMeta仍候选MVID/helpertrue，最终门禁主动拦截交回
- 根因：待核Reload跳过/热更实例保留；同时检索又夹带未验证Module/GameService路径
- 处理：不交回；按真实Reload源码定位重载判据，确认运行时原MVID/helperfalse后才收口。路径先按文件名从已知GameServer根定位
- 状态：待验证

- 再犯 2026-11-24：新进程GiftMeta MVID与输入新DLL不同，原始IL字节哈希也不同，不能据此断言旧DLL
