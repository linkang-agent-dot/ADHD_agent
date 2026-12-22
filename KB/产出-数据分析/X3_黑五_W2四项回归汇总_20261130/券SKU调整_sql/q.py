"""Trino 薄包装（复制自折扣券一期 sql/q.py）：q(sql,name) → raw/<name>.json，行数=limit 报截断。"""
import sys, json, os, time
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from query_trino import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw"); os.makedirs(RAW, exist_ok=True)
def q(sql, name=None, limit=20000):
    t = time.time()
    r = execute_sql(sql, limit=limit, datasource="TRINO_HF")
    rows = [d if isinstance(d, dict) else dict(zip(r["columns"], d)) for d in r["data"]]
    if len(rows) >= limit:
        raise RuntimeError(f"{name}: 返回 {len(rows)} 行 = limit，疑似截断")
    if name:
        json.dump({"sql": sql, "rows": rows, "ran_at": time.strftime("%Y-%m-%d %H:%M")}, open(os.path.join(RAW, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"[{name}] {len(rows)} rows {time.time()-t:.0f}s", file=sys.stderr)
    return rows
if __name__ == "__main__":
    for row in q(sys.argv[1], None, 200): print(row)
