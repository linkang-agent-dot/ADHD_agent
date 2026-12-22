# DebugUtils 直接传 null 调 OnPointerClick 失败

- 日期：2026-08-25
- 现象：对 TFW.EventTriggerListener.OnPointerClick 传 null PointerEventData 时 ReflectionDispatcher 抛 NullReferenceException
- 根因：MCP 反射调用不接受该 null 参数构造方式，不能把 UI 事件回调当无参方法调用
- 处理：改为定位对应业务 UIPart 实例并直接调用业务处理函数，或构造真实 PointerEventData；不再重复 null 点击
- 状态：已修正

- 再犯 2026-08-26：调用EventTriggerListener.OnPointerClick并传null触发NullReferenceException
