# 任务脚本inspect.py遮蔽Python标准库

- 日期：2026-11-16
- 现象：runtime_test导入traceback触发dataclass后报inspect.signature不存在，且误执行布局脚本
- 根因：自己把一次性探针命名为inspect.py放脚本同目录，遮蔽stdlib inspect
- 处理：重命名为inspect_layout.py，后续helper命名避开inspect/json/typing等标准库名
- 状态：已修正

- 再犯 2026-11-23：后续Datain脚本导入dataclasses时报inspect.signature不存在
