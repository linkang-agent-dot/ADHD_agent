"""黑五版（克隆万圣 compute_window.py）。模块自身窗口分母（task-checker 周年 10-08 要求）：每个(段,模块)取首末成交作窗口，算同窗 102 服全游戏付费人数 → mod_window。
大富翁另按 4 期（北京 08:00 分界，P1 10-18~10-24 / P2 10-24~10-29 / P3 10-29~11-02 / P4 11-02~11-07）拆 → mono_phase（周年 4 期见周年 README）。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
mod = gt["pack_module"]; inl = lambda a: ",".join(f"'{x}'" for x in a)
case = lambda mp: "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in mp.items()) + " END"
PH = ("CASE WHEN o.created_at < TIMESTAMP '2026-11-23 08:00:00' THEN 'S1' WHEN o.created_at < TIMESTAMP '2026-11-30 08:00:00' THEN 'S2' ELSE 'S3' END")
V = "o.pay_status=1 AND o.actual_charge > 0"
HB = (f"FROM v1090.ods_user_order o WHERE {V} AND o.partition_date BETWEEN '2026-11-12' AND '2026-12-08' "
      f"AND o.created_at >= TIMESTAMP '2026-11-13 08:00:00' AND o.created_at < TIMESTAMP '2026-12-07 08:00:00' {m.SERVER_FILTER}")
def windows(key, grp_sql, grp_name):
    w = m.query(f"""SELECT {grp_sql} ph, {case(mod)} md, min(o.created_at) f, max(o.created_at) l, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev
      {HB} AND o.iap_id IN ({inl(mod)}) GROUP BY 1,2""", 500)
    w = [r for r in w if r["ph"] is not None]
    vals = ",".join(f"('{r['ph']}','{r['md']}',TIMESTAMP '{str(r['f'])[:19]}',TIMESTAMP '{str(r['l'])[:19]}')" for r in w)
    den = m.query(f"""SELECT w.ph, w.md, count(distinct o.user_id) payers FROM (VALUES {vals}) AS w(ph, md, f, l)
      JOIN v1090.ods_user_order o ON o.created_at >= w.f AND o.created_at <= w.l
      WHERE {V} AND o.partition_date BETWEEN '2026-11-12' AND '2026-12-08' {m.SERVER_FILTER} GROUP BY 1,2""", 500)
    dd = {(r["ph"], r["md"]): r["payers"] for r in den}
    for r in w:
        r["payers"] = dd.get((r["ph"], r["md"]), 0); r["f"] = str(r["f"])[:16]; r["l"] = str(r["l"])[:16]
        r["payrate"] = r["u"] / r["payers"] if r["payers"] else None; r["arpu"] = r["rev"] / r["payers"] if r["payers"] else None; r["arppu"] = r["rev"] / r["u"]
    gt[key] = w
    for r in sorted(w, key=lambda r: (r["md"], r["ph"])):
        print(key, r["md"], r["ph"], r["f"], r["l"], r["u"], r["rev"], r["payers"], f"{r['payrate']*100:.1f}% ${r['arpu']:.2f} ${r['arppu']:.0f}")
windows("mod_window", PH, "段")
MONO = [p for p, v in mod.items() if v in ("巡航通行证", "航海之路·成就礼包", "航海之路·抽奖券", "航海之路·罗盘连锁", "航海之路·存钱罐")]
mono_mod = {p: "大富翁线" for p in MONO}
# 黑五 4 期按通行证包号首末成交切（130116-17 P1 11-16~21 / 130118-19 P2 11-21~25 / 130120-21 P3 11-25~30 / 130122-23 P4 11-30~12-07），排期表的分期不准
MP = ("CASE WHEN o.created_at < TIMESTAMP '2026-11-21 08:00:00' THEN 'P1艾琳娜' WHEN o.created_at < TIMESTAMP '2026-11-25 08:00:00' THEN 'P2克里斯塔尔' "
      "WHEN o.created_at < TIMESTAMP '2026-11-30 08:00:00' THEN 'P3爱莉希雅' ELSE 'P4星璃' END")
mod_bak = mod; mod = mono_mod
windows("mono_phase", MP, "期")
mod = mod_bak
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
