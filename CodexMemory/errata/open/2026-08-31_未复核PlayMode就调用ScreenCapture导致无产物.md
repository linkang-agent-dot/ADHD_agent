# 未复核PlayMode就调用ScreenCapture导致无产物

- 日期：2026-08-31
- 现象：接口返回成功但绝对路径截图未生成，随后确认isPlaying=false
- 根因：资源编译和ESC后未重新核实运行态，直接假设仍在Play
- 处理：每次截图前先读EditorApplication.isPlaying；false先进入Play并等状态稳定
- 状态：已修正
