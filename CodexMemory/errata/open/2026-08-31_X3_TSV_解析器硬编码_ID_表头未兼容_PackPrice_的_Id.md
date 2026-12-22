# X3 TSV 解析器硬编码 ID 表头未兼容 PackPrice 的 Id

- 日期：2026-08-31
- 现象：读取 PackPrice 时按 StartsWith('ID\\t') 找字段行返回 null，随后 Split 报 null-valued expression
- 根因：假设所有 TSV 主键表头都严格大写 ID，未兼容 PackPrice 使用 Id
- 处理：后续字段行匹配改为首列大小写不敏感等于 id，并在 Split 前显式判空；本轮用原始行核实价格
- 状态：已修正
