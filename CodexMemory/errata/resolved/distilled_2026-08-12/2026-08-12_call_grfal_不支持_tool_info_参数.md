# call_grfal 不支持 tool-info 参数

- 日期：2026-08-12
- 现象：尝试用 --tool-info generate_image 查询参数时 argparse 报 unrecognized arguments。
- 根因：误把其他 CLI 的 tool-info 习惯套到当前 vendored call_grfal.py；其帮助仅提供 --list-tools。
- 处理：改用 --list-tools 获取工具参数，并以脚本帮助为准。
- 状态：已修正

- 再犯 2026-08-27：把--repo放在show子命令后，argparse报unrecognized arguments

- 再犯 2026-11-20：写媒体任务脚本的execution_notes明确禁止虚构CLI参数，补丁被call-grfal-fake-flag规则按文字误拦，未写文件
