"""二期挂券 SKU 在售核：老虎机币连锁 3791101~105 已有成交；航海 P3/P4 实例参与首末时刻（ods_user_activity，type0 预下发会提前出现，只作旁证）。"""
from q import q
q("""SELECT o.iap_id, count(*) n, count(DISTINCT o.user_id) u, round(sum(o.pay_price),2) usd, min(o.created_at) first_at, max(o.created_at) last_at
FROM iceberg.v1090.ods_user_order o WHERE o.partition_date BETWEEN '2026-11-28' AND '2026-12-01' AND o.pay_status=1 AND o.actual_charge>0
AND o.iap_id IN ('3791101','3791102','3791103','3791104','3791105') GROUP BY 1 ORDER BY 1""", "slot_orders")
q("""SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, min(created_at) mn, max(created_at) mx, count(DISTINCT user_id) u
FROM iceberg.v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-24' AND '2026-12-01'
AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('102817','102818','103746','103791','108502') GROUP BY 1""", "actv_span")
