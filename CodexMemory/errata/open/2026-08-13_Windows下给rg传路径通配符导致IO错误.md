# Windows下给rg传路径通配符导致IO错误

- 日期：2026-08-13
- 现象：用rg检索MemorialCardPreview/*.cs时Windows路径通配符未展开，报文件名语法错误
- 根因：违反rg路径参数不展开通配符规则
- 处理：改为传目录并用-g '*.cs'过滤
- 状态：已修正

- 再犯 2026-11-25：M4只读复核用rg GiftMeta*路径发生os error123
