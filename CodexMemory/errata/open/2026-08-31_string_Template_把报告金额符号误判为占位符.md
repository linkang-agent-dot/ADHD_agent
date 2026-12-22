# string.Template 把报告金额符号误判为占位符

- 日期：2026-08-31
- 现象：D7纪念卡报告生成时 ValueError: Invalid placeholder，定位到 HTML 模板内美元金额符号
- 根因：使用 string.Template 时未将模板中的字面量美元符号转义为双美元符号
- 处理：模板内固定金额符号改为双美元，动态金额继续由占位符注入；重新编译生成并验证
- 状态：已修正
