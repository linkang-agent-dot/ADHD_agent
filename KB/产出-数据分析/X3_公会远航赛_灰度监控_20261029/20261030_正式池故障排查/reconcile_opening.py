"""Reconcile the deployment pool, task BI and pre-start reload logs. Read-only.

Reuses snapshots obtained with regatta_canary_monitor.py's Datain/Loki sources.
Does not call production APIs or change game state.
"""
import argparse
import json
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pool", required=True, help="iGame deployment payload JSON")
    ap.add_argument("--tasks", required=True, help="Snapshot with rows/s/taskers0900/taskers_now")
    ap.add_argument("--restarts", required=True, help="logcli jsonl snapshot with rows/labels/serverid")
    ap.add_argument("--gray", default="1930,2290,2370,2430,2880,2950")
    args = ap.parse_args()
    formal = {str(s) for activity in read(args.pool) for group in activity["servers"] for s in group}
    gray = set(filter(None, args.gray.split(",")))
    pool = formal | gray
    tasks = read(args.tasks)
    done0900 = {str(r["s"]) for r in tasks["rows"] if r["taskers0900"] > 0}
    done_now = {str(r["s"]) for r in tasks["rows"] if r["taskers_now"] > 0}
    restarted = {str(r["labels"]["serverid"]) for r in read(args.restarts)["rows"]}
    sort = lambda values: sorted(values, key=int)
    zero = pool - done0900
    print(json.dumps({
        "task_snapshot_time": tasks.get("queried_at"),
        "formal_count": len(formal), "gray_count": len(gray),
        "pool_count": len(pool), "task_servers0900": len(pool & done0900),
        "zero0900": sort(zero), "zero_now": sort(pool - done_now),
        "prestart_restarted": sort(restarted & pool),
        "restarted_and_zero0900": sort(restarted & zero),
        "restarted_and_nonzero0900": sort(restarted & done0900),
        "zero0900_without_restart_evidence": sort(zero - restarted),
        "first_task_after0900": [r for r in tasks["rows"] if r["s"] in zero & done_now],
        "caveat": "Task BI measures completed tasks, not successful boarding; actvFinish is inferred from code and restart correlation, not read from production DB."
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
