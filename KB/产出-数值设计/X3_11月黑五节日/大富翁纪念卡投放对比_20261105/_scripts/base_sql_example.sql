
WITH c AS (
 SELECT user_id, reason_id, reason_sub_id, TRY_CAST(change_count AS bigint) n, created_at
 FROM v1090.ods_user_asset
 WHERE asset_id='Item_180090' AND change_type='1' AND partition_date>='2026-08-25'),
s AS (SELECT *, sum(n) OVER (PARTITION BY user_id ORDER BY created_at, n ROWS UNBOUNDED PRECEDING) cum FROM c),
u AS (
 SELECT user_id,
  sum(CASE WHEN reason_id='activity_reward' AND n>=2 THEN n ELSE 0 END) stage,
  sum(CASE WHEN reason_id='activity_reward' AND n=1 THEN 1 ELSE 0 END) puzzle,
  sum(CASE WHEN reason_id='item_op_activity_unclaimed_reward' THEN n ELSE 0 END) unclaimed,
  sum(CASE WHEN reason_sub_id='2801033' THEN n ELSE 0 END) k4,
  sum(CASE WHEN reason_sub_id='2801034' THEN n ELSE 0 END) k5,
  sum(CASE WHEN reason_sub_id='2801035' THEN n ELSE 0 END) k6,
  sum(CASE WHEN reason_sub_id='101348_134801' THEN n ELSE 0 END) exm,
  sum(CASE WHEN reason_sub_id='101348_134812' THEN n ELSE 0 END) ext,
  sum(n) tot,
  sum(CASE WHEN reason_id='activity_exchange' THEN greatest(0, cum - greatest(cum-n,20)) ELSE 0 END) exw,
  sum(CASE WHEN reason_id<>'activity_exchange' THEN greatest(0, cum - greatest(cum-n,20)) ELSE 0 END) othw
 FROM s GROUP BY 1),
k AS (
 SELECT user_id,
  sum(CASE WHEN reason_sub_id IN ('101348_134801','101348_134812') THEN TRY_CAST(change_count AS bigint) ELSE 0 END) coin_card,
  sum(TRY_CAST(change_count AS bigint)) coin_all
 FROM v1090.ods_user_asset
 WHERE asset_id='Item_1202' AND change_type='2' AND reason_id='activity_exchange'
   AND split_part(reason_sub_id,'_',1)='101348' AND partition_date>='2026-08-25'
 GROUP BY 1),
rl AS (SELECT user_id, rlevel FROM v1090.dl_user_rlevel_all_info
 WHERE game_cd=1090 AND partition_date=(SELECT max(partition_date) FROM v1090.dl_user_rlevel_all_info WHERE partition_date<='2026-09-03'))
SELECT u.*, COALESCE(k.coin_card,0) coin_card, COALESCE(k.coin_all,0) coin_all, COALESCE(rl.rlevel,'none') rl
FROM u LEFT JOIN k ON u.user_id=k.user_id LEFT JOIN rl ON u.user_id=rl.user_id
