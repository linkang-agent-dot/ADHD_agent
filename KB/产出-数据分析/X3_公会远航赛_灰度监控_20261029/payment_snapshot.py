"""Read-only paid-order snapshot for the deployed regatta pools.

Keeps SQL/results and uses each affected server's real reload completion as
the post-hotfix boundary. USD is pay_price, never local actual_charge.
"""
import concurrent.futures
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASE = ROOT / "20261030_正式池故障排查"
sys.path.insert(0, str(CASE))
from post_hotfix_verify import pools, save
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql


def main():
    now = dt.datetime.now().astimezone()
    end = now.strftime("%Y-%m-%d %H:%M:%S")
    out = ROOT / ("付费快照_" + now.strftime("%Y%m%d_%H%M%S"))
    out.mkdir()
    formal, broken = pools()
    gray = {"1930", "2290", "2370", "2430", "2880", "2950"}
    assert not formal & gray and len(formal | gray) == 108
    reloads = json.loads((CASE / "热更恢复复核_20261030_165906" / "reload.json").read_text(encoding="utf-8"))["rows"]
    finished = {x["labels"]["serverid"]: x["timestamp"] for x in reloads if "Reload Finished" in x["line"]}
    scope = []
    for sid in sorted(formal | gray, key=int):
        cohort = "gray6" if sid in gray else "broken47" if sid in broken else "healthy55"
        start = "2026-10-29 07:00:00" if sid in gray else "2026-10-30 07:00:00"
        hotfix = "TIMESTAMP '" + dt.datetime.fromisoformat(finished[sid]).strftime("%Y-%m-%d %H:%M:%S.%f") + "'" if sid in broken else "CAST(NULL AS timestamp)"
        scope.append(f"('{sid}','{cohort}',TIMESTAMP '{start}',{hotfix})")
    cte = "WITH scope(server_id,cohort,start_at,hotfix_at) AS (VALUES " + ",".join(scope) + ") "
    where = f"o.partition_date BETWEEN '2026-10-29' AND '{now:%Y-%m-%d}' AND o.created_at>=s.start_at AND o.created_at<TIMESTAMP '{end}' AND o.user_id<>'2105947'"
    orders = f"FROM v1090.ods_user_order o JOIN scope s ON o.server_id=s.server_id WHERE {where} AND o.pay_status=1 AND o.actual_charge>0"
    sku = "o.iap_id IN ('939101','939102','939103')"
    queries = {
        "paid_sku_players": cte + f"SELECT s.cohort,o.server_id,o.user_id,o.iap_id,count(*) orders,sum(o.pay_price) usd,min(o.created_at_str) first_at,max(o.created_at_str) last_at,count_if(o.created_at>=s.hotfix_at) post_hotfix_orders,sum(CASE WHEN o.created_at>=s.hotfix_at THEN o.pay_price ELSE 0 END) post_hotfix_usd {orders} AND {sku} GROUP BY 1,2,3,4 ORDER BY 1,2,3,4",
        "paid_controls": cte + f"SELECT coalesce(s.cohort,'ALL') cohort,count(DISTINCT o.user_id) all_payers,count(*) all_orders,sum(o.pay_price) all_usd,count(DISTINCT CASE WHEN {sku} THEN o.user_id END) activity_payers,count_if({sku}) activity_orders,sum(CASE WHEN {sku} THEN o.pay_price ELSE 0 END) activity_usd,max(o.created_at_str) latest_paid_order,count(DISTINCT CASE WHEN {sku} AND o.created_at>=s.hotfix_at THEN o.user_id END) post_hotfix_payers,count_if({sku} AND o.created_at>=s.hotfix_at) post_hotfix_orders,sum(CASE WHEN {sku} AND o.created_at>=s.hotfix_at THEN o.pay_price ELSE 0 END) post_hotfix_usd {orders} GROUP BY GROUPING SETS ((s.cohort),())",
        "active_controls": cte + f"SELECT coalesce(s.cohort,'ALL') cohort,count(DISTINCT o.user_id) active,max(o.created_at_str) latest_login FROM v1090.ods_user_login o JOIN scope s ON o.server_id=s.server_id WHERE {where} GROUP BY GROUPING SETS ((s.cohort),())",
        "order_columns": "SHOW COLUMNS FROM v1090.ods_user_order",
    }
    save(out / "scope.json", {"queried_at": now.isoformat(), "cutoff_exclusive": end, "formal": sorted(formal, key=int), "gray": sorted(gray, key=int), "broken": sorted(broken, key=int), "excluded_test_uid": "2105947", "sku": {"939101": "远航通行证", "939102": "船长通行证", "939103": "船长通行证升级"}})
    print("OUTPUT " + str(out), flush=True)

    def run(name, sql):
        rows = execute_sql(sql, "TRINO_HF")
        save(out / (name + ".json"), {"query": sql, "queried_at": dt.datetime.now().astimezone().isoformat(), "rows": rows})
        if len(rows) >= 50000:
            raise RuntimeError("Potential API row cap; split before using results")
        print(json.dumps({"query": name, "count": len(rows), "data": rows if name.endswith("controls") else rows[:3]}, ensure_ascii=False), flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for future in concurrent.futures.as_completed([pool.submit(run, n, q) for n, q in queries.items()]):
            future.result()


if __name__ == "__main__":
    main()
