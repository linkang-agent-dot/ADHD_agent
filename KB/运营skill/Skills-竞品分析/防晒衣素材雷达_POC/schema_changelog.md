# Schema Changelog

## 2026-08-11｜抖音单平台收敛

- 平台枚举收紧为 `douyin`，稳定 ID 只允许 `DY-####`。
- 门禁调整为 FULL PASS=30条/10深拆、DEGRADED PASS=15条/5深拆、其余 TECHNICAL POC ONLY。
- 播放状态改用条件等待与最多三次有限重试，详见 `06_抖音采集成功率SOP.md`。

## 2026-08-11｜v0.1

- 建立来源、证据、商品受众、视频结构、去重、风险与阶段状态字段。
- visible_metrics 同时保留原文和标准化数值。
- media_available=false 时，transcribe 必须为 skipped_no_media；有本地媒体时按 transcribed / no_audio_stream 记录真实音轨状态。
- 增加 deep_analysis 与 analysis_basis，区分看过详情、平台章节摘要、标题/截图和播放失败。
- 增加 selection_score、selection_score_components、selection_rules_hit 与 human_status，支持可复现 Top 10 排序。
- 首批仅 5 条，不新增正式内容标签；AI 生成提示暂归 compliance_risks。
