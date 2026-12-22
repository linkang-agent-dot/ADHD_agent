# -*- coding: utf-8 -*-
"""周年池1 头部（≥5000 次开箱 / 福箱线≥$800）到万圣还在不在、花多少：福箱线 + 全游戏。→ box3_whale.json"""
import sys, io, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "box3_raw.json"), encoding="utf-8"))
p1, hw = raw["周年池1·凌霜"], raw["万圣·夜玫瑰"]
sp1 = {r["user_id"]: r["total"] for r in p1["buy"]}; sph = {r["user_id"]: r["total"] for r in hw["buy"]}
oph = {r["user_id"]: r["opens"] for r in hw["opens"]}
head = sorted({u for u, s in sp1.items() if s >= 800})
ids = ",".join(f"'{u}'" for u in head)
def game(a, b):
    r = execute_sql(f"""SELECT user_id, sum(pay_price) g FROM v1090.ods_user_order WHERE pay_status=1
      AND (created_at - INTERVAL '8' HOUR) >= TIMESTAMP '{a}' AND (created_at - INTERVAL '8' HOUR) <= TIMESTAMP '{b}'
      AND user_id IN ({ids}) GROUP BY 1""", "TRINO_HF") or []
    return {x["user_id"]: float(x["g"]) for x in r}
g1 = game(*p1["win"]); gh = game(*hw["win"]); g2 = game(*raw["周年池2·柳柳"]["win"])
rows = [dict(user=u, p1_box=sp1[u], hw_box=sph.get(u, 0.0), hw_opens=oph.get(u, 0), p1_game=g1.get(u, 0.0), p2_game=g2.get(u, 0.0), hw_game=gh.get(u, 0.0)) for u in head]
s = lambda k: round(sum(r[k] for r in rows), 2)
summ = dict(n=len(rows), p1_box=s("p1_box"), hw_box=s("hw_box"), p1_game=s("p1_game"), p2_game=s("p2_game"), hw_game=s("hw_game"), p2_paid_any=sum(1 for r in rows if r["p2_game"] > 0),
            hw_paid_any=sum(1 for r in rows if r["hw_game"] > 0), hw_box_buyers=sum(1 for r in rows if r["hw_box"] > 0),
            hw_box_ge800=sum(1 for r in rows if r["hw_box"] >= 800))
print(summ)
json.dump(dict(summary=summ, rows=rows), open(os.path.join(HERE, "box3_whale.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
