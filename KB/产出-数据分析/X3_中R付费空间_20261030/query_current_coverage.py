"""Reproduce and extend the approved X3 R-segment spend analysis.

Read-only warehouse requests; SQL and results are saved together for handoff.
Revenue follows the final anniversary report: pay_price, successful non-test orders.
"""
from pathlib import Path
import concurrent.futures
import json
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql

OUT = Path(__file__).resolve().parent


def query(name, sql):
    (OUT / (name + ".sql")).write_text(sql, encoding="utf-8")
    started = time.time()
    rows = execute_sql(sql, "TRINO_HF")
    payload = {"query": name, "datasource": "TRINO_HF", "elapsed_seconds": round(time.time()-started, 2), "rows": rows}
    (OUT / (name + ".json")).write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(name, json.dumps(rows[:12], ensure_ascii=False, default=str), flush=True)
    return rows


if __name__ == "__main__":
    jobs = {
        "current_freshness": """SELECT 'orders' source, max(partition_date) latest_partition,
          cast(max(created_at) AS varchar) latest_event FROM iceberg.v1090.ods_user_order
          WHERE partition_date BETWEEN '2026-10-01' AND '2026-10-30'
          UNION ALL SELECT 'rlevel', max(partition_date), cast(NULL AS varchar)
          FROM iceberg.v1090.dl_user_rlevel_all_info
          WHERE partition_date BETWEEN '2026-09-01' AND '2026-10-30'""",
        "current_iap_schema": "DESCRIBE iceberg.v1090.dim_iap",
        "current_rlevel_schema": "DESCRIBE iceberg.v1090.dl_user_rlevel_all_info",
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        tasks = {pool.submit(query, name, sql): name for name, sql in jobs.items()}
        errors = []
        for task in concurrent.futures.as_completed(tasks):
            try:
                task.result()
            except Exception as exc:
                errors.append({"query": tasks[task], "error": str(exc)})
        if errors:
            (OUT / "query_errors.json").write_text(json.dumps(errors, ensure_ascii=False, indent=2), encoding="utf-8")
            raise RuntimeError(str(errors))
