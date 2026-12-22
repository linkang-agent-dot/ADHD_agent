"""对比取数：玩家 × 付费线 的逐日节日付费（每人每线一行，d:amt 拼串，避开 5 万行截断）→ raw_line.json。
线 = 三节整体回归 gt.json 的 mod_line（pack_module → 模块 → 线）。服段 / 窗口同 fetch.py。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
from fetch import FESTS, AN, HW, BF
HERE = os.path.dirname(os.path.abspath(__file__))
G = {"周年": AN, "万圣": HW, "黑五": BF}
out = {}
for fn, F in FESTS.items():
    st, nd = F["start"], F["days"]; gt = G[fn]
    case = "CASE iap_id " + " ".join(f"WHEN '{p}' THEN '{gt['mod_line'].get(md, md)}'" for p, md in gt["pack_module"].items()) + " END"
    rows = m.query(f"""SELECT uid, ln, array_join(array_agg(cast(d AS varchar) || ':' || cast(a AS varchar)), ',') s FROM (
        SELECT user_id uid, {case} ln, CAST(floor(date_diff('second', TIMESTAMP '{st}', created_at)/86400.0) AS INTEGER) d, round(sum(pay_price),2) a
        FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0
        AND partition_date BETWEEN date_format(TIMESTAMP '{st}' - INTERVAL '1' DAY,'%Y-%m-%d') AND date_format(TIMESTAMP '{st}' + INTERVAL '{nd+1}' DAY,'%Y-%m-%d')
        AND created_at >= TIMESTAMP '{st}' AND created_at < TIMESTAMP '{st}' + INTERVAL '{nd}' DAY AND TRY_CAST(server_id AS INTEGER) IN ({F['sv']})
        AND iap_id IN ({",".join(f"'{p}'" for p in gt['pack_module'])}) GROUP BY 1,2,3) t GROUP BY 1,2""", 400000)
    assert len(rows) < 50000, "截断"
    print(fn, len(rows), "rev", round(sum(float(x.split(':')[1]) for r in rows for x in r['s'].split(','))))
    out[fn] = rows
json.dump(out, open(os.path.join(HERE, "raw_line.json"), "w", encoding="utf-8"), ensure_ascii=False)
