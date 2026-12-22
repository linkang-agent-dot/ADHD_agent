SELECT user_id, server_id, created_at, event_id, asset_id, change_count,
  (SELECT max(created_at) FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-25') asset_watermark
FROM iceberg.v1090.ods_user_asset
WHERE partition_date='2026-11-25' AND change_type='1' AND reason_id='activity_battle_pass_score_reward'
  AND user_id IN ('2410187','1831239','2475733','2022167','2196732','1859440','2003684','2669473')
  AND created_at >= TIMESTAMP '2026-11-25 10:48:00'
ORDER BY user_id, created_at
