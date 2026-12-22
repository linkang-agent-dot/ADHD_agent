"""开箱复开衰减 · ③历届开箱线横比（只读）。
开箱线核心包 = 配置里 Content 含该期开箱钥匙的付费包（链式 + 无限购锚点 + 抢购），不含福箱 BP / 每日礼包（各期口径一致，便于横比）。
包清单来源：origin/master Pack__Pack.Content → Reward 组含钥匙道具（ActvCrafting.Consume）。窗口 = 数仓首末成交（北京时间，见输出 first/last）。
服段：各期不限服（历届部署服段不同）⇒ 只比率 / 每服每天，不比绝对值。周年两池另给 96 服口径。
运行：cd C:\\ADHD_agent\\skills\\x3-festival-monitor && python <本文件>  → 同目录 history_box.json
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
inl = lambda a: ",".join(f"'{x}'" for x in a)
rng = lambda a, b: [str(i) for i in range(a, b + 1)]

BOXES = [
  dict(key="情人节", crafting=1514, ao=101514, rank=172, key_item=1134,
       iaps=rng(210701, 210717) + ["210921"], part=("2026-01-25", "2026-03-31"), sf=""),
  dict(key="春节", crafting=1515, ao=101515, rank=177, key_item=1138,
       iaps=rng(210801, 210815), part=("2026-01-25", "2026-03-31"), sf=""),
  dict(key="世界杯", crafting=1516, ao=101516, rank=1005, key_item=1146,
       iaps=rng(211001, 211015), part=("2026-06-15", "2026-07-25"), sf=""),
  dict(key="马戏", crafting=1517, ao=101026, rank=2003, key_item=1209,
       iaps=rng(211032, 211045) + ["13025", "13026", "13027", "13028", "13040"], part=("2026-07-25", "2026-08-25"), sf=""),
  dict(key="周年池1", crafting=1518, ao=101031, rank=2010, key_item=1226,
       iaps=rng(211109, 211121) + ["130063", "130064", "130065", "130066", "130067", "211130", "211133", "211138", "211141"],
       part=("2026-09-03", "2026-09-15"), win=("2026-09-04 08:00:00", "2026-09-14 08:00:00"), sf=""),
  dict(key="周年池2", crafting=1519, ao=101032, rank=2012, key_item=1226,
       iaps=rng(211109, 211121) + ["130063", "130064", "130065", "130066", "130067", "211130", "211133", "211138", "211141"],
       part=("2026-09-20", "2026-09-29"), win=("2026-09-21 08:00:00", "2026-09-28 08:00:00"), sf=""),
]
# 周年 96 服口径（与 gt.json / 用户给的 $79.0k/$24.4k 同口径的复核行，含 BP）
for k, w in (("周年池1_96服含BP", ("2026-09-04 08:00:00", "2026-09-14 08:00:00")), ("周年池2_96服含BP", ("2026-09-21 08:00:00", "2026-09-28 08:00:00"))):
    BOXES.append(dict(key=k, iaps=rng(211110, 211120)[::2] + ["130061", "130062", "130063", "130064", "130065", "130066", "130067"],
                      part=(w[0][:10], "2026-09-29"), win=w, sf=m.SERVER_FILTER))

out = {}
for b in BOXES:
    tw = f"AND o.created_at >= TIMESTAMP '{b['win'][0]}' AND o.created_at < TIMESTAMP '{b['win'][1]}'" if b.get("win") else ""
    base = f"""v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0
      AND o.partition_date BETWEEN '{b['part'][0]}' AND '{b['part'][1]}' {tw} {b['sf']}"""
    sql = f"""WITH u AS (SELECT o.user_id, sum(o.pay_price) p, min(o.created_at) f, max(o.created_at) l, count(distinct o.server_id) ns, max(o.server_id) sid
      FROM {base} AND o.iap_id IN ({inl(b['iaps'])}) GROUP BY 1),
     r AS (SELECT p, f, l, sid, row_number() OVER (ORDER BY p DESC) rk FROM u)
    SELECT count(*) buyers, round(sum(p),0) rev, min(f) first_at, max(l) last_at, count(distinct sid) servers,
      round(sum(CASE WHEN rk<=20 THEN p ELSE 0 END),0) top20, round(max(CASE WHEN rk=20 THEN p END),0) top20_line,
      round(avg(CASE WHEN rk BETWEEN 21 AND 60 THEN p END),1) r21_60_avg, round(max(p),0) top1,
      sum(CASE WHEN p>=300 THEN 1 ELSE 0 END) n_ge300, round(sum(CASE WHEN p>=300 THEN p ELSE 0 END),0) rev_ge300,
      sum(CASE WHEN p>=585 THEN 1 ELSE 0 END) n_ge585, round(sum(CASE WHEN p>=585 THEN p ELSE 0 END),0) rev_ge585,
      sum(CASE WHEN p<50 THEN 1 ELSE 0 END) n_lt50, round(approx_percentile(p,0.5),1) median
    FROM r"""
    r = m.query(sql)[0]
    # 窗口内同服段全游戏付费人数（分母）：服 = 本线有成交的服
    wf = r["first_at"]; wl = r["last_at"]
    pay = m.query(f"""SELECT count(distinct o.user_id) payers FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0
      AND o.partition_date BETWEEN '{b['part'][0]}' AND '{b['part'][1]}'
      AND o.created_at >= TIMESTAMP '{str(wf)[:19]}' AND o.created_at <= TIMESTAMP '{str(wl)[:19]}' {b['sf']}
      AND o.server_id IN (SELECT DISTINCT o.server_id FROM {base} AND o.iap_id IN ({inl(b['iaps'])}))""")[0]
    r = {k: (float(v) if isinstance(v, (int, float)) or (isinstance(v, str) and v.replace('.', '', 1).isdigit()) else v) for k, v in r.items()}
    r["payers_window_same_servers"] = int(pay["payers"])
    from datetime import datetime
    d0 = datetime.fromisoformat(str(wf)[:19]); d1 = datetime.fromisoformat(str(wl)[:19])
    days = max(1, round((d1 - d0).total_seconds() / 86400))
    r["days"] = days
    r["rev_per_server_day"] = round(r["rev"] / r["servers"] / days, 1)
    r["buyers_per_server"] = round(r["buyers"] / r["servers"], 2)
    r["payrate_in_payers"] = round(r["buyers"] / r["payers_window_same_servers"], 4)
    r["arppu"] = round(r["rev"] / r["buyers"], 1)
    r["top20_share"] = round(r["top20"] / r["rev"], 3)
    r["ge585_per_server"] = round(r["n_ge585"] / r["servers"], 3)
    r["cfg"] = {k: b[k] for k in ("crafting", "ao", "rank", "key_item") if k in b}
    r["iaps"] = b["iaps"]
    out[b["key"]] = r
    print(b["key"], json.dumps({k: v for k, v in r.items() if k != "iaps"}, ensure_ascii=False, default=str))

json.dump(out, open(os.path.join(HERE, "history_box.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
