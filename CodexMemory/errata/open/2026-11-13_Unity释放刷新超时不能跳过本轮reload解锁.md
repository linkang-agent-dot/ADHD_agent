# Unity释放刷新超时不能跳过本轮reload解锁

- 日期：2026-11-13
- 现象：v6覆盖14个目标后AllowAutoRefresh静态HTTP超时，finally异常导致后续Unlock未执行，CanReloadAssemblies=False。
- 根因：连续两个释放动作放在同一finally且未隔离首个动作异常；接口超时不等于Unity没有执行。
- 处理：依据本轮确实获取一次锁的记录，只释放该owned锁一次；CanReload回读True并Refresh恢复原生重编。后续用嵌套try/finally保证各自释放，超时以状态和编译回读核实，不盲目重复解锁。
- 状态：已修正
