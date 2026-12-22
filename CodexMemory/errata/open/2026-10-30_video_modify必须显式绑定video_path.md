# video_modify必须显式绑定video_path

- 日期：2026-10-30
- 现象：微流光v5 worker首次异步任务因缺少video_path在参数校验阶段失败
- 根因：把通用任务的source_video/reference_videos当作接口必填video_path，未按live schema绑定
- 处理：确认服务端failed后一次重试，显式--file video_path=v4静音片；保留旧失败ID，后续只轮询新IDvideo_modify_642bb255_1793348405，不重发
- 状态：已修正

- 再犯 2026-11-13：video_modify真实调用拒绝2.542秒源片，要求至少4秒，公开工具schema未列此约束

- 再犯 2026-11-13：video_modify seadance25对2.542秒钓鱼收线原片返回参数错误
