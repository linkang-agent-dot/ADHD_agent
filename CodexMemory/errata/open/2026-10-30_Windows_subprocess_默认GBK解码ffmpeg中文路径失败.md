# Windows subprocess 默认GBK解码ffmpeg中文路径失败

- 日期：2026-10-30
- 现象：volumedetect capture_output text=True 因 stderr 含UTF8中文路径抛UnicodeDecodeError
- 根因：未显式encoding导致Windows用GBK解码ffmpeg UTF8输出
- 处理：subprocess.run统一encoding=utf-8 errors=replace后继续验音轨
- 状态：已修正

- 再犯 2026-11-09：读取git ls-tree时subprocess text=True使用Windows默认GBK，遇UTF8字节报UnicodeDecodeError，stdout变None，后续splitlines失败。

- 再犯 2026-11-09：subprocess text=True读取含中文路径ffmpeg stderr触发UnicodeDecodeError

- 再犯 2026-11-09：subprocess text=True 默认GBK解码包含中文路径的ffprobe输出报UnicodeDecodeError

- 再犯 2026-11-09：subprocess text模式默认GBK读取含中文路径ffmpeg stderr出现UnicodeDecodeError。

- 再犯 2026-11-19：subprocess text=True encoding=utf-8 读取默认 cp936 的 GRFal 中文进度时 UnicodeDecodeError
