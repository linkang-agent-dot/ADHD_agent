# MCP 反射未显示 UI 的 Data getter 污染 Console

- 日期：2026-08-11
- 任务：纪念卡 UI-01 Unity MCP 验证
- 现象：用 `FormatterServices.GetUninitializedObject` 构造 `UIMemorialCard` 并反射调用 `GetUnlockLevel`，虽然拿到了等级结果，但 Unity Console 产生 8 条 “UIMemorialCard isn't shown, can't access Data”。
- 根因：只写入基类 `mData` 不等于 UI 已处于 Shown 状态；`UIBase<T>.Data` getter 会检查 `mState`，Loaded/Hidden 之外才允许读取。
- 处理：此轮结果只作为方法映射辅助证据；后续此类探针若必须调用依赖 `Data` 的私有方法，需同时把临时对象的 `mState` 设为 `Shown_HasFocus`，或改测不访问 UI 生命周期的纯函数。不得把探针制造的 Console 错误误判为产品错误。
- 状态：已修正

- 再犯 2026-11-17：只读探针强转Data报InvalidCastException，未改变游戏状态
