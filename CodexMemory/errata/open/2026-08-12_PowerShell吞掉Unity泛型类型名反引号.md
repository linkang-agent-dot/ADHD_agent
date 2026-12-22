# PowerShell吞掉Unity泛型类型名反引号

- 日期：2026-08-12
- 任务：运行通用纪念卡重置GM
- 现象：invoke-chain类型TFW.Singleton1在双引号中被解析成TFW.Singleton1，TypeAccessException；两个GM均未执行
- 根因：PowerShell双引号将反引号视为转义符，破坏CLR泛型类型名
- 处理：对--type参数使用单引号完整包裹构造泛型AQN，再分别调用85和87
- 状态：open
- 强制新建理由：true

- 再犯（由 2026-08-12_纪念卡GM调用误加Singleton命名空间前缀.md 合并，2026-08-12）

- 再犯 2026-08-20：Unity MCP类型Singleton泛型解析成Singleton1并报TypeAccessException

- 再犯 2026-08-27：活动窗内界面复测后调用invoke-chain时WinError10061

- 再犯 2026-11-09：查Unity辅助源码时使用不存在的TFW与Storage路径，并将MemorialCardMeta通配符放到rg路径参数
