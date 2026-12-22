WITH dig AS (SELECT user_id, sum(change_count) used FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05'
   AND created_at >= TIMESTAMP '2026-09-28 08:00:00' AND created_at < TIMESTAMP '2026-10-05 08:00:00'
   AND asset_id='Item_8501001' AND change_type='2' AND reason_id='dig_keys' AND user_id<>'2105947' GROUP BY 1),
lv AS (SELECT user_id, max(server_id) sid, max(try_cast(json_extract_scalar(attribute1,'$.levelId') AS integer)) maxlv FROM v1090.ods_user_activity
   WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05' AND activity_type='19' AND json_extract_scalar(attribute1,'$.activityCfgID')='108501' GROUP BY 1),
o AS (SELECT user_id, sum(pay_price) s FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05'
   AND created_at >= TIMESTAMP '2026-09-28 08:00:00' AND created_at < TIMESTAMP '2026-10-05 08:00:00' AND pay_status=1 AND actual_charge>0
   AND iap_id IN ('208501','208502','208503','208504','208505','208506','208507','208511','208512','208513','208514','208515','208516','208517','208518','208519','208520','208521','208522','208523','208524','208525','208561','208562','13701','13702','13703','13704','13705','208531','208532','208533','2108501') GROUP BY 1)
SELECT lv.user_id, lv.sid, coalesce(dig.used,0) used, lv.maxlv, coalesce(o.s,0) dig_spend FROM lv LEFT JOIN dig ON dig.user_id=lv.user_id LEFT JOIN o ON o.user_id=lv.user_id
