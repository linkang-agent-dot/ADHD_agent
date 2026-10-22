# X3 UIWidget 不提供 OnHidden override

- 日期：2026-08-11
- 任务：纪念卡升级动态卡面联调
- 现象：`UIMemorialCardTemplate.OnHidden()` 编译报 CS0115，无可重写基类方法。
- 根因：把 `UIBase` 的窗口生命周期接口误套到 `UIWidget`；该模板的隐藏由宿主显式调用。
- 处理：移除无效 override，在 `UIMemorialCard.OnHidden()` 隐藏 widget 前显式停止视频。
- 状态：已修正
