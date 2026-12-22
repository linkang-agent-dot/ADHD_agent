"""外显付费面图 · 全程版取数（10-10 用户：黑潮舰长·玛琳娜没算进去 → 中期快照 09-04~09-22 里 19243 无入口 0 人，改全程 09-04~10-05 重取）。
口径复用 X3_周年庆_整体回归_20261008/compute.py（96 服 / 节日礼包白名单 / pay_price 剔测试单 / R 级按 09-03 快照）。
产出 q20_full.json：user（每人节日花费+R级）、items（各外显组按 R 去重获得人数，任意渠道）、pack19243（黑潮礼包买家按 R）。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/q20_full.py <本目录>
"""
import sys, json, os
OUT = sys.argv[1]
REG = r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_整体回归_20261008\compute.py"
src = open(REG, encoding="utf-8").read().split("def run(")[0]
sys.argv = [sys.argv[0], OUT]
exec(compile(src, "compute_head", "exec"))
RJ = f"LEFT JOIN {m.rl_join('2026-09-03')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-09-03')} lt ON o.user_id=lt.user_id"
AB_R = AB.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o {RJ} WHERE")
res = {}
res["user"] = m.query(f"SELECT o.user_id uid, max({RC}) rb, round(sum({REV}),2) rev {AB_R} AND o.iap_id IN ({inl(ids)}) GROUP BY 1", 50000)
res["pack19243"] = m.query(f"SELECT {RC} rb, count(distinct o.user_id) buyers, round(sum({REV}),0) rev {AB_R} AND o.iap_id='19243' GROUP BY 1", 50)
GROUPS = {
    "返场·月影华裳": ["53036"], "直售·赛米拉": ["5301703"], "直售·黑潮舰长": ["5303303"],
    "传说(凌霜+柳柳)": ["5304302", "53014"], "至尊(凌霜+柳柳)": ["5304311", "5301411"],
    "主城·1周年返场": ["81111"], "航迹·黑帆": ["15166", "15167", "15168", "15169", "15170"],
    "行军·黑帆": ["15161", "15162", "15163", "15164", "15165"],
}
case = "CASE " + " ".join(f"WHEN a.asset_id IN ({inl('Item_' + i for i in v)}) THEN '{k}'" for k, v in GROUPS.items()) + " END"
allids = inl("Item_" + i for v in GROUPS.values() for i in v)
RCa = RC.replace("o.", "a.")
SV = m._ANNIV_SERVERS
res["items"] = m.query(f"""SELECT g, rb, count(distinct uid) u FROM (
  SELECT {case} g, a.user_id uid, {RCa} rb FROM v1090.ods_user_asset a
  LEFT JOIN {m.rl_join('2026-09-03')} rl ON a.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-09-03')} lt ON a.user_id=lt.user_id
  WHERE a.partition_date BETWEEN '2026-09-04' AND '2026-10-05' AND a.created_at >= TIMESTAMP '{A0}' AND a.created_at < TIMESTAMP '{A1}'
    AND a.change_type='1' AND a.asset_id IN ({allids}) AND TRY_CAST(a.server_id AS INTEGER) IN ({SV})) t GROUP BY 1,2""", 500)
json.dump(res, open(os.path.join(OUT, "q20_full.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print({k: len(v) for k, v in res.items()})
