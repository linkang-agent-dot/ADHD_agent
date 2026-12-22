# Unity eval parser rejects verbatim string

- 日期：2026-09-02
- 现象：client.py eval ScreenCapture.CaptureScreenshot with CSharp verbatim string returned FormatException
- 根因：EditorDebugMCP simplified ExpressionParser does not support the CSharp @ string prefix
- 处理：Retry with an escaped normal string or use a static CSharp method invoked through reflection
- 状态：已修正

- 再犯 2026-09-12：client.py eval解析GetModule<LoginModule>时报无法识别字符<

- 再犯 2026-11-06：client.py eval new { ... } 报FormatException 无法识别花括号；未执行任何Unity状态变更。
