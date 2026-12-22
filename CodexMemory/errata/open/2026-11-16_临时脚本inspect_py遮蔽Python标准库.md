# 临时脚本inspect.py遮蔽Python标准库

- 日期：2026-11-16
- 现象：OpenCV导入numpy时错误执行本地inspect.py的备份断言
- 根因：临时脚本使用标准库模块inspect同名文件，脚本目录进入sys.path首位
- 处理：改名inspect_video_bindings.py，后续helper不使用inspect/json/socket等标准模块名
- 状态：已修正
