"""大富翁（activity_voyage_reward）四期英雄养成道具产出：每期 52003 万能传奇信物 / 19003 传奇技能书 / 19002 史诗技能书 发放量、领取人数，
对比该期大富翁线流水（巡游BP+成就+罗盘+存钱罐+航海券）→ 每 $ 产出。96 服。写 h_voyage.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "..", "gt.json"), encoding="utf-8"))
P = {"W1 凌霜": ("2026-09-07 08:00:00", "2026-09-14 08:00:00"), "W2 赛米拉": ("2026-09-16 08:00:00", "2026-09-21 08:00:00"),
     "W3 柳柳": ("2026-09-21 08:00:00", "2026-09-28 08:00:00"), "W4 海盗": ("2026-09-28 08:00:00", "2026-10-05 08:00:00")}
mono = [k for k, v in gt["pack_module"].items() if v in ("巡游通行证", "大富翁成就礼包", "大富翁罗盘连锁", "存钱罐", "航海抽奖券")]
inl = ",".join(f"'{x}'" for x in mono); sfa = m.SERVER_FILTER.replace("o.server_id", "a.server_id")
res = {}
for k, (a, b) in P.items():
    it = m.query(f"""SELECT a.asset_id, count(distinct a.user_id) u, sum(TRY_CAST(a.change_count AS bigint)) q FROM v1090.ods_user_asset a
      WHERE a.change_type='1' AND a.reason_id='activity_voyage_reward' AND a.partition_date BETWEEN '{a[:10]}' AND '{b[:10]}'
      AND a.created_at >= TIMESTAMP '{a}' AND a.created_at < TIMESTAMP '{b}' AND a.asset_id IN ('Item_52003','Item_19003','Item_19002') {sfa} GROUP BY 1""")
    part = m.query(f"""SELECT count(distinct a.user_id) u FROM v1090.ods_user_asset a WHERE a.reason_id='activity_voyage_reward' AND a.change_type='1'
      AND a.partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND a.created_at >= TIMESTAMP '{a}' AND a.created_at < TIMESTAMP '{b}' {sfa}""")[0]["u"]
    rv = m.query(f"""SELECT round(sum(o.pay_price),0) rev, count(distinct o.user_id) u FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0
      AND o.partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND o.created_at >= TIMESTAMP '{a}' AND o.created_at < TIMESTAMP '{b}' AND o.iap_id IN ({inl}) {m.SERVER_FILTER}""")[0]
    days = (m.datetime.strptime(b, "%Y-%m-%d %H:%M:%S") - m.datetime.strptime(a, "%Y-%m-%d %H:%M:%S")).days
    res[k] = {"days": days, "participants": part, "mono_rev": rv["rev"], "mono_buyers": rv["u"], "items": {x["asset_id"]: {"u": x["u"], "q": x["q"]} for x in it}}
json.dump(res, open(os.path.join(OUT, "h_voyage.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("期 | 天 | 领奖人数 | 大富翁流水 | 52003 量 / 人均 / 每$ | 19003 量 / 每$ | 19002 量")
for k, v in res.items():
    i = v["items"]; q = lambda a: i.get(a, {}).get("q", 0) or 0
    print(f"{k} | {v['days']} | {v['participants']:,} | ${v['mono_rev']:,.0f} | {q('Item_52003'):,} / {q('Item_52003')/v['participants']:.1f} / {q('Item_52003')/v['mono_rev']:.2f} | {q('Item_19003'):,} / {q('Item_19003')/v['mono_rev']:.1f} | {q('Item_19002'):,}")
