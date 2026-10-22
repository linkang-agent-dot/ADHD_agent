# media-worker 再次猜测不存在的 GRFal 帮助参数

- 日期：2026-08-11
- 任务：x3-media ui_extract 任务 `20260811-150419-b101`
- 现象：对 `call_grfal.py` 使用不存在的 `--tool-help` 参数，随后再次误读 `errata/open/README.md`。
- 根因：没有先运行脚本顶层 `--help` 或直接查源码确认参数，并复发了已记录的 errata README 路径错误。
- 处理：改为读取 `call_grfal.py --help`/源码确认各工具参数；README 路径纠正为 `C:\ADHD_agent\CodexMemory\errata\README.md`，同时更新规则卡复发计数。
- 状态：open
