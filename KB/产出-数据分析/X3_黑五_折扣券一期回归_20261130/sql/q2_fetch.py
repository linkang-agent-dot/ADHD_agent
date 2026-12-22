"""大盘逐游戏日：总付费、付费人数、挂券SKU、双倍券专区 3740001-019、黑五礼包 3735001-009（82 服）。"""
from q import q
from q1_fetch import SRV, ORD, SKUT
q(f"""WITH {SRV},{ORD},{SKUT}
SELECT date(o.created_at - INTERVAL '8' HOUR) gd,
  CASE WHEN s.pack IS NOT NULL THEN 'cov' WHEN o.iap_id BETWEEN '3740001' AND '3740019' AND length(o.iap_id)=7 THEN 'x2' 
       WHEN o.iap_id BETWEEN '3735001' AND '3735009' AND length(o.iap_id)=7 THEN 'bf3735' ELSE 'other' END grp,
  count(*) n, count(DISTINCT o.user_id) u, sum(o.pay_price) rev
FROM ord o LEFT JOIN sku s ON o.iap_id=s.pack WHERE o.created_at>=TIMESTAMP '2026-11-12 08:00:00'
GROUP BY 1,2 ORDER BY 1,2""", "daily_grp")
q(f"""WITH {SRV},{ORD}
SELECT date(o.created_at - INTERVAL '8' HOUR) gd, count(DISTINCT o.user_id) payers, sum(o.pay_price) rev
FROM ord o WHERE o.created_at>=TIMESTAMP '2026-11-12 08:00:00' GROUP BY 1 ORDER BY 1""", "daily_total")
