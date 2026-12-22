"""User-requested latest seven complete UTC days, all content, mid-R.

Reuse pre-period R classification from the approved historical analysis.
Do not define mid-R using spending during the measurement window.
"""
from query_spend_baskets import ctes
from query_current_coverage import query
from concurrent.futures import ThreadPoolExecutor, as_completed

start,end,base='2026-10-23','2026-10-30','2026-10-22'
head=ctes(start,end,base)
jobs={
 'midR_current7_baskets':head+""" SELECT rb,level_source,user_id,server_scope,iap_id,
   round(pay_price,2) price,count(*) orders,round(sum(pay_price),2) gmv
   FROM purchases WHERE rb='中R' GROUP BY 1,2,3,4,5,6""",
 'midR_current7_active':head+f""" SELECT l.rb,l.level_source,
   count(distinct o.user_id) active_users FROM iceberg.v1090.ods_user_login o
   JOIN levels l ON o.user_id=l.user_id
   WHERE o.partition_date BETWEEN '{start}' AND '{end}'
    AND o.created_at>=TIMESTAMP '{start} 08:00:00' AND o.created_at<TIMESTAMP '{end} 08:00:00'
    AND l.rb='中R' GROUP BY 1,2""",
 'midR_current7_level_audit':"""SELECT partition_date,count(*) rows,count(distinct user_id) users
   FROM iceberg.v1090.dl_user_rlevel_all_info
   WHERE partition_date=(SELECT max(partition_date) FROM iceberg.v1090.dl_user_rlevel_all_info WHERE partition_date<='2026-10-22')
   GROUP BY 1""",
}
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=3) as pool:
  futures={pool.submit(query,k,v):k for k,v in jobs.items()}
  for f in as_completed(futures):f.result()
