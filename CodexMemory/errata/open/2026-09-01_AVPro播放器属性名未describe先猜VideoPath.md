# AVPro播放器属性名未describe先猜VideoPath

- 日期：2026-09-01
- 现象：读取RenderHeads.Media.AVProVideo.MediaPlayer.VideoPath时报MissingMemberException
- 根因：没有先describe第三方播放器类型就按直觉猜属性名
- 处理：停止猜成员，先describe列出真实公开/私有成员；已有截图差分和播放器计数证据不依赖该猜测
- 状态：已修正
