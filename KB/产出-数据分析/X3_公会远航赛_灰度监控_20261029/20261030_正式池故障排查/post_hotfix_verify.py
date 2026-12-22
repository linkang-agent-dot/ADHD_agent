"""Read-only verification of the regatta recovery; preserves SQL and Loki evidence.

Run with --mode warehouse or --mode logs, --since Beijing ISO time, --output dir.
Reuses the canonical Datain helper and existing deployment/restart snapshots.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def pools():
    text = (ROOT / "igame_15399_15386.txt").read_text(encoding="utf-8-sig")
    formal, _ = json.JSONDecoder().raw_decode(text[text.index("{"):])
    servers = {str(s) for group in formal["servers"] for s in group}
    restarts = json.loads((ROOT / "prestart_restarts.json").read_text(encoding="utf-8-sig"))
    broken = {r["labels"]["serverid"] for r in restarts["rows"]} & servers
    assert len(servers) == 102 and len(broken) == 47
    return servers, broken


def formal_task_events(rows, formal):
    """BI has no serverid label; server is pipe field3, type is field11, time UTC.

    Validate both JSON cfg and runtime instance; a raw numeric substring can also
    match unrelated IDs. Keep business payload parsing separate from log labels.
    """
    events = []
    for row in rows:
        fields = row["line"].split("|")
        if len(fields) <= 10 or fields[10] != "20" or fields[2] not in formal or fields[9] != "7701995844969693184":
            continue
        start = row["line"].find("{")
        if start < 0:
            continue
        payload, _ = json.JSONDecoder().raw_decode(row["line"][start:])
        if str(payload.get("activityCfgID")) != "109401":
            continue
        events.append({"server": fields[2], "user": fields[4], "event_at_utc": fields[1], "logged_at": row["timestamp"]})
    return events


def logs(query, begin, end, target):
    """Split saturated ranges instead of silently treating 1000 rows as complete."""
    args = ["logcli", "query", "--addr=http://47.254.84.111:3100", "--org-id=1090-x3-9a0d24f0",
            "--from=" + begin.astimezone(dt.timezone.utc).isoformat(),
            "--to=" + end.astimezone(dt.timezone.utc).isoformat(), "--limit=1000", "--quiet", "--output=jsonl", "--include-common-labels", query]
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    rows = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    record = {"query": query, "from": begin.isoformat(), "to": end.isoformat(),
              "queried_at": dt.datetime.now().astimezone().isoformat(), "returncode": result.returncode,
              "rows": rows, "stderr": result.stderr, "saturated": len(rows) >= 1000}
    save(target, record)
    if result.returncode:
        raise RuntimeError("logcli failed: " + result.stderr[-1000:])
    if len(rows) >= 1000:
        if (end - begin).total_seconds() <= 1:
            raise RuntimeError("Log range remains truncated at one second")
        middle = begin + (end - begin) / 2
        rows = logs(query, begin, middle, target.with_stem(target.stem + "_a")) + logs(query, middle, end, target.with_stem(target.stem + "_b"))
        unique = {(r["timestamp"], json.dumps(r.get("labels", {}), sort_keys=True), r["line"]): r for r in rows}
        record.update(rows=list(unique.values()), saturated=False, split=True)
        save(target, record)
    return record["rows"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=["warehouse", "logs"], required=True)
    ap.add_argument("--since", required=True, help="Beijing time e.g. 2026-10-30T12:00:00+08:00")
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    formal, broken = pools()
    now = dt.datetime.now().astimezone()
    begin = dt.datetime.fromisoformat(a.since)
    if begin.tzinfo is None:
        raise ValueError("--since requires explicit timezone")
    assert dt.timedelta(0) < now - begin <= dt.timedelta(days=1)
    save(a.output / "pool.json", {"formal": sorted(formal, key=int), "broken_candidates": sorted(broken, key=int)})
    if a.mode == "logs":
        sel = '{env="prod",type="app/v1",module="PlayService"}'
        queries = {
            "recover": sel + ' |= "GuildRegatta recover" |= "7701995844969693184"',
            "regatta_errors": sel + ' |~ "GuildRegatta (pull failed|pull exception|sign failed|pull mismatched)"',
            "1860_hotfix": '{env="prod",type="app/v1",module="PlayService",serverid="1860"} |~ "(?i)reload|hotfix"',
        }
        for name, query in queries.items():
            rows = logs(query, begin, now, a.output / (name + ".json"))
            servers = {r.get("labels", {}).get("serverid") for r in rows}
            print(json.dumps({"name": name, "count": len(rows), "servers": sorted(servers - {None}, key=int),
                              "first": min((r["timestamp"] for r in rows), default=None),
                              "last": max((r["timestamp"] for r in rows), default=None)}, ensure_ascii=False), flush=True)
        rows = logs('{env="prod",type="bi/v1",tbName="user_activity"} |= "109401"', begin, now,
                    a.output / "all_regatta_bi.json")
        events = formal_task_events(rows, formal)
        summary = {"from": begin.isoformat(), "to": now.isoformat(), "formal_task_events": len(events),
                   "broken_task_events": sum(e["server"] in broken for e in events),
                   "formal_task_servers": sorted({e["server"] for e in events}, key=int),
                   "broken_task_servers": sorted({e["server"] for e in events if e["server"] in broken}, key=int),
                   "last_task_logged_at": max((e["logged_at"] for e in events), default=None)}
        save(a.output / "realtime_tasks_summary.json", summary)
        print(json.dumps(summary, ensure_ascii=False), flush=True)
        return
    sv = ",".join("'" + x + "'" for x in sorted(formal, key=int))
    since_sql = begin.strftime("%Y-%m-%d %H:%M:%S")
    task_where = f"partition_date='2026-10-30' AND created_at>=TIMESTAMP '2026-10-30 08:00:00' AND activity_type='20' AND json_extract_scalar(attribute1,'$.activityCfgID')='109401' AND server_id IN ({sv})"
    queries = {
        "tasks_by_server": f"SELECT server_id s,count(DISTINCT user_id) taskers,count(*) tasks,count(DISTINCT json_extract_scalar(attribute1,'$.unionId')) unions,count(DISTINCT json_extract_scalar(attribute1,'$.groupId')) groups,min(created_at_str) first_task,max(created_at_str) last_task,count(DISTINCT CASE WHEN created_at>=TIMESTAMP '{since_sql}' THEN user_id END) recent_taskers,count_if(created_at>=TIMESTAMP '{since_sql}') recent_tasks FROM v1090.ods_user_activity WHERE {task_where} GROUP BY 1 ORDER BY 1",
        "logins_by_server": f"SELECT server_id s,count(DISTINCT user_id) active,count(DISTINCT CASE WHEN created_at>=TIMESTAMP '{since_sql}' THEN user_id END) recent_active,max(created_at_str) last_login FROM v1090.ods_user_login WHERE partition_date='2026-10-30' AND created_at>=TIMESTAMP '2026-10-30 08:00:00' AND server_id IN ({sv}) GROUP BY 1 ORDER BY 1",
        "task_timeline": f"SELECT server_id s,date_format(created_at,'%Y-%m-%d %H:%i') minute,count(*) tasks,count(DISTINCT user_id) taskers FROM v1090.ods_user_activity WHERE {task_where} AND created_at>=TIMESTAMP '{since_sql}' GROUP BY 1,2 ORDER BY 2,1",
    }
    for name, sql in queries.items():
        rows = execute_sql(sql, "TRINO_HF")
        save(a.output / (name + ".json"), {"query": sql, "queried_at": dt.datetime.now().astimezone().isoformat(), "rows": rows})
        print(json.dumps({"name": name, "rows": len(rows), "data": rows if name != "task_timeline" else rows[-8:]}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
