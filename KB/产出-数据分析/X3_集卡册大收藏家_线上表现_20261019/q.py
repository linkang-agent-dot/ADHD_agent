# -*- coding: utf-8 -*-
"""跑 sql/<name>.sql -> data/<name>.json (全量行, 无截断)。用法: python q.py name1 [name2 ...]"""
import sys, os, json, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
D = os.path.dirname(os.path.abspath(__file__))
for n in sys.argv[1:]:
    sql = io.open(os.path.join(D, "sql", n + ".sql"), encoding="utf-8").read()
    t = time.time()
    try:
        rows = execute_sql(sql, "TRINO_HF")
    except Exception as e:
        print(n, "ERR", str(e)[:800]); continue
    json.dump(rows, io.open(os.path.join(D, "data", n + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0, default=str)
    print(f"== {n}: {len(rows)} rows, {time.time()-t:.0f}s")
    for r in rows[:60]: print(r)
