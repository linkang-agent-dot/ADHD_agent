"""Read-only price-point analysis; reuse the existing Halloween report definitions."""
from pathlib import Path
import os, sys, json, subprocess, datetime, winreg

HERE = Path(__file__).resolve().parent
for name in ("DATAIN_API_KEY",):
    if not os.environ.get(name):
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            os.environ[name] = winreg.QueryValueEx(key, name)[0]

sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m

def save(name, obj):
    (HERE / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

probe = subprocess.run([sys.executable, "-X", "utf8", r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\get_game_info.py"], capture_output=True, encoding="utf-8")
(HERE / "Datain权限预检.log").write_text(probe.stdout + probe.stderr, encoding="utf-8")
assert probe.returncode == 0, "Datain access probe failed; inspect saved log"
snap = m.query("SELECT max(partition_date) snap FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date<='2026-10-15'", limit=5)[0]["snap"]
assert snap
packs = json.loads(Path(r"C:\ADHD_agent\KB\产出-数据分析\X3_9-10月规划目标达成_20261102\packs.json").read_text(encoding="utf-8"))
ids = ",".join("'" + str(x) + "'" for x in packs["hw_ids"])
start, end = m.LAUNCH_TS, "2026-11-03 08:00:00"
base = f"""WITH rl AS (
 SELECT user_id,max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info
 WHERE game_cd=1090 AND partition_date='{snap}' GROUP BY 1),
dim AS (SELECT iap_id,max(try_cast(iap_price AS double)) price,max(iap_id_name) nm FROM v1090.dim_iap GROUP BY 1),
od AS (SELECT o.user_id u,o.iap_id,
 CASE WHEN rl.rlevel='chaoR' THEN '超R' ELSE '大R' END tier,
 COALESCE(dim.price,try_cast(o.pay_price AS double)) price,dim.nm,
 CAST({m.REV_EXPR} AS double) rev,o.created_at,
 CASE WHEN o.iap_id IN ({ids}) THEN 1 ELSE 0 END isf
 FROM v1090.ods_user_order o JOIN rl ON rl.user_id=o.user_id
 LEFT JOIN dim ON dim.iap_id=o.iap_id
 WHERE o.pay_status=1 AND rl.rlevel IN ('chaoR','daR')
 AND {m.ts_where(start,end)} {m.SERVER_FILTER}),
s AS (SELECT od.*,'全游戏' scope FROM od UNION ALL SELECT od.*,'节日' scope FROM od WHERE isf=1)
"""
queries = {
 "price_gmv": base + "SELECT tier,scope,CASE WHEN grouping(price)=1 THEN NULL ELSE price END price,grouping(price) total_row,sum(rev) gmv,count(*) orders,count(distinct u) buyers,min(created_at) first_order,max(created_at) last_order FROM s GROUP BY GROUPING SETS ((tier,scope),(tier,scope,price)) ORDER BY 1,2,3",
 "price_repeat": base + ",up AS (SELECT tier,scope,price,u,count(*) n,sum(rev) gmv FROM s GROUP BY 1,2,3,4) SELECT tier,scope,price,count(*) buyers,count_if(n>=2) repeat_buyers,approx_percentile(n,0.5) median_orders_per_buyer,sum(n) orders,sum(gmv) gmv FROM up GROUP BY 1,2,3 ORDER BY 1,2,3",
 "product_top": base + "SELECT tier,scope,iap_id,max(nm) name,max(price) price,sum(rev) gmv,count(*) orders,count(distinct u) buyers FROM s GROUP BY 1,2,3 ORDER BY 6 DESC",
}
save("口径.json", {"fetched_at": datetime.datetime.now().astimezone().isoformat(), "R_definition": "官方节前固定快照，仅chaoR/daR；不估算漏快照者", "R_snapshot": snap, "start_BJT": start, "end_BJT_exclusive": end, "server_filter": m.SERVER_FILTER, "server_count": m.N_SERVERS, "revenue_expression": m.REV_EXPR, "price_definition": "名义美元价dim_iap.iap_price，缺失回退订单pay_price；实付GMV按REV_EXPR", "festival_whitelist": "11-02既有packs.json快照hw_ids", "whitelist_count": len(packs["hw_ids"])})
for name, sql in queries.items():
    (HERE / (name + ".sql")).write_text(sql, encoding="utf-8")
    output = HERE / (name + ".json")
    if output.exists():
        print(name, "cached", flush=True)
        continue
    rows = m.query(sql, limit=20000)
    assert len(rows) < 20000, "query rows truncated"
    save(name + ".json", rows)
    print(name, len(rows), flush=True)
print("QUERY_DONE", flush=True)
