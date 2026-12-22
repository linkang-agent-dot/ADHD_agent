# compress_video.py 需要显式 --input

- 日期：2026-08-28
- 现象：按任务 params 中示例把视频路径作为位置参数传入，脚本报缺少 --input/-i。
- 根因：任务 postprocess_spec 的命令模板与本机 compress_video.py 当前 argparse 参数不一致。
- 处理：改用 python compress_video.py --input <video> --height 1024 --crf 25 --preset slower --fps 24 --no-backup。
- 状态：已修正

- 再犯 2026-08-28：按任务 params 中示例把视频路径作为位置参数执行，脚本报错缺少 --input/-i，正式视频未被压缩。
