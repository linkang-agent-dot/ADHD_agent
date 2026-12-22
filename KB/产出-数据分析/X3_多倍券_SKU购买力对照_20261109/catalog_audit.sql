WITH target(iap_id) AS (VALUES ('11600'),('11601'),('11602'),('4903005'),('4903006'),('4903007'),('4903008'),('2810002'),('2810003'),('2810004'),('2810005'),('2810006'),('2810007'),('2810008'),('2810016'),('2810017'),('2810018'),('2810019'),('2810020'),('2810021'),('2810025'),('2810026'),('2810027'),('2810028'),('2810029'),('2810030'),('2810031'),('2810032'),('2810033'),('2810034'),('2810037'),('2810038'),('2810039'),('2810040'),('2810041'),('2810042'),('2810043'),('2810044'),('2810045'),('2810046'),('2810057'),('2810058'),('2810059'),('2810060'),('2810061'),('2810062'),('2810063'),('2810064'),('2810065'),('2810066'),('2810067'),('2810068'),('2810077'),('2810078'),('2810079'),('2810080'),('2810081'),('2810082'),('2810083'),('2810084'),('19220'),('19221')), wins(window) AS (VALUES ('30d'),('7d')),
src AS (SELECT * FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
AND pay_status=1 AND actual_charge>0), w AS (
SELECT '30d' window,* FROM src UNION ALL
SELECT '7d' window,* FROM src WHERE partition_date>='2026-11-02'),
a AS (SELECT window,iap_id,count(*) orders,count(distinct user_id) buyers,
round(sum(pay_price),2) gmv FROM w GROUP BY 1,2)
SELECT wins.window,t.iap_id,coalesce(a.orders,0) orders,coalesce(a.buyers,0) buyers,
coalesce(a.gmv,0) gmv FROM target t CROSS JOIN wins
LEFT JOIN a ON a.iap_id=t.iap_id AND a.window=wins.window ORDER BY 1,2