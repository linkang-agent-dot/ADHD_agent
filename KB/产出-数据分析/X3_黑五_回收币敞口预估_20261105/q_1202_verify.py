import sys, json, os
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
OUT='ground_truth_1202_verify.json'
out=json.load(open(OUT,encoding='utf-8')) if os.path.exists(OUT) else {}
JOBS={
 # 1) 各AO活动结束回收的实际日期：1057/1058/1202 都看，reason_sub_id=活动配置ID
 'A_回收流水按AO与日期': """SELECT asset_id, reason_sub_id, partition_date, count(DISTINCT user_id) u, sum(change_count) n
   FROM v1090.ods_user_asset WHERE asset_id IN ('Item_1057','Item_1058','Item_1202') AND reason_id LIKE '%recycle%'
   AND partition_date>='2026-07-01' GROUP BY 1,2,3 ORDER BY 3,1""",
 # 2) 1202 每日余额（活跃玩家余额表）
 'B_1202每日余额': """SELECT partition_date, count(DISTINCT user_id) holders, sum(balance) total
   FROM v1090.dl_active_user_asset_balance_d WHERE asset_id='Item_1202' AND balance>0 AND partition_date>='2026-07-01'
   GROUP BY 1 ORDER BY 1""",
 # 3) 1202 全部消耗 reason（不限 recycle 名字），按日
 'C_1202消耗按reason与日期': """SELECT partition_date, reason_id, reason_sub_id, count(DISTINCT user_id) u, sum(change_count) n
   FROM v1090.ods_user_asset WHERE asset_id='Item_1202' AND change_type='2' AND partition_date>='2026-07-01'
   GROUP BY 1,2,3 HAVING sum(change_count)>0 ORDER BY 1,5 DESC""",
}
for k,sql in JOBS.items():
    if k in out: continue
    try: res=execute_sql(sql,'TRINO_HF')
    except Exception as e: res={'error':str(e)[:300]}
    out[k]=res; json.dump(out,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
    print('done',k,len(res) if isinstance(res,list) else res, flush=True)
