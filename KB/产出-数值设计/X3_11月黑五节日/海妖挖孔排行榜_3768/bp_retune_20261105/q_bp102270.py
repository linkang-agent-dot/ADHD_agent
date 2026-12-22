import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
out={}
out['window']=execute_sql("""SELECT min(activity_start_time) st, max(activity_end_time) et, count(DISTINCT server_id) servers, count(DISTINCT target_id) users
  FROM v1090.ods_user_activity WHERE partition_date>='2026-09-01' AND json_extract_scalar(attribute1,'$.activityCfgID')='102270'""",'TRINO_HF')
json.dump(out,open('gt_bp102270.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str); print(out['window'],flush=True)
out['levels']=execute_sql("""WITH u AS (SELECT target_id uid, max(activity_step) lv FROM v1090.ods_user_activity
   WHERE partition_date>='2026-09-01' AND json_extract_scalar(attribute1,'$.activityCfgID')='102270' GROUP BY 1),
 r AS (SELECT user_id, max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='2026-09-10' GROUP BY 1),
 j AS (SELECT COALESCE(r.rlevel,'未分级') rl, u.lv FROM u LEFT JOIN r ON u.uid=r.user_id)
 SELECT rl, count(*) n, avg(lv) avg_lv, approx_percentile(lv,0.5) p50, approx_percentile(lv,0.9) p90,
   sum(CASE WHEN lv>=20 THEN 1 ELSE 0 END) full_n, sum(CASE WHEN lv>=10 THEN 1 ELSE 0 END) ge10
 FROM j GROUP BY ROLLUP(rl) ORDER BY n DESC""",'TRINO_HF')
json.dump(out,open('gt_bp102270.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for x in out['levels']: print(x)
