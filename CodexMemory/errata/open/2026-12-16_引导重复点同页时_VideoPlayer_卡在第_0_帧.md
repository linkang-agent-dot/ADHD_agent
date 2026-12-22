# 引导重复点同页时 VideoPlayer 卡在第 0 帧

- 日期：2026-12-16
- 现象：同一个指南页切语种后再点已选页，播放器报告 playing=true 但长时间停在第 0 帧
- 根因：已选页再次进入 SetIntroPage 同帧 Stop 再 Play 同一 VideoPlayer
- 处理：已选页只在 decoder 未建立时初始化，按切页后帧号与游戏画面差分确认实际播放
- 状态：已修正
