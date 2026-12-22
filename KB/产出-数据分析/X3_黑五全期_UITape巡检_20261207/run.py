import datetime as dt
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,"C:/ADHD_agent/skills/ai-to-sql/scripts")
from query_trino import execute_sql

root=Path(__file__).resolve().parent
name=sys.argv[1]
assert re.fullmatch(r"[a-z0-9_]+",name)
tag=sys.argv[2] if len(sys.argv)>2 else "full"
periods={
    "full": ("2026-11-13","2026-12-07"),
    "w1": ("2026-11-13","2026-11-23"),
    "w2": ("2026-11-23","2026-11-30"),
    "w3": ("2026-11-30","2026-12-07"),
    "d1114": ("2026-11-14","2026-11-15"),
    "d1124": ("2026-11-24","2026-11-25"),
    "d1126": ("2026-11-26","2026-11-27"),
    "d1201": ("2026-12-01","2026-12-02"),
}
start,end=periods[tag]
q=(root/"sql"/(name+".sql")).read_text(encoding="utf-8").replace("{{start}}", start).replace("{{end}}",end).replace("{{login_start}}",str(dt.date.fromisoformat(start)-dt.timedelta(days=3)))
if len(sys.argv)>3:
    win=sys.argv[3]
    assert re.fullmatch(r"[A-Za-z0-9_]+",win)
    q=q.replace("{{win}}",win)
else:
    win=""
assert "{{" not in q
try:
    res=execute_sql(q,limit=3000,datasource="TRINO_HF")
except Exception as e:
    print(re.sub(r"(api_key=)[^&\s'\"]+",r"\1[REDACTED]",str(e),flags=re.I),file=sys.stderr)
    raise SystemExit(2)
res["range_bjt"]=[start+" 08:00:00",end+" 08:00:00"]
res["queried_at"]=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")
out=root/"evidence"/(name+"_"+tag+("_"+win if win else "")+".json")
out.write_text(json.dumps(res,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf-8")
print(name, tag, win, res["row_count"], "rows")
