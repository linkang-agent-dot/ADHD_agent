WITH reg AS (SELECT user_id,min(register_time) rt FROM iceberg.v1090.dl_new_user GROUP BY 1),
 l AS (SELECT distinct x.user_id,x.partition_date,date_diff('day',cast(a.rt as date),cast(x.partition_date as date)) age
 FROM iceberg.v1090.dl_user_login_sum x LEFT JOIN reg a ON x.user_id=a.user_id
 WHERE x.partition_date BETWEEN '2026-10-03' AND '2026-11-01'),
 a AS (SELECT *,CASE WHEN age IS NULL THEN 'unknown' WHEN age<0 THEN 'negative'
 WHEN age<=7 THEN 'D0-7' WHEN age<=30 THEN 'D8-30' WHEN age<=60 THEN 'D31-60'
 WHEN age<=90 THEN 'D61-90' WHEN age<=180 THEN 'D91-180' ELSE 'D181+' END phase FROM l)
 SELECT phase,count(*) active_userdays,count(distinct user_id) active_users FROM a GROUP BY 1