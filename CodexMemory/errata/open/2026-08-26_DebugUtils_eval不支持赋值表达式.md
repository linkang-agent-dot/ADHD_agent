# DebugUtils eval不支持赋值表达式

- 日期：2026-08-26
- 现象：用eval设置UnityEditor.EditorApplication.isPlaying=false，ExpressionParser无法识别等号
- 根因：eval仅支持表达式求值，不支持赋值语句
- 处理：改用invoke调用属性setter或已提供的编辑器控制方法
- 状态：已修正

- 再犯 2026-08-31：用 client.py eval 执行 UnityEditor.EditorApplication.isPlaying=false，解析器在等号处报 FormatException

- 再犯 2026-08-31：用 client.py eval 执行 EditorApplication.isPlaying = false 返回无法识别等号

- 再犯 2026-11-02：eval --code isPlaying = false报无法识别等号
