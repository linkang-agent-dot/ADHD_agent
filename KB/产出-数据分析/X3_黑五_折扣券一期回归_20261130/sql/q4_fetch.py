"""窗口内买过挂券 SKU 的人的券流水（逐条），用来还原每笔原价单下单时手里有没有对应券。"""
from q import q
from q1_fetch import W0
q(f"""WITH b AS (SELECT DISTINCT user_id FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-26' AND '2026-11-29' AND pay_status=1
   AND iap_id IN ('207104','207106','207108','207110','207112','208503','208504','208505','208506','208507','280002','280004','280005'))
SELECT a.user_id,a.asset_id,a.change_type,a.reason_id,a.created_at,cast(a.change_count AS bigint) c FROM v1090.ods_user_asset a JOIN b ON a.user_id=b.user_id
WHERE a.partition_date BETWEEN '2026-11-26' AND '2026-11-30' AND a.asset_id IN ('Item_1278','Item_1279') AND a.created_at>=TIMESTAMP '{W0}'""", "coupon_flow_buyers")
