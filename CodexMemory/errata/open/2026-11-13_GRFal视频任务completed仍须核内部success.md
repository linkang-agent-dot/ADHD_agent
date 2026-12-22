# GRFal视频任务completed仍须核内部success

- 日期：2026-11-13
- 现象：video_modify状态completed但内部success=false且result=null，真实内容审核失败；旧async状态端点410
- 根因：任务队列完成与媒体生成成功是两层状态；现有rescue脚本只针对旧图片生成桶
- 处理：以内部result.success及真实产物验收为准，记录无返片failed(generate)，不把completed或本地running当成功，不跨任务捞图
- 状态：已修正

- 再犯 2026-11-16：video_modify seadance25接收97帧4.041667秒完整反向上下文后，completed但result.success=false、result=null，错误为参考图/视频未通过内容审核。
