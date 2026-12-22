# x3_review_rec高分辨率合成默认线程导致内存不足

- 日期：2026-11-03
- 现象：R3真实主片已抓帧和抽奖，合成右说明时ffmpeg Cannot allocate memory。
- 根因：2000x1740滤镜和编码默认线程在Unity/本地服并发内存压力下占用过高。
- 处理：保留全部真实帧及原始视频，先停止抓帧，不重放交易；仍用x3_review_rec，限decoder与encoder线程2、filter_threads及filter_complex_threads1后6片均全量解码0，并做成片帧目视复核。方法与代码入口已入GUI知识和R3 README。
- 状态：已修正
