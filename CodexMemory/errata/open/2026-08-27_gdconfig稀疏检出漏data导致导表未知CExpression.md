# gdconfig稀疏检出漏data导致导表未知CExpression

- 日期：2026-08-27
- 现象：在只检出tsv/Tools/scripts/def的临时clone中运行ExportTable.py，ABTestSplit报未知字段类型CExpression。
- 根因：ExportTable还依赖仓库data/custom_types.json，稀疏检出未包含data目录。
- 处理：把data加入sparse-checkout后从Tools/table_exporter重跑，并核验InputPath/protoc成功。
- 状态：已修正
