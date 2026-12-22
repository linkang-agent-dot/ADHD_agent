import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import importlib.util
spec = importlib.util.spec_from_file_location("d", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
src = open(spec.origin, encoding="utf-8").read()
cfg = src.split("def query(sql")[0]
g = {"__file__": spec.origin}; exec(cfg.replace("import _anniv_bug_digest as bugdigest",""), g)
SF = g["SERVER_FILTER"]; REV = g["REV_EXPR"]
W = "o.partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-09-23 08:00:00'"
sql = f"""
SELECT o.iap_id, max(d.iap_id_name) nm, max(d.iap_type2) t2, round(avg(o.pay_price),2) price,
  round(sum({REV}),2) rev, count(*) orders, count(distinct o.user_id) buyers
FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id = d.iap_id
WHERE o.pay_status=1 AND {W} {SF}
GROUP BY o.iap_id ORDER BY rev DESC
"""
rows = execute_sql(sql, "TRINO_HF")
print(len(rows))
tot = execute_sql(f"SELECT round(sum({REV}),0) rev, count(distinct o.user_id) payers FROM v1090.ods_user_order o WHERE o.pay_status=1 AND {W} {SF}", "TRINO_HF")
print(tot)
json.dump({"rows": rows, "total": tot}, open("q1_iap.json","w",encoding="utf-8"), ensure_ascii=False, indent=0, default=str)
