# 纪念卡MP4异常SAR导致Unity顶部彩条

- 日期：2026-08-18
- 现象：ffmpeg源帧干净，但Unity VideoPlayer解码3段视频顶部出现绿紫彩条，另1段正常
- 根因：异常3段H264 SPS和MP4容器SAR为3511比3507，正常段为1比1；Windows Media Foundation对异常SAR兼容不良
- 处理：用h264_metadata只改SPS并同步容器aspect为85比128，无重编码修正SAR到1比1；Unity逐段复验干净
- 状态：已修正

- 再犯 2026-11-16：源上下文拼接误用AminaSternReelLoopV7c.mp4导致ffmpeg输入不存在
