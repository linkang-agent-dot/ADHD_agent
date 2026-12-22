# 新DTO整包DLL包含真实helper导致独立源码测试CS0436

- 日期：2026-11-25
- 现象：M4 ClientState同时引用包含session的新GameMainLogic.dll并CompileInclude真实session，CS0436因TreatWarningsAsErrors阻断
- 根因：M2引用原DLL没有新session，升级到M4整包后重复编入同类型，编译器源码优先但报告warning
- 处理：保留真实源码测试和实际新DTO，向主线报告；建议仅本轮WarningsNotAsErrors=CS0436保留warning，其余warning仍error，不改生产/工程文件
- 状态：待处理
