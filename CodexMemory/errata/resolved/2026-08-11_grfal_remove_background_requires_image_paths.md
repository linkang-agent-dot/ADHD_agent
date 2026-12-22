# GRFal remove_background 文件参数名误用

- 日期：2026-08-11
- 任务：x3-media ui_extract worker 20260811-152700-b112
- 现象：`remove_background` 首次调用传入 `reference_images=<file>`，服务端校验失败，提示缺少 `image_paths`。
- 根因：沿用了 x3-media type 文档里的旧示例；当前 `call_grfal.py --help` 已明确示例为 `--file image_paths=photo.png`。
- 处理：按任务重试规则将 `retry_count` 更新为 1，并改用 `image_paths=<file>` 重试。
- 状态：已修正

- 再犯 2026-08-12：为定位vendored后端脚本的只读命令因包含call_grfal签名被PreToolUse拒绝

- 复核：已提炼进 LESSONS 新规则（2026-08-14 周蒸馏）

- 再犯 2026-08-14：下载GRFal PNG后调用magick identify失败，导致尺寸命名步骤中断

- 再犯 2026-08-21：对 GRFal remove_background 后已透明的 RGBA PNG 再跑 x3-media/scripts/chroma_key.py，输出透明像素从约51%骤降到0.5%，边框几乎全不透明，黑底被烤入。

- 再犯 2026-08-31：列目录时存在 _download.png，紧接着 ffprobe 时文件已不存在

- 再犯 2026-11-11：media worker直接view_image含Alpha源PNG，初判海水真人仍全部可见；实际灰底合成后54.4%透明。另type_ui_extract按字段拼下划线文件未找到，router使用连字符。

- 再犯 2026-11-16：enter SE提交接单后失败，服务端拒绝客户端本地路径
