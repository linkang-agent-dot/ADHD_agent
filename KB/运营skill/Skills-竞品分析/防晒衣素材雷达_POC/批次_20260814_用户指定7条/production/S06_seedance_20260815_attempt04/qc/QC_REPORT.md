# S06 A04 完整剧情 + 商品外观锚点校验

## 正确链路

- 整条15秒剧情由 Seedance 一次生成，没有后期替换产品段。
- 纯产品关键帧通过 `reference_image` 随完整剧情请求输入。
- 关键帧只约束产品在剧情中出镜时的外侧正面结构、比例与粉底肤色；不是 `first_frame`，也不是独立剪辑片段。
- 唯一参考：`../../S06_seedance_20260814_attempt03/keyframe/output/S06_product_hero_keyframe_A01.jpg`。
- 请求：`../input/S06_seedance_attempt04.json`；实际 Prompt：`../output/prompts/t2v_S06_A04.txt`。
- 个人火山方舟 Seedance 生成，未使用 GRFal 或公司接口。

## 文件事实

- 视频：`../output/t2v_S06_A04.mp4`。
- 模型：`doubao-seedance-2-0-mini-260615`。
- 任务 ID：`cgt-20260815115721-c5scs`。
- 画面：720×1280，24 fps，H.264，15.041667 秒视频流。
- 音频：AAC，15.104 秒。
- 容器总时长：15.104 秒。
- 大小：8,921,737 bytes。
- SHA256：`8903F6C0DA2BA4D19459D0975BFD9EDF37E847D31F37E455E6C452A4B9AB5682`。
- 按用户先前要求未打开、未抽帧，不作画面内容断言。
