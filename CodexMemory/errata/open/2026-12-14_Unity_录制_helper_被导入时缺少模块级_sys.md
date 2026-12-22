# Unity 录制 helper 被导入时缺少模块级 sys

- 日期：2026-12-14
- 现象：新 QA 自动录制退出，NameError: sys is not defined
- 根因：原 helper 只在 __main__ 代码块 import sys，新入口直接导入 prepare 后读取 sys.argv
- 处理：把 sys 移到 helper 模块顶部，退出 Play 后重跑新 QA 自动采集
- 状态：已修正
