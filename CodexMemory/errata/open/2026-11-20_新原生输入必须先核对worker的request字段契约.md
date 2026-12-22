# 新原生输入必须先核对worker的request字段契约

- 日期：2026-11-20
- 现象：2008第一次作业仅安装后就在worker前检触发KeyError skinId，未启动Unity、没有帧。工具已卸载手机已归还。
- 根因：新请求只按Unity ReadConfig构造，漏了旧worker必需skinId；派前未对照实际读取字段。
- 处理：保留冻结R5失败输入，另建R6输入仅补skinId，同一已编译APK/native_runtime LA_R5，不改原视觉数据。核对captureRequested/rootPathId/prefabPath/bundles后再派发。
- 状态：已修正
