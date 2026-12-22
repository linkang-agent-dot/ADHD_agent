# faster-whisper 遇到无音轨 MP4 崩溃

- 日期：2026-08-11
- 任务：抖音素材本地全片转写
- 现象：批量转写首条 DY-0001 时，PyAV 在选择音频流阶段抛 `IndexError: tuple index out of range`。
- 根因：DY-0001 只有视频流、没有音频流；脚本未在调用 faster-whisper 前做音轨预检。
- 处理：转写前用 PyAV 检查 `container.streams.audio`；无音轨输出 `status=no_audio_stream` 的空转写证据并继续处理其他视频。
- 状态：已修正

- 再犯 2026-11-21：纯说明修正批new_construction_ids为空列表，既有下载验收取[-1]报list index out of range；尚未发布
