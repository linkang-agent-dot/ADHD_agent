# gdconfig稀疏检出漏data导致导表未知CExpression

- 日期：2026-08-27
- 现象：在只检出tsv/Tools/scripts/def的临时clone中运行ExportTable.py，ABTestSplit报未知字段类型CExpression。
- 根因：ExportTable还依赖仓库data/custom_types.json，稀疏检出未包含data目录。
- 处理：把data加入sparse-checkout后从Tools/table_exporter重跑，并核验InputPath/protoc成功。
- 状态：已修正

- 再犯 2026-08-31：ExportTable InputPath正确指向当前tsv，但首表ABTestSplit报未知类型CExpression

- 再犯 2026-09-01：QA sparse worktree ExportTable 在 ABTestSplit 报未知字段类型 CExpression

- 再犯 2026-09-01：ExportTable.py在ABTestSplit.Filter读取CExpression时exit1

- 再犯 2026-09-01：ExportTable识别CExpression失败并提示data/custom_types.json缺失

- 再犯 2026-11-04：读C:/x3/gdconfig/scripts/x3_skill_merge.md不存在

- 再犯 2026-11-17：官方导表报未知CExpression类型，退出1

- 再犯 2026-12-07：官方 ExportTable 在 ABTestSplit.Filter 读到未知 CExpression
