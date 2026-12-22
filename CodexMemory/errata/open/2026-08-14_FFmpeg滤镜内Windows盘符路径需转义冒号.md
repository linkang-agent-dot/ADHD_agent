# FFmpeg滤镜内Windows盘符路径需转义冒号

- 日期：2026-08-14
- 现象：ssim stats_file 直接写 C:/... 导致 No option name near 解析失败
- 根因：FFmpeg filtergraph 将盘符冒号当作选项分隔符
- 处理：将 stats_file 改为当前工作目录下的相对文件名，或对冒号做滤镜级转义
- 状态：已修正

- 再犯 2026-08-14：在 filter_complex 的 ssim=stats_file 中直接放 C:\\... 绝对路径导致命令 exit 1 且无 All 输出。

- 再犯 2026-08-16：removelogo filename=C:/... 在filtergraph中被冒号拆成新选项，报No option name near。

- 再犯 2026-08-31：ssim滤镜stats_file传入长中文Windows路径时报Invalid argument，日志文件未创建。
