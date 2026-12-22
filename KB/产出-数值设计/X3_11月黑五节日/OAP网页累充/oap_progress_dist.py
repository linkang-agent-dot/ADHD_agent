"""OAP 累充：全体玩家进度分布（数仓推算，不是平台真值）。用法: python oap_progress_dist.py [开始 '2026-11-23 08:00:00'] [启用时刻 '2026-11-23 15:00:00']
进度 = 网页买金砖基础数(不含5%赠送)：count%105==0→count/1.05；550→500(2.4.99 送50)；其他按原数。created_at=北京时间。
"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
st = sys.argv[1] if len(sys.argv)>1 else "2026-11-23 08:00:00"
en = sys.argv[2] if len(sys.argv)>2 else "2026-11-23 15:00:00"
TH=[100,500,1000,3000,5000,10000,15000,20000,40000,60000,80000,100000]
RW=[5,20,25,100,200,500,750,750,3000,4000,4000,4000]
rows = execute_sql(f"""WITH a AS (SELECT user_id, created_at, CAST(change_count AS bigint) c FROM v1090.ods_user_asset
  WHERE partition_date>='{st[:10]}' AND asset_id='Item_1700' AND reason_id='web_charge' AND change_type='1' AND created_at>=TIMESTAMP '{st}'),
b AS (SELECT user_id, created_at, CASE WHEN c%105=0 THEN c*100/105 WHEN c=550 THEN 500 ELSE c END v FROM a)
SELECT user_id, sum(v) p, sum(CASE WHEN created_at<TIMESTAMP '{en}' THEN v ELSE 0 END) p_pre, max(created_at) last FROM b GROUP BY 1""","TRINO_HF")
mx = execute_sql(f"SELECT max(created_at) m FROM v1090.ods_user_asset WHERE partition_date>='{en[:10]}' AND reason_id='web_charge'","TRINO_HF")[0]["m"]
def tier(p): return sum(1 for t in TH if p>=t)
def due(p): return sum(r for t,r in zip(TH,RW) if p>=t)
n=len(rows); print(f"数据到 {mx} | {st}起网页买金砖 {n} 人，推算总进度 {sum(r['p'] for r in rows):,}，应返金砖合计 {sum(due(r['p']) for r in rows):,}")
dist={}
for r in rows: dist[tier(r['p'])]=dist.get(tier(r['p']),0)+1
print("最高达到档位分布（档号=第几档，门槛）：")
for k in sorted(dist): print(f"  第{k}档 门槛{TH[k-1] if k else 0:>6}: {dist[k]} 人")
pre_only=[r for r in rows if tier(r['p_pre'])>0]
print(f"启用前({en})订单就已够到至少第1档的: {len(pre_only)} 人；其中档位完全靠启用前订单的(启用后没再买): {sum(1 for r in pre_only if r['p']==r['p_pre'])} 人")
print(f"若平台不认启用前订单，受影响应返金砖: {sum(due(r['p'])-due(r['p']-r['p_pre']) for r in rows):,}")
top=sorted(rows,key=lambda r:-r['p'])[:10]
print("进度前10:"); [print(f"  uid {r['user_id']} 进度{r['p']:,} 启用前{r['p_pre']:,} 第{tier(r['p'])}档 应返{due(r['p'])}") for r in top]
import csv, os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"进度全量_{mx[:10]}.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["user_id","推算进度","其中启用前","达到第几档","应返金砖","最后一笔(北京)"])
    for r in sorted(rows,key=lambda r:-r['p']): w.writerow([r['user_id'],r['p'],r['p_pre'],tier(r['p']),due(r['p']),r['last']])
print("全量明细:", out)
