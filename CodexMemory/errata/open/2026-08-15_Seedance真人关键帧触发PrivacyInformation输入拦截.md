# Seedance真人关键帧触发PrivacyInformation输入拦截

- 日期：2026-08-15
- 任务：V06军训出汗透色双关键帧生成
- 现象：个人Ark Seedance提交两张含清晰正脸的真人关键帧时返回InputImageSensitiveContentDetected.PrivacyInformation，A/B无人物图正常成功。
- 根因：Seedance输入侧将清晰真人正脸关键帧判为隐私敏感内容；生成图来源不改变该检测结果。
- 处理：停止重试真人图生视频，痛点段改用两张已审静态关键帧硬切加后期数字推镜；后续真人关键帧优先无脸局部或直接T2V。
- 状态：已修正
