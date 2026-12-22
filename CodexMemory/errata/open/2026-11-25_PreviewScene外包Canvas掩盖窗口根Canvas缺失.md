# PreviewScene外包Canvas掩盖窗口根Canvas缺失

- 日期：2026-11-25
- 现象：转盘静态能出图，真实ShowSub报MissingComponentException
- 根因：新窗口生成器只加CanvasGroup，忽略UIBase.InitCanvas读取根Canvas；Unity假null又不能用??
- 处理：对照原生SchedulePack补Canvas/CanvasScaler/GraphicRaycaster，原生窗口重开可见；生成器修复csc0并提交a6d59c4750d；完整流程仍待验
- 状态：已修正

- 再犯 2026-12-14：新窗离线编译通过，点击正式活动页签却无法打开，补 Canvas 后窗口逻辑运行但画面被底页覆盖
