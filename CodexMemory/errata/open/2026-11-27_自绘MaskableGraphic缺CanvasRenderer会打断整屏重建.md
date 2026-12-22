# 自绘MaskableGraphic缺CanvasRenderer会打断整屏重建

- 日期：2026-11-27
- 现象：新增配色珠/胶囊没有CanvasRenderer，RectMask2D每帧MissingComponentException，整个界面只剩模糊背景
- 根因：Graphic只Require RectTransform；原生Image/Text各自Require CanvasRenderer，自绘子类不能只仿基类声明
- 处理：两自绘类补RequireComponent CanvasRenderer，生成节点继承UI layer5；原生编译后重新进Play验证非假截图
- 状态：已修正

- 再犯 2026-12-08：真实3080进殿堂等待底栏超时，Unity报 Milestone_9001 已有Graphic，随后Tap空引用。
