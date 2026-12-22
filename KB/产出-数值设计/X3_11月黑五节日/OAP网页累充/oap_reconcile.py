"""OAP 返利对账：已领返利 vs 网页实付推算进度（逐人）。用法: python oap_reconcile.py [开始 '2026-11-23 08:00:00']
判定：已领每档金额能否按档位一一对上、领到的最高档 ≤ 实付进度够到的档。OVER=多领(🔴)，OK=已领⊆应得，PENDING=还有档没领。
"""
import sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
st = sys.argv[1] if len(sys.argv)>1 else "2026-11-23 08:00:00"
TH=[100,500,1000,3000,5000,10000,15000,20000,40000,60000,80000,100000]
RW=[5,20,25,100,200,500,750,750,3000,4000,4000,4000]
q=lambda s: execute_sql(s,"TRINO_HF")
mx=q(f"SELECT max(created_at) m FROM v1090.ods_user_asset WHERE partition_date>='{st[:10]}' AND asset_id='Item_1700'")[0]["m"]
got={}
for r in q(f"""SELECT user_id, CAST(change_count AS bigint) c FROM v1090.ods_user_asset WHERE partition_date>='{st[:10]}' AND asset_id='Item_1700' AND change_type='1' AND reason_id='oap_topup_deliver'"""):
    got.setdefault(r['user_id'],[]).append(r['c'])
if not got: print("无返利记录"); sys.exit()
ids=",".join(f"'{u}'" for u in got)
prog={r['user_id']:r['p'] for r in q(f"""SELECT user_id, sum(CASE WHEN CAST(change_count AS bigint)%105=0 THEN CAST(change_count AS bigint)*100/105 WHEN CAST(change_count AS bigint)=550 THEN 500 ELSE CAST(change_count AS bigint) END) p
 FROM v1090.ods_user_asset WHERE partition_date>='{st[:10]}' AND asset_id='Item_1700' AND reason_id='web_charge' AND change_type='1' AND created_at>=TIMESTAMP '{st}' AND user_id IN ({ids}) GROUP BY 1""")}
claw=q(f"""SELECT user_id, reason_id, sum(CAST(change_count AS bigint)) s FROM v1090.ods_user_asset WHERE partition_date>='{st[:10]}' AND asset_id='Item_1700' AND change_type='2' AND reason_id<>'inner_coin' GROUP BY 1,2""")
print(f"数据到 {mx} | 已领返利 {len(got)} 人 {sum(map(len,got.values()))} 笔 {sum(map(sum,got.values())):,} 金砖")
stat=Counter()
for u,cs in sorted(got.items(), key=lambda x:-sum(x[1])):
    p=prog.get(u,0); due=[RW[i] for i,t in enumerate(TH) if p>=t]
    extra=Counter(cs)-Counter(due); left=Counter(due)-Counter(cs)
    flag="OVER" if extra else ("OK" if not left else "PENDING")
    stat[flag]+=1
    print(f"  {flag:7} uid {u} 实付进度{p:>7,} 应得{len(due)}档{sum(due):>5} | 已领{len(cs)}笔{sum(cs):>5}" + (f" 多领{dict(extra)}" if extra else "") + (f" 未领{sum(left.elements())}" if left else ""))
print("汇总:", dict(stat), "| 追回/扣减:", claw or "无")
