# S06 Seedance A02 生成校验

## 结论

- 视频生成成功并可由容器工具完整解析。
- 按用户要求未打开播放、未抽帧，不在本报告中作画面内容断言。
- 全程走个人火山方舟官方 API，未调用 GRFal、`grfal-api`、`x3-media` 或公司接口。

## 输入

- Seedance 唯一产品参考：`../../static_front/output/S06_product_front_powder_skin_A02.jpg`。
- 未输入：用户原始内侧图、A01 内侧中间图、旧薄荷色正背参考图。
- 请求：`../input/S06_seedance_attempt02.json`。
- 实际完整 Prompt：`../output/prompts/t2v_S06_A02.txt`。

## 文件事实

- 视频：`../output/t2v_S06_A02.mp4`。
- 模型：`doubao-seedance-2-0-mini-260615`。
- 任务 ID：`cgt-20260814202228-lvb28`。
- 画面：720×1280，24 fps，H.264。
- 音频：AAC。
- 时长：15.104 秒。
- 大小：8,571,167 bytes。
- SHA256：`8DD8D12B06716C73562445A982160B3D04A01B3D1998FC2CB82473A5EA6D11C9`。
- 生成耗时：144 秒。
- MP4 magic number 正常，`ffprobe` 可完整解析音视频流与时长。
