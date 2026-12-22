# Unity PackageCache目录后缀按版本号猜测导致路径不存在

- 日期：2026-08-24
- 现象：根据编译日志显示的逻辑包版本，直接拼接 Library/PackageCache/com.tfw.common@0.1.43 与 URP@14.0.12，实际缓存目录使用哈希后缀，rg 报路径不存在。
- 根因：把 Unity 日志中的逻辑包标识误当成 PackageCache 实际目录名，未先用 rg --files 或目录过滤定位。
- 处理：先列 PackageCache 中匹配 com.tfw.common@* 与 com.unity.render-pipelines.universal@* 的真实目录，再定向检查。
- 状态：已修正

- 再犯 2026-08-24：YamlDotNet 诊断时又把 -g 放在路径后，且把嵌入包 client/Packages/com.tfw.resources@0.3.32 猜成 Library/PackageCache 路径

- 再犯 2026-08-28：rg同时搜索Packages和猜测的PackageCache固定版本目录，两处不存在导致os error 2。

- 再犯 2026-11-12：子代理按猜测Common/Rules/FishingGameRules.cs读取失败
