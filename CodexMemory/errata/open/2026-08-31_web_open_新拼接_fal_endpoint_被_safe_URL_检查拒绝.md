# web open 新拼接 fal endpoint 被 safe URL 检查拒绝

- 日期：2026-08-31
- 现象：直接打开推测的 H3 Max reference-to-video 与 video-to-video URL 返回 non-retryable safe URL error
- 根因：目标 URL 未被搜索结果或站内链接确认，web 安全检查拒绝直接打开
- 处理：只依据已成功打开的官方 image-to-video 页面和官方模型目录；未知 endpoint 先搜索确认，不以拼接 URL 的失败判断接口存在性
- 状态：已修正

- 再犯 2026-08-31：再次直接打开未由搜索确认的 minimax/h3/reference-to-video/api URL，被 safe URL 检查拒绝
