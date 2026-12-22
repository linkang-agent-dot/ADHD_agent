# ffmpeg Windows glob 输入不可用

- 日期：2026-09-20
- 现象：ffmpeg -pattern_type glob -i frame_*.jpg 报 globbing not supported
- 根因：当前 Windows FFmpeg 构建未启用 image2 glob 支持
- 处理：改为显式列出每个输入并用 xstack 合成 QA contact sheet
- 状态：已修正
