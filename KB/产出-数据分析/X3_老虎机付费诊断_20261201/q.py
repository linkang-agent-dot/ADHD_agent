# -*- coding: utf-8 -*-
"""Datain 查询小封装：execute_sql + 结果缓存到 _cache/<name>.json（复跑删缓存）。"""
import sys, os, json, hashlib
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_cache"); os.makedirs(CACHE, exist_ok=True)
def q(name, sql, use_cache=True):
    p = os.path.join(CACHE, name + ".json")
    if use_cache and os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    r = execute_sql(sql, "TRINO_HF")
    rows = r.get("data") if isinstance(r, dict) else r
    if isinstance(rows, dict) and "rows" in rows: rows = rows["rows"]
    json.dump({"sql": sql, "rows": rows}, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    return {"sql": sql, "rows": rows}
if __name__ == "__main__":
    r = q(sys.argv[1], sys.argv[2], use_cache=False)
    print(json.dumps(r["rows"][:60], ensure_ascii=False, default=str))
    print("rows:", len(r["rows"]))
