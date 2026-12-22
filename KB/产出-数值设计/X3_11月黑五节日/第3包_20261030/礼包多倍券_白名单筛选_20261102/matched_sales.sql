WITH reg AS (SELECT user_id,min(register_time) rt FROM iceberg.v1090.dl_new_user GROUP BY 1),
 cohort AS (SELECT * FROM reg WHERE rt>=TIMESTAMP '2026-08-04 00:00:00' AND rt<TIMESTAMP '2026-09-01 00:00:00'),
 login_days AS (SELECT distinct x.user_id,x.partition_date,
 date_diff('day',cast(c.rt as date),cast(x.partition_date as date)) age
 FROM iceberg.v1090.dl_user_login_sum x JOIN cohort c ON x.user_id=c.user_id
 WHERE x.partition_date BETWEEN '2026-08-04' AND '2026-11-01'),
 survivor AS (SELECT user_id FROM login_days GROUP BY 1 HAVING count_if(age BETWEEN 8 AND 30)>0 AND count_if(age BETWEEN 61 AND 90)>0),
 od AS (SELECT x.*,date_diff('day',cast(c.rt as date),cast(x.partition_date as date)) age
 FROM iceberg.v1090.ods_user_order x JOIN cohort c ON x.user_id=c.user_id JOIN survivor s ON x.user_id=s.user_id
 WHERE x.partition_date BETWEEN '2026-08-04' AND '2026-11-01' AND x.pay_status=1 AND x.actual_charge>0),
 orders AS (SELECT *,CASE WHEN age BETWEEN 8 AND 30 THEN 'D8-30' WHEN age BETWEEN 61 AND 90 THEN 'D61-90' ELSE 'other' END phase FROM od)
SELECT phase,iap_id,user_id,count(*) orders,count(distinct partition_date) buying_days,
 round(sum(pay_price),2) gmv FROM orders WHERE phase<>'other' AND iap_id IN ('11600','11601','11602','10101','10102','10103','10104','10109','10199','4903006','4903007','11500','11501','11502','11000','11001','11002','11003','11004','11005','11400','500031','500032','500033','2009001','2009002','2009101','10029','10034','10036','19220','19221','2006010','220004','2810005','2810006','2810016','2810042','2810043','2810045') GROUP BY 1,2,3