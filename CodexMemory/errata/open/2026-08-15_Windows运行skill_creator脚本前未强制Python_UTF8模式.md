# Windows运行skill-creator脚本前未强制Python UTF8模式

- 日期：2026-08-15
- 任务：生成video-keyframe-router的openai.yaml
- 现象：generate_openai_yaml.py使用pathlib.read_text默认GBK读取UTF-8中文SKILL.md，触发UnicodeDecodeError。
- 根因：Windows当前Python区域编码为GBK，调用系统Skill脚本前未设置PYTHONUTF8=1。
- 处理：后续调用skill-creator的Python脚本统一临时设置PYTHONUTF8=1；不修改系统脚本。
- 状态：已修正

- 再犯 2026-08-17：generate_openai_yaml.py 读取含中文的UTF-8 SKILL.md时报UnicodeDecodeError gbk。

- 再犯 2026-08-17：quick_validate.py 读取 UTF-8 SKILL.md 时按 GBK 解码并抛 UnicodeDecodeError

- 再犯 2026-08-21：quick_validate.py 读取 x3-media SKILL.md 时触发 UnicodeDecodeError gbk

- 再犯 2026-08-24：quick_validate.py读取x3-media/SKILL.md抛UnicodeDecodeError gbk

- 再犯 2026-08-24：query_game.py输出的中文维度和指标全部乱码
