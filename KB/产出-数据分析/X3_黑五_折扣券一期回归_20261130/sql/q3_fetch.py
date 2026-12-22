"""窗口内挂券 SKU 原价单明细（判勾选框/金砖不足/ iOS 未挂券的痕迹）+ 用券单逐单（价位分布）。"""
from q import q
from q1_fetch import SRV, ORD, SKUT, W0, W1
q(f"""WITH {SRV},{ORD},{SKUT}
SELECT o.user_id,o.server_id,o.iap_id,o.pay_price,o.cur,o.created_at, CASE WHEN o.pay_price < s.lp-0.01 THEN 1 ELSE 0 END disc, s.lp, s.dp
FROM ord o JOIN sku s ON o.iap_id=s.pack WHERE o.created_at>=TIMESTAMP '2026-11-23 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 08:00:00'""", "cov_orders")
q(f"""SELECT o.user_id, o.platform, count(*) n FROM v1090.ods_user_order o WHERE o.partition_date BETWEEN '2026-11-26' AND '2026-11-29' AND o.pay_status=1 AND o.actual_charge>0
 AND o.created_at>=TIMESTAMP '{W0}' AND o.created_at<TIMESTAMP '{W1}' GROUP BY 1,2""", "user_platform", limit=60000)
