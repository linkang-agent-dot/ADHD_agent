import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RCa=g["RCLASS"].replace("o.","a."); SV=g["_ANNIV_SERVERS"]
ids="'Item_15161','Item_15162','Item_15163','Item_15164','Item_15165','Item_15166','Item_15167','Item_15168','Item_15169','Item_15170','ShipSkin_23'"
r=execute_sql(f"""SELECT a.asset_id, a.change_type, a.reason_id, a.reason_sub_id, {RCa} rb, count(*) tx, count(distinct a.user_id) u, sum(a.change_count) n,
 min(a.partition_date) d0, max(a.partition_date) d1
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND a.asset_id IN ({ids}) AND TRY_CAST(a.server_id AS INTEGER) IN ({SV})
GROUP BY 1,2,3,4,5""","TRINO_HF")
json.dump(r,open("q9_blacksail.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
import collections as C
agg=C.defaultdict(lambda:[0,0,C.Counter(),"9","0"])
for x in r:
    k=(x["asset_id"],x["change_type"],x["reason_id"],x["reason_sub_id"])
    a=agg[k]; a[0]+=int(x["n"]); a[1]+=int(x["u"]); a[2][x["rb"]]+=int(x["u"]); a[3]=min(a[3],x["d0"]); a[4]=max(a[4],x["d1"])
L=[f"{k} 量{v[0]} 人{v[1]} {dict(v[2])} {v[3]}~{v[4]}" for k,v in sorted(agg.items())]
open("q9_out.txt","w",encoding="utf-8").write("\n".join(L))
print(len(r))
