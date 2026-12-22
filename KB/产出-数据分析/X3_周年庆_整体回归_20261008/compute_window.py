"""模块自身窗口分母：每个(期,模块)取该模块在该期的首末成交时刻作窗口，算同窗 96 服全游戏付费人数 → gt.json 的 mod_window。
另算周年 vs 马戏在共同 62 服上的模块收入/买家/付费人数 → mod_common / c_mod_common / conc_common。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
mod = gt["pack_module"]; cmod = gt["circus_pack_module"]
inl = lambda a: ",".join(f"'{x}'" for x in a)
case = lambda mp: "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in mp.items()) + " END"
PH = ("CASE WHEN o.created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 'P1' WHEN o.created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 'P2' "
      "WHEN o.created_at < TIMESTAMP '2026-09-28 08:00:00' THEN 'P3' ELSE 'P4' END")
V = "o.pay_status=1 AND o.actual_charge > 0"
AB = (f"FROM v1090.ods_user_order o WHERE {V} AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06' "
      f"AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER}")
# 1) 模块窗口
w = m.query(f"SELECT {PH} ph, {case(mod)} md, min(o.created_at) f, max(o.created_at) l {AB} AND o.iap_id IN ({inl(mod)}) GROUP BY 1,2", 500)
vals = ",".join(f"('{r['ph']}','{r['md']}',TIMESTAMP '{str(r['f'])[:19]}',TIMESTAMP '{str(r['l'])[:19]}')" for r in w)
den = m.query(f"""SELECT w.ph, w.md, count(distinct o.user_id) payers FROM (VALUES {vals}) AS w(ph, md, f, l)
  JOIN v1090.ods_user_order o ON o.created_at >= w.f AND o.created_at <= w.l
  WHERE {V} AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06' {m.SERVER_FILTER} GROUP BY 1,2""", 500)
dd = {(r["ph"], r["md"]): r["payers"] for r in den}
for r in w: r["payers"] = dd.get((r["ph"], r["md"]), 0); r["f"] = str(r["f"])[:16]; r["l"] = str(r["l"])[:16]
gt["mod_window"] = w
# 2) 共同 62 服
common = gt["common_servers"]; SF = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(common)})"
def side(ids, mp, t0, t1, pd):
    B = (f"FROM v1090.ods_user_order o WHERE {V} AND o.partition_date BETWEEN '{pd[0]}' AND '{pd[1]}' "
         f"AND o.created_at >= TIMESTAMP '{t0}' AND o.created_at < TIMESTAMP '{t1}' {SF}")
    mods = m.query(f"SELECT {case(mp)} md, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev {B} AND o.iap_id IN ({inl(ids)}) GROUP BY 1", 200)
    conc = m.query(f"""SELECT count(*) users, round(sum(s),0) rev, sum(CASE WHEN s>=585 THEN 1 ELSE 0 END) n585, round(sum(CASE WHEN s>=585 THEN s ELSE 0 END),0) r585,
      sum(CASE WHEN s<50 THEN 1 ELSE 0 END) n_lt50, round(sum(CASE WHEN s<50 THEN s ELSE 0 END),0) r_lt50
      FROM (SELECT o.user_id, sum(o.pay_price) s {B} AND o.iap_id IN ({inl(ids)}) GROUP BY 1) a""")
    return mods, conc[0]
gt["mod_common"], gt["conc_common"] = side(list(mod), mod, "2026-09-04 08:00:00", "2026-10-05 08:00:00", ("2026-09-03", "2026-10-06"))
gt["c_mod_common"], gt["c_conc_common"] = side(list(cmod), cmod, "2026-07-31 08:00:00", "2026-08-14 08:00:00", ("2026-07-30", "2026-08-15"))
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in sorted(w, key=lambda r: (r["md"], r["ph"])): print(r["md"], r["ph"], r["f"], r["l"], r["payers"])
print(gt["conc_common"], gt["c_conc_common"])
print([(r["md"], r["rev"], r["u"]) for r in gt["c_mod_common"] if r["md"] in ("扭蛋券礼包", "寻宝豪礼阶梯", "寻宝门票特惠")])
print([(r["md"], r["rev"], r["u"]) for r in gt["mod_common"] if r["md"] in ("扭蛋券礼包", "寻宝豪礼阶梯")])
