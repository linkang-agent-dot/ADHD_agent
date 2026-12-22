"""Recheck anniversary W4 acquisition; read-only warehouse, fixed historical scope."""
import ast
import csv
import io
import json
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from query_trino import execute_sql

OUT = Path(__file__).resolve().parents[1] / "验收" / "上期海妖获取额度_20261030"
OUT.mkdir(parents=True, exist_ok=True)
OLD = Path(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_挖孔分R_20261008")
old_rows = json.loads((OLD / "rank.json").read_text(encoding="utf-8-sig"))
scope_source = Path(r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
scope_ast = ast.parse(scope_source.read_text(encoding="utf-8-sig"))
server_text = next(ast.literal_eval(n.value) for n in scope_ast.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="_ANNIV_SERVERS" for t in n.targets))
servers = server_text.split(",")
assert len(servers) == 96
sv = ",".join("'" + s + "'" for s in servers)
skus = [13701,13702,13703,13704,13705,2108501] + list(range(208501,208508)) + list(range(208511,208526)) + [208531,208532,208533,208561,208562]
iap = ",".join("'"+str(x)+"'" for x in skus)
queries = {
 "skin_flow": f"""SELECT asset_id,change_type,reason_id,count(*) events,count(DISTINCT user_id) players,sum(TRY_CAST(change_count AS bigint)) quantity,min(created_at) first_at,max(created_at) last_at
 FROM v1090.ods_user_asset WHERE asset_id IN ('Item_54001','Item_54002') AND partition_date BETWEEN '2026-09-28' AND '2026-10-08'
 AND server_id IN ({sv}) GROUP BY 1,2,3 ORDER BY 1,2,3""",
 "winners": f"""WITH winners AS (
 SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE asset_id='Item_54001' AND change_type='1' AND reason_id='Mail'
 AND partition_date BETWEEN '2026-10-04' AND '2026-10-08' AND server_id IN ({sv})),
 shovel AS (SELECT a.user_id,sum(TRY_CAST(a.change_count AS bigint)) used FROM v1090.ods_user_asset a JOIN winners w ON a.user_id=w.user_id
 WHERE a.asset_id='Item_8501001' AND a.change_type='2' AND a.partition_date BETWEEN '2026-09-28' AND '2026-10-05'
 AND a.created_at>=TIMESTAMP '2026-09-28 08:00:00' AND a.created_at<TIMESTAMP '2026-10-05 08:00:00'
 AND a.server_id IN ({sv}) GROUP BY 1),
 spend AS (SELECT o.user_id,sum(o.pay_price) usd FROM v1090.ods_user_order o JOIN winners w ON o.user_id=w.user_id
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.iap_id IN ({iap}) AND o.partition_date BETWEEN '2026-09-28' AND '2026-10-05'
 AND o.created_at>=TIMESTAMP '2026-09-28 08:00:00' AND o.created_at<TIMESTAMP '2026-10-05 08:00:00'
 AND o.server_id IN ({sv}) GROUP BY 1)
 SELECT w.user_id,s.used,COALESCE(p.usd,0) usd FROM winners w LEFT JOIN shovel s ON w.user_id=s.user_id LEFT JOIN spend p ON w.user_id=p.user_id ORDER BY s.used DESC""",
}
result = {"run_utc": datetime.now(timezone.utc).isoformat(), "datasource":"TRINO_HF", "servers":servers,"iap_ids":skus,"period_beijing":["2026-09-28 08:00:00","2026-10-05 08:00:00"],"claim_observation_end":"2026-10-08 inclusive","historical_source":str(OLD / "rank.json"),"results":{}}
cached = json.loads((OUT / "warehouse_recheck.json").read_text(encoding="utf-8")) if "--summarize-existing" in sys.argv else None
if cached:
 result["run_utc"] = cached["run_utc"]
for name,sql in queries.items():
 (OUT / (name+".sql")).write_text(sql,encoding="utf-8")
 response = cached["results"][name] if cached else execute_sql(sql,limit=1000,datasource="TRINO_HF")
 rows = response["data"] if isinstance(response,dict) else response
 assert len(rows)<1000, "possible truncation"
 result["results"][name]=rows
 (OUT / "warehouse_recheck.json").write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
 print(name,len(rows),flush=True)
w=result["results"]["winners"]
assert w and all(x["used"] is not None for x in w)
result["summary"]={"winner_count":len(w),**{k:{"min":min(float(x[k]) for x in w),"median":statistics.median(float(x[k]) for x in w),"max":max(float(x[k]) for x in w),"sum":sum(float(x[k]) for x in w)} for k in ["used","usd"]}}
result["historical_exact_winner_set_match"]={x["user_id"] for x in w}=={x["user_id"] for x in old_rows if x["skin"]==1}
(OUT / "warehouse_recheck.json").write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
print(json.dumps(result["summary"],ensure_ascii=False),flush=True)
