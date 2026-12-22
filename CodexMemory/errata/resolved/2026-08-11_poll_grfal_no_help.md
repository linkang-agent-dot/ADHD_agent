# poll_grfal.py 不支持 --help

- 日期：2026-08-11
- 任务：x3-media ui_extract worker 轮询 GRFal 异步任务
- 现象：执行 `poll_grfal.py --help` 时脚本直接按位置参数解析并抛出 `IndexError`。
- 根因：脚本未使用 argparse，也未实现 `--help`；其接口要求三个位置参数。
- 处理：改为直接读取脚本或按既有调用约定传入 `task_id outdir filename`，不再用 `--help` 探测。
- 状态：已修正

- 复核：已提炼进 LESSONS 新规则（2026-08-14 周蒸馏）

- 再犯 2026-08-20：尝试读取 banner_postprocess.py 用法时直接 IndexError，因为脚本按位置参数取 args[0]/args[1]

- 再犯 2026-08-21：以 --help 探测 x3-media/scripts/banner_postprocess.py 时脚本直接按位置参数执行并抛 IndexError。

- 再犯 2026-11-21：对codex_session_tail.py传--help导致以UUID搜索而报IndexError
