# Unity 离线编译引用集仍缺 netstandard facade

- 日期：2026-08-20
- 现象：补了 mscorlib/System/UnityEngine/项目程序集后，编译新加载器仍报 UnityEngine.Object 需要 netstandard 2.1
- 根因：手工引用集未完全对齐当前 Unity Bee 编译响应文件
- 处理：优先改跑 Unity EditMode 测试；若继续离线编译，使用当前 Bee rsp 的完整引用集，不再逐个猜引用
- 状态：已修正
