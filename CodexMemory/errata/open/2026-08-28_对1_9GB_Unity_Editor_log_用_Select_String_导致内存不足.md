# 对1.9GB Unity Editor.log 用 Select-String 导致内存不足

- 日期：2026-08-28
- 现象：Select-String -LiteralPath Editor.log 全文件搜索 UIMechaSkin.SpecialInspect.cs 报 Insufficient memory
- 根因：未先检查日志体积，Select-String 对超大日志执行全量扫描
- 处理：先看文件大小；超大日志只读取尾部有限行或按字节 seek 后再检索本轮编译区间
- 状态：已修正

- 再犯 2026-08-31：Select-String 读取近 2GB Editor.log 时内存不足
