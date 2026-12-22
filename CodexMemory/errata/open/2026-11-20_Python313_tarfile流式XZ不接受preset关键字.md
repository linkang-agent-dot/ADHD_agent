# Python313 tarfile流式XZ不接受preset关键字

- 日期：2026-11-20
- 现象：首个XZ回收任务preset关键字触发TypeError，另一次修复内联Python被PowerShell引号解析拦住；均未改源PNG。
- 根因：流式tarfile把preset当TarFile参数；修复时跨PS与Python引号嵌套不安全。
- 处理：修复代码落独立py，保留原失败输入另建r2；用lzma.LZMAFile(preset=6)包tarfile.open(fileobj,mode=w|)，全程无未压缩tar中间文件。
- 状态：已修正

- 再犯 2026-12-16：覆盖前 PNG 格式断言误拒绝真实文件。
