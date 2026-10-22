# 误给DebugUtils client describe传入不存在static-only参数

- 日期：2026-08-12
- 现象：client.py describe --type UI.UIMemorialCard --static-only被argparse拒绝。
- 根因：未先读取describe子命令帮助，混用了其他反射工具的参数习惯。
- 处理：先运行client.py describe --help，仅按其实际schema调用；编译验证继续以recompile结果和最新Editor日志为准。
- 状态：open
