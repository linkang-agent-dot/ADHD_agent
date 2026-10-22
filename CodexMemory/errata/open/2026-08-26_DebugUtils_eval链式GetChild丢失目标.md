# DebugUtils eval链式GetChild丢失目标

- 日期：2026-08-26
- 现象：用eval链式调用GameObject.Find后继续transform.GetChild时目标丢失并触发NullReference
- 根因：DebugUtils eval链式实例调用存在已知target传递限制，复杂链式表达式不可靠
- 处理：停止用复杂eval链；改用最简表达式或落静态Editor工具后invoke
- 状态：已修正
