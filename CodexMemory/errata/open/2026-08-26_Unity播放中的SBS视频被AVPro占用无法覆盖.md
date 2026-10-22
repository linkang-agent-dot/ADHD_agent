# Unity播放中的SBS视频被AVPro占用无法覆盖

- 日期：2026-08-26
- 现象：同步30fps最终文件回当前Unity时greet和互动成功，idle_sbs被另一个进程占用导致Copy-Item失败
- 根因：UIHeroClub结束greet后正在循环播放idle，AVPro仍持有文件句柄
- 处理：先通过MCP隐藏UIHeroClub释放播放器，再覆盖idle并定向ImportAsset，之后重新打开界面复测
- 状态：已修正
