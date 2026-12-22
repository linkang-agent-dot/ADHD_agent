# Windows生成跨Mac校验清单必须固定LF

- 日期：2026-11-17
- 现象：AWM任务20261117-130915-048265安装前报shasum: base.apk\\r: No such file or directory，exit1；设备自动释放未安装
- 根因：awm_prepare_apks.py用write_text在Windows落CRLF，Mac shasum把CR计入文件名；4个APK本身哈希正确
- 处理：生成源改write_bytes(ASCII)，校验清单从342B变338B且CR为0，保留失败状态，重新派单验证
- 状态：已修正
