import sys, json
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
def dist(u_sql, rd):
    return execute_sql(f"""WITH u AS ({u_sql}),
     r AS (SELECT user_id, max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{rd}' GROUP BY 1),
     j AS (SELECT COALESCE(r.rlevel,'未分级') lv, u.n FROM u LEFT JOIN r ON u.user_id=r.user_id WHERE u.n>0)
    SELECT lv, count(*) users, sum(n) total, avg(n) avg_n, approx_percentile(n,0.5) p50, approx_percentile(n,0.9) p90,
      approx_percentile(n,0.99) p99, max(n) mx FROM j GROUP BY ROLLUP(lv) ORDER BY total DESC""", 'TRINO_HF')
REC = "SELECT user_id, sum(change_count) n FROM v1090.ods_user_asset WHERE asset_id='{a}' AND reason_id='item_op_activity_close_item_recycle' AND change_type='2' AND partition_date BETWEEN '{d0}' AND '{d1}' GROUP BY 1"
out = {}
for name,a,d0,d1,rd in [('1227周年期1回收(09-28批)','Item_1227','2026-09-28','2026-10-15','2026-09-10'),
                        ('1227周年期2回收(10-16批)','Item_1227','2026-10-16','2026-10-25','2026-09-27'),
                        ('1235万圣回收(10-26起)','Item_1235','2026-10-26','2026-11-05','2026-10-12')]:
    out[name] = {'口径':f'{a} 活动结束回收 change_type2 {d0}~{d1}；R级快照{rd}','rows':dist(REC.format(a=a,d0=d0,d1=d1), rd)}
# 1202 当前余额 = 累计获得 - 累计消耗（数仓全量）
pre = execute_sql("SELECT count(*) c, sum(change_count) n FROM v1090.ods_user_asset WHERE asset_id='Item_1202' AND partition_date<'2026-07-01'", 'TRINO_HF')
out['1202早于07-01的流水'] = pre
BAL = """SELECT user_id, sum(CASE WHEN change_type='1' THEN change_count ELSE -change_count END) n
  FROM v1090.ods_user_asset WHERE asset_id='Item_1202' GROUP BY 1"""
out['1202当前余额(流水净额,截至11-05)'] = {'口径':'Item_1202 全量流水 获得-消耗；R级快照2026-11-04','rows':dist(BAL,'2026-11-04')}
for k,v in out.items():
    print('==',k); rows = v['rows'] if isinstance(v,dict) else v
    [print(x) for x in (rows or [])]
json.dump(out, open('ground_truth_analog.json','w',encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
