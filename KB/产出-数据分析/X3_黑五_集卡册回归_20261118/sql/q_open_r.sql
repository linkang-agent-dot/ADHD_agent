WITH rl AS (SELECT user_id, CASE WHEN pay_price>=1000 THEN '1超R' WHEN pay_price>=200 THEN '2大R' WHEN pay_price>=50 THEN '3中R' WHEN pay_price>0 THEN '4小R' ELSE '5非R' END r FROM v1090.dl_user_pay_info WHERE partition_date='2026-11-15'),
l AS (SELECT DISTINCT user_id FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00'),
ui AS (SELECT DISTINCT user_id FROM v1090.ods_pb_user_event WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND event_name='ui_win' AND created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00'),
op AS (SELECT DISTINCT user_id FROM v1090.ods_pb_user_event WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND event_name='ui_win' AND created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND json_extract_scalar(json_attrs,'$.win')='UICardBookFestival'),
o AS (SELECT DISTINCT user_id FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND pay_status=1 AND actual_charge>0),
h AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND change_type='1' AND asset_id BETWEEN 'Card_11232601' AND 'Card_11233109')
SELECT COALESCE(rl.r,'5非R') r, count(*) actives, count(ui.user_id) ui_cov, count(op.user_id) openers, count(o.user_id) payers,
 count(CASE WHEN o.user_id IS NOT NULL AND op.user_id IS NOT NULL THEN 1 END) payer_openers,
 count(CASE WHEN o.user_id IS NOT NULL AND ui.user_id IS NOT NULL THEN 1 END) payer_uicov,
 count(h.user_id) holders, count(CASE WHEN o.user_id IS NOT NULL AND h.user_id IS NOT NULL THEN 1 END) payer_holders
FROM l LEFT JOIN ui ON l.user_id=ui.user_id LEFT JOIN op ON l.user_id=op.user_id LEFT JOIN o ON l.user_id=o.user_id
LEFT JOIN h ON l.user_id=h.user_id LEFT JOIN rl ON l.user_id=rl.user_id GROUP BY 1 ORDER BY 1