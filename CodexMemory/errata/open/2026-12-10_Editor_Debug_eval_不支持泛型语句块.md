# Editor Debug eval 不支持泛型语句块

- 日期：2026-12-10
- 现象：R18 AssetDatabase Refresh 首次用 eval 传 new System.Func<string> 报无法识别字符 <，未执行。
- 根因：EditorDebugMCP eval 是自定义表达式解析器，不是完整 C# 编译器。
- 处理：改用 R17 已验证的持久 CoPlay execute_code 桥批量跑刷新、编译、导入检查和取证。
- 状态：已修正
