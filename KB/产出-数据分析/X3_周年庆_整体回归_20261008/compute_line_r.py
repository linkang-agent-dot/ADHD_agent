r"""周年三大轮换玩法（开箱首轮 / 弹珠 / 开箱复开 / 挖孔）分 R 级对比：付费率 / ARPPU / 流水占比。
口径：各玩法用自己那一期的窗口（分期见 compute.py PH，北京 08:00 分界）；R 级=该期开始前一天快照（m.rl_join，累充兜底）；
付费率分母=该期该 R 级全游戏付费人数；收入=pay_price 且 actual_charge>0；96 服。线归属沿用 compute.py 的 LINE。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute_line_r.py <本目录>  → line_r.json"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
ids, mod = m.load_festival_packs()
mod.update({"13045": "弹珠锚点", "13046": "弹珠锚点", "13047": "弹珠锚点", "13048": "弹珠锚点", "13049": "弹珠锚点"})
LINE = {"开箱豪礼连锁": "开箱线", "钥匙锚点": "开箱线", "福箱通行证": "开箱线",
        "弹珠直购连锁": "弹珠线", "星光巡演BP": "弹珠线", "弹珠锚点": "弹珠线", "挖孔寻宝": "挖孔线"}
packs = {}
for p, md in mod.items():
    if LINE.get(md): packs.setdefault(LINE[md], set()).add(p)
CASES = [("开箱首轮", "开箱线", "2026-09-04 08:00:00", "2026-09-14 08:00:00", "2026-09-03"),
         ("弹珠", "弹珠线", "2026-09-14 08:00:00", "2026-09-21 08:00:00", "2026-09-13"),
         ("开箱复开", "开箱线", "2026-09-21 08:00:00", "2026-09-28 08:00:00", "2026-09-20"),
         ("挖孔", "挖孔线", "2026-09-28 08:00:00", "2026-10-05 08:00:00", "2026-09-27")]
out = {"packs": {k: sorted(v) for k, v in packs.items()}, "cases": {}}
for name, line, t0, t1, asof in CASES:
    inl = ",".join(f"'{x}'" for x in sorted(packs[line]))
    sql = f"""SELECT rb, count(distinct uid) payers, count(distinct CASE WHEN isl THEN uid END) buyers,
      round(sum(CASE WHEN isl THEN r ELSE 0 END),0) rev, round(sum(r),0) allrev FROM (
      SELECT {m.RCLASS} rb, o.user_id uid, o.pay_price r, (o.iap_id IN ({inl})) isl
      FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(asof)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(asof)} lt ON o.user_id=lt.user_id
      WHERE o.pay_status=1 AND o.actual_charge>0 AND o.user_id<>'2105947'
      AND o.partition_date BETWEEN '{t0[:10]}' AND '{t1[:10]}' AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' {m.SERVER_FILTER}) t
      GROUP BY ROLLUP(rb)"""
    out["cases"][name] = {"window": [t0, t1], "asof": asof, "rows": m.query(sql)}
    print(name, out["cases"][name]["rows"])
json.dump(out, open(os.path.join(OUT, "line_r.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
