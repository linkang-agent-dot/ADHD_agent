# -*- coding: utf-8 -*-
"""读 gt_<H>h.json → 汇总指标写 summary_<H>h.json 并打印。一个数只在这里算一次。
用法：python summarize.py 144   （或 tonow）"""
import sys, json, statistics as st, datetime as dt, os
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1] if len(sys.argv) > 1 else "144"
g = json.load(open(os.path.join(D, f"gt_{tag}h.json"), encoding="utf-8"))
M = g["meta"]; COMMON = set(M["common_servers"])
LAUNCH = {"万圣": dt.datetime(2026, 10, 16, 15, 46), "周年": dt.datetime(2026, 9, 4, 8, 0)}
BK = [(0, 0, "$0"), (0.01, 199.99, "$1-199"), (200, 499.99, "$200-499"), (500, 799.99, "$500-799"),
      (800, 999.99, "$800-999"), (1000, 1e12, "$1000+")]
FINE = [(600, 699.99), (700, 799.99), (800, 899.99), (900, 999.99), (1000, 1199.99)]
ts = lambda s: dt.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S") if s else None

def agg(rows, fest, spend_key):
    payers = [r for r in rows if r["rev"] > 0]
    fp = [r for r in rows if r["frev"] > 0]
    frev = sum(r["frev"] for r in rows); rev = sum(r["rev"] for r in rows)
    sp = [r[spend_key] for r in rows]
    out = dict(n_active=sum(r["active"] for r in rows), n_pop=len(rows), n_payers=len(payers), n_fest_payers=len(fp),
               rev=round(rev), fest_rev=round(frev), wl_rev=round(sum(r["wrev"] for r in rows)),
               fest_pay_rate_of_payers=len(fp) / max(len(payers), 1), fest_pay_rate_of_pop=len(fp) / max(len(rows), 1),
               fest_arpu_payers=frev / max(len(payers), 1), fest_arppu=frev / max(len(fp), 1),
               fest_share=frev / max(rev, 1), total_arppu=rev / max(len(payers), 1),
               fest_median_buyers=st.median([r["frev"] for r in fp]) if fp else 0,
               fest_max=max([r["frev"] for r in rows] or [0]),
               reach20=sum(1 for r in rows if r["t20"]), reach800=sum(1 for r in rows if r["t800"]),
               spend_ge800=sum(1 for x in sp if x >= 800))
    out["reach800_rate_pop"] = out["reach800"] / max(len(rows), 1)
    out["reach800_rate_payers"] = out["reach800"] / max(len(payers), 1)
    out["hist"] = {lab: sum(1 for x in sp if (lo <= x <= hi if lo > 0 else x == 0)) for lo, hi, lab in BK}
    out["fine"] = {f"${int(lo)}-{int(hi)}": sum(1 for x in sp if lo <= x <= hi) for lo, hi in FINE}
    near = [x for x in sp if 500 <= x < 800]
    out["gap_500_799"] = dict(n=len(near), mean_gap=(800 - st.mean(near)) if near else None,
                              median_gap=(800 - st.median(near)) if near else None)
    near2 = [x for x in sp if 700 <= x < 800]
    out["gap_700_799"] = dict(n=len(near2), mean_gap=(800 - st.mean(near2)) if near2 else None)
    re_ = [r for r in rows if r["t800"]]
    out["after_cross"] = [dict(user=r["user_id"], c800=round(r["c800"]), wl_total=round(r["wpts"]),
                               after=round(r["wpts"] - r["c800"]),
                               day=int((ts(r["t800"]) - LAUNCH[fest]).total_seconds() // 86400) + 1) for r in re_]
    out["reach_by_day"] = {k: sum(1 for r in re_ if (ts(r["t800"]) - LAUNCH[fest]).total_seconds() < k * 86400) for k in range(1, 7)}
    # 皮肤：领取 vs 达成一致性（仅万圣）
    out["skin_get"] = sum(1 for r in rows if r["tsk"]); out["claim"] = sum(1 for r in rows if r["tcl"])
    out["claim_not_reach"] = [r["user_id"] for r in rows if r["tcl"] and not r["t800"]]
    out["reach_not_claim"] = [r["user_id"] for r in rows if r["t800"] and not r["tcl"]]
    out["skin_reasons"] = sorted({x for r in rows if r["rs"] for x in r["rs"].split(",")})
    out["sedna_rev"] = round(sum(r["srev"] for r in rows)); out["sedna_buyers"] = sum(1 for r in rows if r["srev"] > 0)
    return out

S = dict(meta=M)
for fest in ("万圣", "周年"):
    rows = g[fest]; S[fest] = {}
    key = "wpts" if fest == "万圣" else "fpts"   # 累充口径美元=积分/10（round(price×10)）；万圣按累充白名单，周年白名单=节日 SKU
    for R in ("chaoR", "daR"):
        rr = [r for r in rows if r["rlevel"] == R]
        S[fest][R] = dict(all=agg(rr, fest, key), common=agg([r for r in rr if str(r["sid"]) in COMMON], fest, key))
        if fest == "万圣":
            sb = [r for r in rr if r["srev"] > 0]; ns = [r for r in rr if r["srev"] <= 0]
            S[fest][R]["sedna_split"] = dict(sedna_buyers=agg(sb, fest, key), non_sedna=agg(ns, fest, key))
    # 全部领奖人（不分 R）
    S[fest]["claim_all_rows_note"] = "claim/skin 仅统计超R+大R 快照内玩家"
json.dump(S, open(os.path.join(D, f"summary_{tag}h.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def p(x): return f"{100*x:.1f}%"
for R, nm in (("chaoR", "超R"), ("daR", "大R")):
    for seg in ("all", "common"):
        print(f"\n### {nm} [{seg}] 窗口 {M['hours']:.1f}h")
        for fest in ("万圣", "周年"):
            a = S[fest][R][seg]
            print(f" {fest}: 人{a['n_pop']} 付费{a['n_payers']} 节日付费{a['n_fest_payers']} 付费率{p(a['fest_pay_rate_of_payers'])} "
                  f"节日ARPU${a['fest_arpu_payers']:.0f} ARPPU${a['fest_arppu']:.0f} 中位${a['fest_median_buyers']:.0f} 占比{p(a['fest_share'])} "
                  f"总ARPPU${a['total_arppu']:.0f} ≥$20:{a['reach20']} ≥$800:{a['reach800']}({p(a['reach800_rate_pop'])}) "
                  f"皮{a['skin_get']} 领{a['claim']} hist{a['hist']} fine{a['fine']} gap{a['gap_500_799']} 700-799{a['gap_700_799']} byday{a['reach_by_day']}")
    print(" 万圣达成后续花:", sorted([(x['day'], x['c800'], x['after']) for x in S['万圣'][R]['all']['after_cross']]))
    print(" 周年过$800后续花:", sorted([(x['day'], x['c800'], x['after']) for x in S['周年'][R]['all']['after_cross']]))
    a = S['万圣'][R]['all']; print(" 领奖未达成:", a['claim_not_reach'], "达成未领:", a['reach_not_claim'], "reasons", a['skin_reasons'], "塞德娜$", a['sedna_rev'], a['sedna_buyers'])
    ss = S['万圣'][R]['sedna_split']
    for k in ss: print(f"  {k}: 人{ss[k]['n_pop']} 节日ARPU${ss[k]['fest_arpu_payers']:.0f} 付费率{p(ss[k]['fest_pay_rate_of_payers'])} ≥$800 {ss[k]['reach800']} 总ARPPU${ss[k]['total_arppu']:.0f}")
