# export_sbs_video误用video_path参数

- 日期：2026-08-20
- 现象：export_sbs_video 提交后校验失败，提示缺少必填 input_videos。
- 根因：沿用普通视频URL参数 video_path，未按工具要求通过 --file input_videos=<local webm> 上传透明视频。
- 处理：export_sbs_video 固定使用 --params '{quality:N}' + --file input_videos=<transparent.webm>；URL不可替代 input_videos。
- 状态：已修正
