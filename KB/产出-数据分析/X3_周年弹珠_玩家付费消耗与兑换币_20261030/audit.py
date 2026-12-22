"""Read-only anniversary marble audit. Query evidence is retained beside outputs."""
import argparse
import concurrent.futures
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql


def query(name, sql):
    rows = execute_sql(sql, "TRINO_HF")
    (ROOT / (name + ".json")).write_text(json.dumps({"query": sql, "queried_at": dt.datetime.now().astimezone().isoformat(), "rows": rows},
                                                      ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps({"name": name, "rows": len(rows), "sample": rows[:4]}, ensure_ascii=False, default=str), flush=True)
    if len(rows) >= 50000:
        raise RuntimeError("Potential Datain 50000-row truncation; pivot or split the query before using these rows")
    return rows


def discover():
    queries = {
        "activity_columns": "SHOW COLUMNS FROM v1090.ods_user_activity",
        "activity_sample": "SELECT activity_id,server_id,user_id,activity_type,attribute1,created_at_str FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-09-13' AND '2026-10-10' AND json_extract_scalar(attribute1,'$.activityCfgID')='101030' LIMIT 4",
        "activity_days": "SELECT CAST(created_at AS date) day,activity_id,activity_type,count(*) events,count(DISTINCT user_id) users,count(DISTINCT server_id) servers,min(created_at_str) first_event,max(created_at_str) last_event FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-09-01' AND '2026-10-13' AND json_extract_scalar(attribute1,'$.activityCfgID')='101030' GROUP BY 1,2,3 ORDER BY 1,2,3",
        "asset_reason_totals_corrected": "SELECT asset_id,reason_id,change_type,count(*) events,sum(CAST(change_count AS bigint)) amount FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-09-13' AND '2026-10-10' AND asset_id IN ('Item_1214','Item_1215','Item_1217','Item_1218') GROUP BY 1,2,3 ORDER BY 1,2,3",
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(query, name, sql): name for name, sql in queries.items()}
        for future in concurrent.futures.as_completed(futures):
            future.result()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--phase", choices=["discover", "replay"], default="discover")
    ap.add_argument("--query-json", nargs="+", type=Path, help="Saved query JSON files to replay into a new snapshot directory")
    args = ap.parse_args()
    if args.phase == "discover":
        discover()
    else:
        if not args.query_json:
            ap.error("replay requires --query-json")
        saved = [(p.stem, json.loads(p.read_text(encoding="utf-8"))["query"]) for p in args.query_json]
        snapshot = ROOT / ("rerun_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S"))
        snapshot.mkdir()
        ROOT = snapshot
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            for future in concurrent.futures.as_completed([pool.submit(query, name, sql) for name, sql in saved]):
                future.result()
