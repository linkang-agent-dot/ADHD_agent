# PowerShell用-like匹配TSV表头时误把反引号t写成字面量

- 日期：2026-08-31
- 现象：读取ActvVisitPack字段行时索引为空并触发Index operation failed
- 根因：单引号字符串中的反引号t未按预期用于当前匹配写法，且后续未先判断索引是否为空
- 处理：TSV表头改用StartsWith('ID'+[char]9)或正则，并在索引使用前判空
- 状态：已修正

- 再犯 2026-08-31：用单引号-like匹配含制表符的ID字段行，导致字段和目标行均为null
