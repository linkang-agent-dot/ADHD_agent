# 真实Cfg构造器测试缺Framework运行依赖

- 日期：2026-11-25
- 现象：引用新DLL后编译成功，执行Cfg构造器FileNotFound Framework
- 根因：生成Cfg使用ListPool，运行需父GameMainLogic的Framework依赖，原Commands DTO测试未触发此依赖
- 处理：从父冻结refs定位真实Framework并补参数化运行引用，不造替身
- 状态：open

- 再犯 2026-11-25：补Framework后暴露其TFW.Common传递依赖缺失

- 再犯 2026-11-25：CAchievePackCfg构造运行时找不到Framework.dll，尚未进入业务断言
