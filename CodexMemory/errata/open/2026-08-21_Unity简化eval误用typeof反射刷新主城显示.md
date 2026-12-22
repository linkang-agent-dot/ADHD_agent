# Unity简化eval误用typeof反射刷新主城显示

- 日期：2026-08-21
- 现象：client.py eval 在 FindObjectOfType(typeof(UI.UIPlayerSkin)) 处返回 FormatException
- 根因：EditorDebugMCP 简化表达式解析器不支持 typeof 与复杂反射链
- 处理：停止使用简化eval做反射，改用既有 feval 运行时调试入口或简单公开调用
- 状态：已修正

- 再犯 2026-08-24：client.py eval 对 UnityEditor.EditorApplication.isPlaying = true 返回无法识别字符等号

- 再犯 2026-08-27：用client.py eval执行UnityEditor.EditorApplication.isPlaying = true返回FormatException无法识别等号

- 再犯 2026-08-31：用 client.py eval 判断 GameObject.Find(...) != null 时，表达式解析器在 ! 字符处 FormatException。
