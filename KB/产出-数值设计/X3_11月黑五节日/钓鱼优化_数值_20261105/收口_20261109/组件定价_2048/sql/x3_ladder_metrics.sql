WITH w AS (SELECT * FROM (VALUES ('周年','2026-09-04','2026-10-05'),('万圣','2026-10-16','2026-11-07'),('近7日','2026-11-03','2026-11-09')) t(p,s,e)), b AS (
SELECT w.p,o.user_id,o.iap_id,o.pay_price FROM v1090.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
WHERE o.partition_date BETWEEN '2026-09-04' AND '2026-11-09' AND o.pay_status=1 AND o.actual_charge>0 AND try_cast(o.server_id AS integer) BETWEEN 1000 AND 1870), den AS (SELECT p,count(DISTINCT user_id) payers FROM b GROUP BY 1)
SELECT b.p,b.iap_id,count(*) orders,count(DISTINCT b.user_id) buyers,round(sum(b.pay_price),2) revenue,max(d.payers) payers
FROM b JOIN den d ON b.p=d.p WHERE b.iap_id IN ('19242','19243','19244','19245','19246','19400','210617','210921') GROUP BY 1,2 ORDER BY 1,2