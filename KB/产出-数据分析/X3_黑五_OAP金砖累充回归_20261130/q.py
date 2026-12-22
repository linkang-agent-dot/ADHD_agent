"""取数小工具：python q.py <sql文件或-e SQL> [out.json]。结果缓存到 data/<名>.json（SQL 文本未变则不重跑）。
☠ Datain API 单次最多 50,000 行，返回行数=50000 当截断处理。"""
import sys, json, os, hashlib, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
def run(sql, name=None, force=False):
    h = hashlib.md5(sql.encode()).hexdigest()
    if name:
        p = os.path.join(HERE, "data", name + ".json")
        if os.path.exists(p) and not force:
            d = json.load(open(p, encoding="utf-8"))
            if d.get("sql_md5") == h: return d["rows"]
    for i in range(4):
        try:
            rows = execute_sql(sql, "TRINO_HF"); break
        except Exception as e:
            if "Access Denied" in str(e) and i < 3: time.sleep(45); continue
            raise
    if len(rows) >= 50000: print(f"☠ {name} 返回 {len(rows)} 行 = 截断", file=sys.stderr)
    if name:
        json.dump({"sql_md5": h, "ran_at": time.strftime("%Y-%m-%d %H:%M:%S"), "n": len(rows), "sql": sql, "rows": rows},
                  open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0, default=str)
    return rows
if __name__ == "__main__":
    if sys.argv[1] == "-e": sql = sys.argv[2]; name = sys.argv[3] if len(sys.argv) > 3 else None
    else: sql = open(sys.argv[1], encoding="utf-8").read(); name = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(os.path.basename(sys.argv[1]))[0]
    for r in run(sql, name): print(r)
