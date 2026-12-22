"""节日付费梯度 + 两档私密皮累充达成 + 外显获得人数 → gradient.json。
① 每人节日花费分档 × R级 + 分位数（万圣 102 服 / 节日包 / pay_price 剔测试单；周年对照读周年 gradient.json）。
② 节日总累充（挚礼）两期 $800 私密皮：按奖励道具获得（ods_user_asset change_type='1'）数人，渠道 reason_id 拆开。
③ 万圣全部外显获得人数×渠道（同外显付费面 README 清单）。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
RJ = f"LEFT JOIN {m.rl_join('2026-10-15')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON o.user_id=lt.user_id"
per_user = (f"SELECT o.user_id uid, max({m.RCLASS}) rb, sum(o.pay_price) s FROM v1090.ods_user_order o {RJ} WHERE o.pay_status=1 AND o.actual_charge>0 "
            f"AND o.partition_date BETWEEN '2026-10-15' AND '2026-11-08' AND o.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND o.created_at < TIMESTAMP '2026-11-07 08:00:00' "
            f"{m.SERVER_FILTER} AND o.iap_id IN ({inl(gt['pack_module'])}) GROUP BY 1")
B = ("CASE WHEN s<50 THEN '0050' WHEN s<100 THEN '0100' WHEN s<200 THEN '0200' WHEN s<300 THEN '0300' WHEN s<500 THEN '0500' "
     "WHEN s<800 THEN '0800' WHEN s<1200 THEN '1200' WHEN s<2000 THEN '2000' WHEN s<3000 THEN '3000' WHEN s<5000 THEN '5000' ELSE '9999' END")
res = {"hw_bucket": m.query(f"SELECT {B} bk, rb, count(*) n, round(sum(s),0) rev FROM ({per_user}) t GROUP BY 1,2", 2000),
       "hw_pct": m.query(f"""SELECT count(*) users, round(sum(s),0) rev, round(approx_percentile(s,0.5),0) p50, round(approx_percentile(s,0.75),0) p75,
         round(approx_percentile(s,0.9),0) p90, round(approx_percentile(s,0.95),0) p95, round(approx_percentile(s,0.99),0) p99 FROM ({per_user}) t""", 10),
       "hw_pct_by_r": m.query(f"""SELECT rb, count(*) users, round(approx_percentile(s,0.25),0) p25, round(approx_percentile(s,0.5),0) p50,
         round(approx_percentile(s,0.75),0) p75, round(approx_percentile(s,0.9),0) p90 FROM ({per_user}) t GROUP BY rb""", 50)}
SKINS = {"Item_5304204": "私密·夜玫瑰 玫瑰私语（挚礼1期 $800）", "Item_5302205": "私密·阿迪娜 午夜猎痕（挚礼2期 $800）",
         "Item_5304202": "传说·血月伪装夜玫瑰（福箱本服榜前3/大奖随机）", "Item_5304211": "至尊·血月伪装高级皮（福箱全服榜前20）", "Item_5302203": "传说·月蚀猎装阿迪娜（弹珠本服榜/宝箱随机）", "Item_5302211": "至尊·月蚀猎装高级皮（弹珠跨服榜）",
         "Item_5304212": "头像框·血月（集市兑换）", "Item_5302212": "头像框·月蚀（兑换店）", "Item_5301705": "皮·窖藏侍酒师赛米拉（猜酒杯第50关）",
         "Item_5303601": "典藏·万圣魔女哈妮", "Item_5304503": "典藏·亡灵花祭露娜", "Item_81001": "预购·南瓜灯岬主城",
         "Item_152033": "万圣之约·南瓜糖果屋"}
sfa = m.SERVER_FILTER.replace("o.server_id", "a.server_id")
res["skins"] = m.query(f"""SELECT a.asset_id, a.reason_id, a.reason_sub_id, count(distinct a.user_id) u, sum(a.change_count) n FROM v1090.ods_user_asset a
  WHERE a.partition_date BETWEEN '2026-10-15' AND '2026-11-09' AND a.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND a.created_at < TIMESTAMP '2026-11-09 08:00:00'
  AND a.change_type='1' AND a.asset_id IN ({inl(SKINS)}) {sfa} GROUP BY 1,2,3""", 500)
res["skins_uniq"] = m.query(f"""SELECT a.asset_id, count(distinct a.user_id) u FROM v1090.ods_user_asset a
  WHERE a.partition_date BETWEEN '2026-10-15' AND '2026-11-09' AND a.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND a.created_at < TIMESTAMP '2026-11-09 08:00:00'
  AND a.change_type='1' AND a.asset_id IN ({inl(SKINS)}) {sfa} GROUP BY 1""", 50)
res["skin_names"] = SKINS
json.dump(res, open(os.path.join(OUT, "gradient.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(res["hw_pct"], res["hw_pct_by_r"])
for r in sorted(res["skins"], key=lambda r: (r["asset_id"], -r["u"])): print(SKINS[r["asset_id"]], r["reason_id"], r["reason_sub_id"], r["u"], r["n"])
print(res["skins_uniq"])
