SELECT iap_id, count(*) orders, count(distinct user_id) buyers, sum(pay_price) rev
FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date BETWEEN '2026-09-21' AND '2026-10-18'
 AND CAST(iap_id AS varchar) IN ('60001','60002','60003','60004','60100','60101','60102','60103','60104','60105','60106','60107','60108','60109','60110','60111')
GROUP BY 1 ORDER BY 1
