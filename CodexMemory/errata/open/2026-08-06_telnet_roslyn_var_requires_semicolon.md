# Telnet Roslyn 变量声明必须带分号

- 日期：2026-08-06
- 场景：Center telnet 中构造活动与排行榜变量测试结算邮件。
- 错误：发送 `var x = ...` 时省略行尾分号。
- 结果：CS1002 `; expected`，后续引用变量连续 CS0103；结算方法未执行，数据未改变。
- 正确做法：Roslyn telnet 中表达式可省分号，但变量声明/语句必须使用完整 C# 语句并加 `;`。
- 防复发：批量 telnet 脚本先单条声明并确认成功，再执行依赖该变量的后续命令。

- 再犯（由 2026-08-06_x3_telnet_hotfix_type_requires_refs_reload.md 合并，2026-08-11）
