# 本机未安装 ImageMagick

- 时间：2026-08-07
- 场景：检查 X3 真实 UI sprite 尺寸，准备正式纪念卡 HTML。
- 错误：直接调用 `magick identify`，PowerShell 提示 `magick` 不存在。
- 影响：并行聚合调用失败，其余两项结果未展示。
- 正确做法：Windows 环境先 `Get-Command magick` 探测；缺失时用 PowerShell `System.Drawing.Image::FromFile()` 只读尺寸，或用已提供的 `view_image` 做视觉检查。
- 状态：open

- 再犯（由 2026-08-10_x3_media_imagemagick_not_installed.md 合并，2026-08-11）

- 再犯（由 2026-08-11_media_worker_assumed_imagemagick.md 合并，2026-08-11）
