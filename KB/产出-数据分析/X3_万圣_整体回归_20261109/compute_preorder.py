r"""主城皮投放方式对比：万圣预购（直购 $99.99，19400 → 南瓜灯岬 81001）vs 周年寻宝（抽奖，内圈大奖 = 星辉蛋糕城 81157）→ gt.json 的 preorder_vs_treasure。
万圣：102 服清单（m.SERVER_FILTER），窗口 = 审批放行 10-19 21:15:21 → 节日结束 11-07 08:00，R 级 10-18 快照。
周年：96 服（m.SERVER_FILTER_VAL），寻宝 SKU = 寻宝豪礼 81341-349 + 门票特惠 81323-325 + 寻宝券锚点 130079-083（沿用 X3_周年庆_主城皮肤投放对比_20261008），
窗口 09-28 00:00 → 10-05 08:00（寻宝首单 09-28 11:02 / 末单 10-05 07:58），R 级 09-27 快照。分母 = 窗口该服段全游戏付费人数；R 级口径同本案 RCLASS（快照 + 累充兜底）。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
TB = [str(i) for i in range(81341, 81350)] + ["81323", "81324", "81325"] + [str(i) for i in range(130079, 130084)]
CASES = {"万圣预购": dict(t0="2026-10-19 21:15:21", t1="2026-11-07 08:00:00", asof="2026-10-18", packs=["19400"], skin="Item_81001", sf=m.SERVER_FILTER, p1="2026-11-08"),
         "周年寻宝": dict(t0="2026-09-28 00:00:00", t1="2026-10-05 08:00:00", asof="2026-09-27", packs=TB, skin="Item_81157", sf=m.SERVER_FILTER_VAL, p1="2026-10-10")}
out = {}
for k, c in CASES.items():
    inl = ",".join(f"'{x}'" for x in c["packs"])
    rows = m.query(f"""WITH o AS (SELECT o.user_id uid, max({m.RCLASS}) rb, sum(CASE WHEN o.iap_id IN ({inl}) THEN o.pay_price ELSE 0 END) r,
        sum(CASE WHEN o.iap_id IN ({inl}) THEN 1 ELSE 0 END) n
      FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(c['asof'])} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(c['asof'])} lt ON o.user_id=lt.user_id
      WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '{c['t0'][:10]}' AND '{c['t1'][:10]}'
        AND o.created_at >= TIMESTAMP '{c['t0']}' AND o.created_at < TIMESTAMP '{c['t1']}' {c['sf']} GROUP BY o.user_id),
      s AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '{c['t0'][:10]}' AND '{c['p1']}' AND change_type='1' AND asset_id='{c['skin']}')
      SELECT rb, count(*) payers, count(CASE WHEN r>0 THEN 1 END) buyers, round(sum(r),2) rev, sum(n) orders, max(r) maxu,
        count(CASE WHEN s.user_id IS NOT NULL THEN 1 END) skin_payers, count(CASE WHEN s.user_id IS NOT NULL AND r=0 THEN 1 END) skin_nopay
      FROM o LEFT JOIN s ON o.uid=s.user_id GROUP BY ROLLUP(rb)""")
    tot = m.query(f"SELECT count(DISTINCT user_id) u FROM v1090.ods_user_asset WHERE partition_date BETWEEN '{c['t0'][:10]}' AND '{c['p1']}' AND change_type='1' AND asset_id='{c['skin']}'")[0]["u"]
    days = (__import__("datetime").datetime.fromisoformat(c["t1"]) - __import__("datetime").datetime.fromisoformat(c["t0"])).total_seconds() / 86400
    out[k] = {"window": [c["t0"], c["t1"]], "days": round(days, 2), "asof": c["asof"], "skin": c["skin"], "skin_total": tot, "rows": rows}
    print(k, round(days, 2), "skin_total", tot); [print("  ", r) for r in rows]
gt["preorder_vs_treasure"] = out
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
