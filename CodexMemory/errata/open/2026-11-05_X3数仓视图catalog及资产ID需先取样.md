# X3数仓视图catalog及资产ID需先取样

- 日期：2026-11-05
- 现象：X3 hive视图缺schema，iceberg没有日汇总表；裸数字ID维度查无记录；无分区max/min查询触发100GB扫描上限。
- 根因：元数据跨集群汇总不能当当前实际可用schema；X3资产为Item_前缀；无日期过滤会扫全历史。
- 处理：确认iceberg.v1090 dim_asset/ods_user_asset/dl_user_asset_h可用；从Item_资产名现查，限定日期分区，逐段聚合并保存原始SQL结果。
- 状态：已修正
