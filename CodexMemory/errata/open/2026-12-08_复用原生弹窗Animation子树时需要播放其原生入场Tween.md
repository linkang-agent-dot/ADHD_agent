# 复用原生弹窗Animation子树时需要播放其原生入场Tween

- 日期：2026-12-08
- 现象：BP两个官方子树路径、条目和按钮均可找到，但截图只有遮罩，Animation scale 或 CanvasGroup alpha 停在 from 值。
- 根因：未实例化负责触发的UIBase/UIAnimation；官方面板In组autoPlay=false。
- 处理：用官方UIAnimation的同款CreateTween(false,false)+DORestart驱动已有In组，不自画或改素材；验scale、alpha和截图后才算窗口出现。
- 状态：已修正
