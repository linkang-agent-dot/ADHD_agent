-- 分母参考：各期转盘有付费抽（带 reason_sub_id 后）的玩家数，及转满 ≥450 券人数
SELECT reason_sub_id, count(*) spinners, sum(CASE WHEN t>=450 THEN 1 ELSE 0 END) ge450, min(d) mn, max(d) mx FROM (
  SELECT reason_sub_id, user_id, sum(TRY_CAST(change_count AS bigint)) t, min(partition_date) d
  FROM iceberg.v1090.ods_user_asset WHERE asset_id='Item_1067' AND change_type='2' AND reason_id='lucky_wheel' AND reason_sub_id IN ('1001','1002','1011')
  GROUP BY 1,2) GROUP BY 1 ORDER BY 1
