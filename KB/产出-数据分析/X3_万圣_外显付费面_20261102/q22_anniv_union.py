# -*- coding: utf-8 -*-
"""周年 vs 万圣对照用：周年外显获得者 uid 级明细（周年 q20_full.json 只有按 R 汇总人数，算不了「拿到≥1件」的并集）。
口径完全照周年 q20_full.py：96 服 / 09-04 08:00~10-05 08:00 北京 / 同 8 组外显道具 / 任意渠道 change_type=1 / R级=09-03 快照+累充兜底。
产出 q22_anniv_union.json：rows=[{g, uid}]。
运行：python -X utf8 q22_anniv_union.py
"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = os.path.dirname(os.path.abspath(__file__))
A0, A1 = "2026-09-04 08:00:00", "2026-10-05 08:00:00"
GROUPS = {
    "返场·月影华裳": ["53036"], "直售·赛米拉": ["5301703"], "直售·黑潮舰长": ["5303303"],
    "传说(凌霜+柳柳)": ["5304302", "53014"], "至尊(凌霜+柳柳)": ["5304311", "5301411"],
    "主城·1周年返场": ["81111"], "航迹·黑帆": ["15166", "15167", "15168", "15169", "15170"],
    "行军·黑帆": ["15161", "15162", "15163", "15164", "15165"],
}
inl = lambda a: ",".join(f"'{x}'" for x in a)
case = "CASE " + " ".join(f"WHEN a.asset_id IN ({inl('Item_' + i for i in v)}) THEN '{k}'" for k, v in GROUPS.items()) + " END"
rows = m.query(f"""SELECT DISTINCT {case} g, a.user_id uid FROM v1090.ods_user_asset a
  WHERE a.partition_date BETWEEN '2026-09-04' AND '2026-10-05' AND a.created_at >= TIMESTAMP '{A0}' AND a.created_at < TIMESTAMP '{A1}'
    AND a.change_type='1' AND a.asset_id IN ({inl('Item_' + i for v in GROUPS.values() for i in v)})
    AND TRY_CAST(a.server_id AS INTEGER) IN ({m._ANNIV_SERVERS})""", 60000)
assert len(rows) < 60000
json.dump({"rows": rows, "groups": GROUPS}, open(os.path.join(OUT, "q22_anniv_union.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rows))
