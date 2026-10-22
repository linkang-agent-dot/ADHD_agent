# Chrome headless 相对截图路径被拒绝

- 日期：2026-08-06
- 任务：验证至尊皮肤 Demo 的新场景互动视频
- 现象：Chrome headless 使用 `--screenshot='.\\_interaction_scene_new_video.png'` 时返回“拒绝访问”，未生成截图。
- 根因：headless Chrome 对该中文 KB 工作目录下的相对输出路径解析异常；命令本身已能打开本地页面。
- 处理：改用明确的绝对截图路径，或先输出到 `%TEMP%` 再只读检查；不重复生成视频。
- 状态：open
