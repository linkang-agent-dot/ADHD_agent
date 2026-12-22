# exec_command 返回值被错误解构

- 日期：2026-08-19
- 现象：查询 dev Text 表重复 key 时，工具包装对 exec_command 返回值做了 output/rest 解构，违反已注入规则。
- 根因：没有坚持使用单变量接收并原样 text 输出的固定模板。
- 处理：后续统一 const result = await tools.exec_command(...); text(result)，不再解构或 spread。
- 状态：已修正

- 再犯 2026-11-16：仅返回 exec_command.output，yield 后 session_id 未被保留，随后下载产物尚未出现
