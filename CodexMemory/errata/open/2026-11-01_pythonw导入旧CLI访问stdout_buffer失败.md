# pythonw导入旧CLI访问stdout.buffer失败

- 日期：2026-11-01
- 现象：AICS监控在python.exe手动查询成功，计划任务pythonw无控制台时AttributeError，触发失败保留
- 根因：复用的旧检索器模块顶层无条件用sys.stdout.buffer重包装，pythonw的stdout为None；仅手动CLI验收未覆盖真实宿主差异
- 处理：在只读适配器导入时隔离临时内存stdout并恢复原流，不修改共享旧检索器；补stdout=None回归并重跑真实定时任务
- 状态：已修正

- 再犯 2026-11-02：快速元数据统计直接迭代tags遇到None报错
