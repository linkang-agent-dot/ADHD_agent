# GRFal视频模板video_params必须展开为API顶层参数

- 日期：2026-10-30
- 现象：动态纪念卡模板video_params直接整体传给generate_video后，首尾帧被识别为首帧加元素参考而失败。
- 根因：当前API schema只接收顶层duration/aspect_ratio/ref_types，旧task模板属于调度结构而非API参数结构。
- 处理：task继续保留video_params结构，worker组装generate_video调用时展开到顶层；真实首轮失败后查tool-schema再纠正唯一重试。
- 状态：已修正
