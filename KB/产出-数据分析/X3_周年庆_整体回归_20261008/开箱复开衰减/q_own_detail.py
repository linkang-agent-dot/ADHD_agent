r"""开箱复开衰减 · 头部回购/没回购 × 礼服类皮逐件拥有（池2 开始 09-21 08:00 前首次获得）。读 head_compare.json 的人群。→ own_detail.json"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
H = json.load(open(os.path.join(HERE, "head_compare.json"), encoding="utf-8"))["per_user"]
inl = lambda a: ",".join(f"'{x}'" for x in a)
NAMES = {"Item_5301702": "永恒誓约·赛米拉(婚纱)", "Item_5301703": "海盗船长·赛米拉(周年史诗礼包)", "Item_5304401": "烈焰礼服·星璃",
         "Item_530593": "军装礼服·克里斯塔尔", "Item_5304301": "金绣旗袍·凌霜", "Item_53036": "月影华裳·霍普金斯",
         "Item_53014": "盛宴礼服·柳柳", "Item_5304302": "鎏金纪年·凌霜", "Item_5304311": "鎏金纪年·至尊组件", "Item_50014": "英雄柳柳本体"}
rows = m.query(f"""SELECT CAST(user_id AS varchar) uid, asset_id FROM v1090.ods_user_asset WHERE change_type='1' AND asset_id IN ({inl(NAMES)})
  AND CAST(user_id AS varchar) IN ({inl(H)}) AND created_at < TIMESTAMP '2026-09-21 08:00:00' AND partition_date <= '2026-09-21' GROUP BY 1,2""", 100000)
out = {}
for g, flag in (("回购", True), ("没回购", False)):
    us = {u for u, h in H.items() if h["back"] == flag}
    out[g] = {"n": len(us), **{NAMES[a]: len({r["uid"] for r in rows if r["asset_id"] == a and r["uid"] in us}) for a in NAMES}}
json.dump(out, open(os.path.join(HERE, "own_detail.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
