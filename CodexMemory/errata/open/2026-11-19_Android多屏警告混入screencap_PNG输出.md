# Android多屏警告混入screencap PNG输出

- 日期：2026-11-19
- 现象：Fold原探针PNG存在但view_image报invalid image data。
- 根因：adb screencap标准输出在PNG签名前写入Multiple displays warning。
- 处理：保留原件，验证只含已知警告前缀后无损提取PNG字节并用PIL校验；后续采集应分离诊断输出或检查PNG签名。
- 状态：已修正
