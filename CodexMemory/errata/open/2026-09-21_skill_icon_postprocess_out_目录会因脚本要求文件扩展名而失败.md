# skill_icon_postprocess --out 目录会因脚本要求文件扩展名而失败

- 日期：2026-09-21
- 现象：传入目录路径作为 --out，PIL 报 unknown file extension
- 根因：脚本的 --out 是完整输出文件路径而非目录
- 处理：传入带 .png 的完整目标路径
- 状态：已修正
