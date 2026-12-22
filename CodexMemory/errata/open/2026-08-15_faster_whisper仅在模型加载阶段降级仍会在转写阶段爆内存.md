# faster-whisper仅在模型加载阶段降级仍会在转写阶段爆内存

- 日期：2026-08-15
- 任务：30秒军训参考视频本地口播打轴
- 现象：common.load_model成功加载medium后，analyze.py在遍历segments触发mkl_malloc failed to allocate memory，自动small降级未生效。
- 根因：现有fallback只捕获WhisperModel构造期RuntimeError，未覆盖惰性generate_segments推理阶段。
- 处理：本任务显式使用small/int8模型重新转写；后续应把fallback包到segments物化阶段。
- 状态：已修正

- 再犯 2026-11-03：两段2000x1740验收片并行自动线程合成，普通片重新标注时ffmpeg Cannot allocate memory
