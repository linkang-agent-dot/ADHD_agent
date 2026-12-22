# Unity缺失脚本计数零仍序列化无效旧渐变GUID

- 日期：2026-11-03
- 现象：R5原生RemoveMissingScript和GetMissingCount均报0，但提交闸门仍抓到阶段页3处45fac旧Gradient2 GUID
- 根因：Editor缓存可将旧脚本视为有效组件，MissingScript API不足以证明Git资源引用完整
- 处理：按旧渐变4个序列化字段精确移除克隆组件，保存后硬断言旧GUID不存在，先过正常GUID闸门再补实机短窗
- 状态：已修正
