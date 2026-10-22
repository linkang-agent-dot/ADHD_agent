# ods_user_asset误用ds分区列

- 日期：2026-08-24
- 现象：Trino提示Column ds cannot be resolved
- 根因：沿用了其他表的ds分区习惯，未按已查schema使用ods_user_asset真实分区列
- 处理：先DESCRIBE复核，改用partition_date或真实列后查询
- 状态：已修正

- 再犯 2026-08-24：JOIN USING后SELECT d.activity报Column cannot be resolved
