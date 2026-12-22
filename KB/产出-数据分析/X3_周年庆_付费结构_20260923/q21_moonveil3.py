"""外显付费面图 · 加「月影华裳 $49.99 三档买满」人数（10-13 用户要求）。
口径同 q20_full.py（96 服 / 周年全程 09-04~10-05 / pay_price 剔测试单 / R 级按 09-03 快照）。
三档 = ChainPack 715：19244 皮肤本体 / 19245 耳语信物 / 19246 亲昵信物，各 $49.99 限购 1 次、买完上一档才解锁下一档。
产出 q21_moonveil3.json：按 R 级 × 买到第几档（1/2/3）的去重人数。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/q21_moonveil3.py <本目录>
"""
import sys, json, os
OUT = sys.argv[1]
REG = r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_整体回归_20261008\compute.py"
src = open(REG, encoding="utf-8").read().split("def run(")[0]
sys.argv = [sys.argv[0], OUT]
exec(compile(src, "compute_head", "exec"))
RJ = f"LEFT JOIN {m.rl_join('2026-09-03')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-09-03')} lt ON o.user_id=lt.user_id"
AB_R = AB.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o {RJ} WHERE")
TIERS = ["19244", "19245", "19246"]
res = {"rows": m.query(f"""SELECT rb, k, count(*) u FROM (
  SELECT o.user_id uid, max({RC}) rb, count(distinct o.iap_id) k {AB_R} AND o.iap_id IN ({inl(TIERS)}) GROUP BY 1) t GROUP BY 1,2""", 100)}
json.dump(res, open(os.path.join(OUT, "q21_moonveil3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(res)
