r"""三段轮换玩法分 R 对比（对照周年 line_r.json：开箱首轮 / 弹珠 / 开箱复开 / 挖孔）。
各玩法用本段窗口（北京 08:00 分界）；R 级 = 该段开始前一天快照（m.rl_join + 累充兜底）；付费率分母 = 该段该 R 全游戏付费人数；收入 pay_price 剔测试单；102 服清单。
另加 贯穿线（大富翁线 / 外显直售 / 货架）用全节窗口。→ line_r.json"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
packs = {}
for p, md in gt["pack_module"].items(): packs.setdefault(gt["mod_line"][md], set()).add(p)
packs["全部节日包"] = set(gt["pack_module"])
CASES = [("福箱·夜玫瑰(S1)", "福箱线", "2026-10-16 08:00:00", "2026-10-26 08:00:00", "2026-10-15"),
         ("猜酒杯(S2)", "猜酒杯线", "2026-10-26 08:00:00", "2026-10-31 08:00:00", "2026-10-25"),
         ("弹珠·阿迪娜(S3)", "弹珠线", "2026-10-31 08:00:00", "2026-11-07 08:00:00", "2026-10-30"),
         ("大富翁线(全节)", "大富翁线", "2026-10-16 08:00:00", "2026-11-07 08:00:00", "2026-10-15"),
         ("外显直售(全节)", "外显直售", "2026-10-16 08:00:00", "2026-11-07 08:00:00", "2026-10-15"),
         ("货架(全节)", "货架", "2026-10-16 08:00:00", "2026-11-07 08:00:00", "2026-10-15"),
         ("节日整体(全节)", "全部节日包", "2026-10-16 08:00:00", "2026-11-07 08:00:00", "2026-10-15")]
out = {"packs": {k: sorted(v) for k, v in packs.items()}, "cases": {}}
for name, line, t0, t1, asof in CASES:
    inl = ",".join(f"'{x}'" for x in sorted(packs[line]))
    rows = m.query(f"""SELECT rb, count(distinct uid) payers, count(distinct CASE WHEN isl THEN uid END) buyers,
      round(sum(CASE WHEN isl THEN r ELSE 0 END),0) rev, round(sum(r),0) allrev FROM (
      SELECT {m.RCLASS} rb, o.user_id uid, o.pay_price r, (o.iap_id IN ({inl})) isl
      FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(asof)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(asof)} lt ON o.user_id=lt.user_id
      WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{t0[:10]}' AND '{t1[:10]}'
      AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' {m.SERVER_FILTER}) t GROUP BY ROLLUP(rb)""")
    out["cases"][name] = {"window": [t0, t1], "asof": asof, "rows": rows}
    print(name); [print("  ", r) for r in rows]
json.dump(out, open(os.path.join(OUT, "line_r.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
