# -*- coding: utf-8 -*-
"""公共取数入口：q(sql) -> list[dict]。只读。"""
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
sys.stdout.reconfigure(encoding="utf-8")
from _datain_api import execute_sql
def q(sql):
    r = execute_sql(sql, "TRINO_HF")
    if isinstance(r, dict) and "data" in r: return r["data"]
    return r
if __name__ == "__main__":
    print(json.dumps(q(sys.argv[1]), ensure_ascii=False, default=str)[:4000])
