# YouTube分析Gemini免费额度为零需改原帧核对

- 日期：2026-11-17
- 现象：youtube-analyzer返回429且gemini-3.1-pro免费限额为0
- 根因：本机User环境Key可用但该模型无免费调用配额
- 处理：不重试同一零额度请求；用yt-dlp获取公开原视频并用ffmpeg抽帧逐张核对，失败响应保留不作证据
- 状态：已修正

- 再犯 2026-11-18：youtube-analyzer核海盗活动视频返回429，免费层该模型limit0，未取得视频视觉分析
