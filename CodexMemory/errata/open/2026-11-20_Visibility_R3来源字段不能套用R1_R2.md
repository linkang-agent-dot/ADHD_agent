# Visibility R3来源字段不能套用R1/R2

- 日期：2026-11-20
- 现象：探索RemainingR3语义JSON时直接取source_fields_audit出现KeyError；R3字段审计是独立的前窗20_原字段复核.json。
- 根因：不同已批宿主版本的数据结构和原始Night枚举不同，沿用R1/R2字段位置和type=0假设。
- 处理：按R3冻结input指向宿主与独立原字段审计接入，逐项核SHA；保留原枚举2147483647/0和原激活状态，按capture root SHA而不是副本文件名绑定。无源数据修改。
- 状态：已修正
