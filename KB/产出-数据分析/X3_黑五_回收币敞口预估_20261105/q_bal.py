import sys, json, os
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
OUT='ground_truth_balance.json'
out=json.load(open(OUT,encoding='utf-8')) if os.path.exists(OUT) else {}
JOBS=[('1202航海代币_当前余额','Item_1202','2026-11-04','2026-11-04'),
      ('1235万圣勋章_回收前一日余额','Item_1235','2026-10-25','2026-10-12'),
      ('1227周年勋章_期1回收前一日余额','Item_1227','2026-09-27','2026-09-10')]
for name,a,pd,rd in JOBS:
    if name in out: continue
    sql=f"""WITH u AS (SELECT user_id, max(balance) n FROM v1090.dl_active_user_asset_balance_d
       WHERE partition_date='{pd}' AND asset_id='{a}' AND balance>0 GROUP BY 1),
     r AS (SELECT user_id, max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{rd}' GROUP BY 1),
     j AS (SELECT COALESCE(r.rlevel,'未分级') lv, u.n FROM u LEFT JOIN r ON u.user_id=r.user_id)
    SELECT lv, count(*) users, sum(n) total, avg(n) avg_n, approx_percentile(n,0.5) p50, approx_percentile(n,0.9) p90,
      approx_percentile(n,0.99) p99, max(n) mx FROM j GROUP BY ROLLUP(lv) ORDER BY total DESC"""
    try:
        res=execute_sql(sql,'TRINO_HF')
    except Exception as e:
        res={'error':str(e)[:300]}
    out[name]={'口径':f'dl_active_user_asset_balance_d {a} balance>0 @pd={pd}；R级快照 dl_user_rlevel_all_info @{rd}','rows':res}
    json.dump(out,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
    print('==',name, flush=True); print(res, flush=True)
