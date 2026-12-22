# X3 离线编译叠加分支时漏了 PocoTools 插件基线

- 日期：2026-12-03
- 现象：新分支 AgentUI 调用 TryScopedGesture，复用旧 Unity 依赖时 PocoManager 无该 API
- 根因：只叠加 Assets/Scripts 和 TFWCore，旧 RSP 仍链到缓存的 Poco DLL
- 处理：重新对齐分支 Poco 插件源后再编，不能拿旧缓存缺成员当成业务代码故障
- 状态：待处理
