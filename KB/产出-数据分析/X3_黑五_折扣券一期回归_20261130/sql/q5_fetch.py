"""收入构成表的三件套：各组按窗口去重买家（82 服）。"""
from q import q
from q1_fetch import SRV, ORD, SKUT, W0, W1, PRE0
q(f"""WITH {SRV},{ORD},{SKUT}
SELECT CASE WHEN o.created_at>=TIMESTAMP '{W0}' THEN 'win' ELSE 'pre' END wk,
  CASE WHEN s.pack IS NOT NULL THEN 'cov' WHEN o.iap_id BETWEEN '3740001' AND '3740019' AND length(o.iap_id)=7 THEN 'x2'
       WHEN o.iap_id BETWEEN '3735001' AND '3735009' AND length(o.iap_id)=7 THEN 'bf3735' ELSE 'other' END grp,
  count(DISTINCT o.user_id) u, sum(o.pay_price) rev
FROM ord o LEFT JOIN sku s ON o.iap_id=s.pack WHERE o.created_at>=TIMESTAMP '{PRE0}' AND o.created_at<TIMESTAMP '{W1}' GROUP BY 1,2""", "grp_window")
