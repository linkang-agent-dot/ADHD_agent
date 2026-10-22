# DebugUtils eval不支持赋值表达式

- 日期：2026-08-26
- 现象：用eval设置UnityEditor.EditorApplication.isPlaying=false，ExpressionParser无法识别等号
- 根因：eval仅支持表达式求值，不支持赋值语句
- 处理：改用invoke调用属性setter或已提供的编辑器控制方法
- 状态：已修正
