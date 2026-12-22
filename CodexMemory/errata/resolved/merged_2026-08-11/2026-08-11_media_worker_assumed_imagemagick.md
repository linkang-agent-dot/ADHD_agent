# Media worker assumed ImageMagick was installed

- 日期：2026-08-11
- 任务：验收动态纪念卡首尾帧差异
- 现象：直接运行 `magick compare`，PowerShell 报 `magick` 命令不存在。
- 根因：未先用 `Get-Command magick` 检查本机工具可用性，就假定 ImageMagick 已安装。
- 处理：停止依赖该命令，改用现有 ffmpeg/ffprobe 与逐帧目视验收；后续调用可选 CLI 前先检查命令存在性。
- 状态：已修正

- 再犯 2026-08-14：为生成视频验收拼图调用 magick -version，PowerShell 报命令不存在。

- 再犯 2026-08-20：为参考图合成洋红底时调用 magick，命令不存在

- 再犯 2026-08-20：执行 magick -version 报未识别命令

- 再犯 2026-08-24：调用 magick inspect PNG 失败，命令不存在
