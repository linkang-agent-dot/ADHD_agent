# ffmpeg RGB SSIM摘要字段不是固定SSIM Y

- 日期：2026-08-28
- 现象：用Where-Object匹配SSIM Y提取PNG比较结果得到null并调用ToString报错
- 根因：假设SSIM输出必含Y通道，RGB PNG实际可能输出R/G/B/All摘要
- 处理：先保留并检查ffmpeg末尾原始输出，再按SSIM .*All或All字段提取；对可能为空值不调用ToString
- 状态：已修正
