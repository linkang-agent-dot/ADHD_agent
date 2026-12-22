# 官方ScanTID测试缺xlwt依赖

- 日期：2026-11-02
- 现象：本地复现Jenkins重复错误码时，Python3.14先因缺xlwt退出，尚未跑到实际扫描。
- 根因：ScanTID仍导入旧xls依赖，当前解释器未安装；requirements已明确列xlwt。
- 处理：按requirements仅把xlwt1.3.0装到任务专属Temp依赖目录，通过PYTHONPATH复现原1069001至6撞号，不改全局Python环境或扫描器。
- 状态：已修正
