r"""验证周年 P0①「节日英雄养成 ROI 平衡」（砍大富翁 / 集市的万能传奇信物 52003 投放）在万圣的效果 → gt.json 的 hero_roi。
方案与验证标准 = ..\X3_周年庆_整体回归_20261008\英雄ROI摊平\P0①_节日英雄养成ROI平衡方案_20261008.md 第四节。
1) 52003 按渠道获得量（两节日同一套分类、同一条 SQL）÷ 节日流水 → 每 $ 个数（周年口径 0.61，目标 ≤0.4）
   明确归节日 = 大富翁关卡 activity_voyage_reward + 玩法关卡（挖孔 dig_keys_reward / 弹珠 actv_marble_task_reward / 猜酒杯 wine_cup_reward）
               + 节日兑换（周年集市 101346-51 / 万圣集市 101352 + 纪念卡兑换 101353-56）+ 节日礼包直给；activity_reward / 邮件 / BP 数仓分不出活动，另列参考。
2) 大富翁每期 52003 ÷ 该期大富翁线流水（周年取 h_voyage.json，万圣按 mono_phase 窗口现查）。
3) 中小R 节日付费率：周年只取前 22 天（09-04 08:00→09-26 08:00）对齐万圣天数。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
AD = os.path.join(OUT, "..", "X3_周年庆_整体回归_20261008"); A = json.load(open(os.path.join(AD, "gt.json"), encoding="utf-8"))
q = lambda xs: ",".join(f"'{x}'" for x in xs)
CASES = {"周年": dict(t0="2026-09-04 08:00:00", t1="2026-10-05 08:00:00", sf=m.SERVER_FILTER_VAL, packs=list(A["pack_module"]), ex=[str(i) for i in range(101346, 101352)],
                    frev=next(r["frev"] for r in A["phase"] if r["ph"] is None)),
         "万圣": dict(t0="2026-10-16 08:00:00", t1="2026-11-07 08:00:00", sf=m.SERVER_FILTER, packs=list(gt["pack_module"]), ex=[str(i) for i in range(101352, 101357)],
                    frev=next(r["frev"] for r in gt["phase"] if r["ph"] is None))}
GAME = ("dig_keys_reward", "actv_marble_task_reward", "wine_cup_reward")
out = {"cases": {}}
for k, c in CASES.items():
    sfa = c["sf"].replace("o.server_id", "a.server_id")
    rows = m.query(f"""SELECT CASE WHEN a.reason_id='activity_voyage_reward' THEN '大富翁关卡'
        WHEN a.reason_id IN ({q(GAME)}) THEN '玩法关卡（挖孔/弹珠/猜酒杯）'
        WHEN a.reason_id='activity_exchange' AND split_part(a.reason_sub_id,'_',1) IN ({q(c['ex'])}) THEN '节日兑换（集市+纪念卡）'
        WHEN a.reason_id='buy_gift' AND a.reason_sub_id IN ({q(c['packs'])}) THEN '节日礼包直给'
        WHEN a.reason_id='activity_reward' THEN '参考·活动奖励（含大富翁阶段奖/累充，分不开）'
        WHEN a.reason_id='Mail' THEN '参考·邮件（榜奖等，模板混用）'
        WHEN a.reason_id LIKE 'activity_battle_pass%' THEN '参考·BP'
        ELSE '其他（常驻等）' END ch, a.reason_id rid, count(distinct a.user_id) u, sum(TRY_CAST(a.change_count AS bigint)) qty
      FROM v1090.ods_user_asset a WHERE a.change_type='1' AND a.asset_id='Item_52003' AND a.partition_date BETWEEN '{c['t0'][:10]}' AND '{c['t1'][:10]}'
        AND a.created_at >= TIMESTAMP '{c['t0']}' AND a.created_at < TIMESTAMP '{c['t1']}' {sfa} GROUP BY 1,2""", 5000)
    ch = {}
    for r in rows:
        x = ch.setdefault(r["ch"], {"qty": 0, "detail": {}}); x["qty"] += r["qty"] or 0; x["detail"][r["rid"]] = r["qty"]
    out["cases"][k] = {"window": [c["t0"], c["t1"]], "frev": c["frev"], "channels": ch}
    print(k, c["frev"], {kk: v["qty"] for kk, v in ch.items()})
# 2 万圣大富翁每期
mp = []
for r in sorted(gt["mono_phase"], key=lambda r: r["f"]):
    v = m.query(f"""SELECT sum(TRY_CAST(a.change_count AS bigint)) q, count(distinct a.user_id) u FROM v1090.ods_user_asset a WHERE a.change_type='1' AND a.reason_id='activity_voyage_reward'
      AND a.asset_id='Item_52003' AND a.partition_date BETWEEN '{r['f'][:10]}' AND '{r['l'][:10]}' AND a.created_at >= TIMESTAMP '{r['f']}:00' AND a.created_at <= TIMESTAMP '{r['l']}:59' {m.SERVER_FILTER.replace('o.server_id','a.server_id')}""")[0]
    mp.append({"ph": r["ph"], "f": r["f"], "l": r["l"], "rev": r["rev"], "q52003": v["q"], "u": v["u"]}); print(mp[-1])
out["mono_hw"] = mp
out["mono_an"] = json.load(open(os.path.join(AD, "英雄ROI摊平", "h_voyage.json"), encoding="utf-8"))
# 3 周年前 22 天分 R 节日付费率
out["anniv22_r"] = m.query(f"""SELECT rb, count(distinct uid) payers, count(distinct CASE WHEN isl THEN uid END) fbuyers FROM (
   SELECT {m.RCLASS} rb, o.user_id uid, (o.iap_id IN ({q(CASES['周年']['packs'])})) isl FROM v1090.ods_user_order o
   LEFT JOIN {m.rl_join('2026-09-03')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-09-03')} lt ON o.user_id=lt.user_id
   WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-04' AND '2026-09-26'
   AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-09-26 08:00:00' {m.SERVER_FILTER_VAL}) t GROUP BY ROLLUP(rb)""")
print(out["anniv22_r"])
gt["hero_roi"] = out
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
