# -*- coding: utf-8 -*-
"""探测：三期前两日玩法道具获得的 reason_id × reason_sub_id 分布 → free_probe.json"""
import sys, io, json, os, datetime as dt
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
H = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(H, "q2d_raw.json"), encoding="utf-8"))
out = {}
for n, p in raw.items():
    A_, B_ = p["win"]; a = A_[:10]; b = (dt.date.fromisoformat(B_[:10]) + dt.timedelta(days=1)).isoformat()
    items = ",".join(f"'{x}'" for x in p["items"])
    r = execute_sql(f"""SELECT asset_id, reason_id, coalesce(reason_sub_id,'') sub, count(*) n, count(distinct user_id) u, sum(change_count) c
      FROM v1090.ods_user_asset WHERE partition_date BETWEEN '{a}' AND '{b}' AND (created_at - INTERVAL '8' HOUR) >= TIMESTAMP '{A_}'
      AND (created_at - INTERVAL '8' HOUR) < TIMESTAMP '{B_}' AND TRY_CAST(server_id AS INTEGER) IN ({p['srv']})
      AND asset_id IN ({items}) AND change_type='1' GROUP BY 1,2,3 ORDER BY c DESC""", "TRINO_HF")
    out[n] = r
    print("==", n, len(r))
    for x in r[:40]: print(x)
json.dump(out, open(os.path.join(H, "free_probe.json"), "w", encoding="utf-8"), ensure_ascii=False, default=str)
