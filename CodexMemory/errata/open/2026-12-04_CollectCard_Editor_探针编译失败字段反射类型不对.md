# CollectCard Editor 探针编译失败字段反射类型不对

- 日期：2026-12-04
- 现象：R3 启动后原生 Console 可读，但探针 scriptCompilationFailed 为原生空值，导致 Play 前五项断言无法成立。
- 根因：Unity 2022.3.61f1c1 的 scriptCompilationFailed 在 EditorUtility 上，不在 EditorApplication 上，空值不是 False。
- 处理：对实际程序集列反射成员确认 EditorUtility.get_scriptCompilationFailed，再修探针重跑和逐项核实。
- 状态：已修正
