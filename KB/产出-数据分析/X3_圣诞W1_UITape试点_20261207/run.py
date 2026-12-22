#!/usr/bin/env python3
"""Run an internal, aggregate-only Datain query and save its response."""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, "C:/ADHD_agent/skills/ai-to-sql/scripts")
from query_trino import execute_sql

def main():
    p = argparse.ArgumentParser()
    p.add_argument("day", type=dt.date.fromisoformat, help="Asia/Shanghai partition day")
    p.add_argument("query", choices=[f.stem for f in (ROOT / "sql").glob("*.sql")])
    p.add_argument("--window", default="UIActvResignLogin")
    p.add_argument("--control-cfg", default="0")
    p.add_argument("--tag", default="")
    p.add_argument("--start-bjt", help="Inclusive local time HH:MM")
    p.add_argument("--end-bjt", help="Exclusive local time HH:MM, or 24:00")
    opts = p.parse_args()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]+", opts.window) or not re.fullmatch(r"\d+", opts.control_cfg) or not re.fullmatch(r"[A-Za-z0-9_-]*", opts.tag):
        p.error("Invalid parameter")
    start = opts.start_bjt or "00:00"
    end = opts.end_bjt or "24:00"
    pattern = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
    if not re.fullmatch(pattern, start) or (end != "24:00" and not re.fullmatch(pattern, end)) or start >= end:
        p.error("Expected 00:00 <= start < end <= 24:00")
    day = str(opts.day)
    clauses = []
    if opts.start_bjt:
        clauses.append(f"AND created_at >= TIMESTAMP '{day} {start}:00'")
    if end != "24:00":
        clauses.append(f"AND created_at < TIMESTAMP '{day} {end}:00'")
    query = (ROOT / "sql" / (opts.query + ".sql")).read_text(encoding="utf-8")
    for key, value in {"day": str(opts.day), "window": opts.window, "control_cfg": opts.control_cfg, "event_window": " ".join(clauses)}.items():
        query = query.replace("{{"+key+"}}", value)
    if "{{" in query:
        p.error("Unresolved query parameter")
    try:
        response = execute_sql(query, limit=120, datasource="TRINO_HF")
    except Exception as e:
        print(re.sub(r"(?i)(api_key=)[^&\s'\"]+", r"\1[REDACTED]", str(e)), file=sys.stderr)
        return 2
    response["params"] = {"day": str(opts.day), "query":opts.query, "window":opts.window, "control_cfg":opts.control_cfg, "start_bjt":start, "end_bjt":end}
    response["run_at_bjt"] = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")
    suffix = ("_" + opts.tag) if opts.tag else ""
    destination = ROOT / "evidence" / (str(opts.day) + "_" + opts.query + suffix + ".json")
    if destination.exists():
        p.error("Evidence file already exists. Use a new --tag.")
    destination.write_text(json.dumps(response, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    print(f"{destination.name}: {response['row_count']} rows")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
