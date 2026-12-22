# WndMgr Show后需等窗口Shown再调私有刷新

- 日期：2026-08-28
- 现象：UIPlayerSkin刚Show返回即调用OnSkinItemClicked触发TargetInvocationException，窗口进入Shown后同调用成功
- 根因：WndMgr.Show包含异步加载阶段，返回窗口对象不代表OnLoad和自动绑定字段已完成
- 处理：先从UIRoot确认窗口状态为Shown_HasFocus，再调用依赖已绑定字段的私有刷新方法
- 状态：已修正
