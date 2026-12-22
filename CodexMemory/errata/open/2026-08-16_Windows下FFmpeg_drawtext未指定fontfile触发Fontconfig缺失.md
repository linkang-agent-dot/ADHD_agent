# Windows下FFmpeg drawtext未指定fontfile触发Fontconfig缺失

- 日期：2026-08-16
- 任务：视频水印区间接触表生成
- 现象：drawtext使用默认字体时报Fontconfig cannot load default config，接触表未生成。
- 根因：Windows便携FFmpeg没有可用的默认fontconfig配置，命令却依赖默认字体发现。
- 处理：无需时间字时直接移除drawtext；必须绘字时显式传Windows字体文件，且生成与检查拆成两次命令。
- 状态：已修正

- 再犯 2026-08-28：用drawtext给三候选联系表加+360/+420/+460标签时报Fontconfig Cannot load default config并退出

- 再犯 2026-10-30：生成画风验收对比图时drawtext fontfile C盘路径解析失败
