from fetch import *
t=""" SELECT cohort,d, count(*) buyers, max(rev) topone, sum(rev) rev, sum(if(rn<=5,rev,0)) top5
FROM (SELECT cohort,d,rev,row_number() OVER(PARTITION BY cohort,d ORDER BY rev DESC) rn 
FROM (SELECT cohort,d,server_id,user_id,sum(pay_price) rev FROM o GROUP BY 1,2,3,4)) GROUP BY 1,2 ORDER BY 1,2"""
queries['concentration']=s+','+o+t
queries['achievements_recent']=s+','+o+""" SELECT cohort,server_id,d,iap_id, count(*) n, sum(pay_price) rev
FROM o WHERE iap_id IN ('2808012','2808013','2808014','2808015','2808016','2808017','2808018','2808019','2808020','2808021','2808022') GROUP BY 1,2,3,4 ORDER BY 2,3,4"""
queries['first_sku']=s+f""", p AS (
SELECT s.cohort,f.server_id,f.user_id,{age} d, iap_id, pay_price,
row_number() OVER(PARTITION BY f.server_id,user_id ORDER BY f.created_at,order_id NULLS LAST, iap_id) n
{order_from} AND f.created_at<date_add('day',7,s.t0) AND user_id IS NOT NULL)
SELECT cohort,CASE WHEN d<=3 THEN 'D1–3' ELSE 'D4–7' END win,iap_id,count(*) firsts,sum(pay_price) rev
FROM p WHERE n=1 GROUP BY 1,2,3 ORDER BY 1,2,4 DESC"""
queries['sku_windows']=s+','+o+f""", sliced AS (
SELECT cohort, server_id, user_id, iap_id, pay_price,w
FROM o CROSS JOIN UNNEST(if(d<=32,ARRAY[0,{stage}],ARRAY[{stage}])) t(w))
SELECT cohort,w,iap_id,grouping(iap_id) is_total,count(DISTINCT {uids}) buyers,sum(pay_price) rev
FROM sliced GROUP BY GROUPING SETS ((cohort,w,iap_id),(cohort,w)) ORDER BY 1,2,4 DESC,6 DESC"""
with ThreadPoolExecutor(max_workers=2) as ex:
 list(ex.map(run,sys.argv[1:] or ['concentration','achievements_recent','first_sku','sku_windows']))
