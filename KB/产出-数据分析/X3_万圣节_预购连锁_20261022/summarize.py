# -*- coding: utf-8 -*-
"""读 gt_<tag>.json → summary_<tag>.json（一个数只在这里算一次；HTML 只读 summary）。
用法：python summarize.py now
"""
import sys, json, os, statistics as st, datetime as dt
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1] if len(sys.argv) > 1 else "now"
g = json.load(open(os.path.join(D, f"gt_{tag}.json"), encoding="utf-8"))
M, rows = g["meta"], g["rows"]
for r in rows:
    for k in ("rev", "frev", "pre_rev", "fcrev", "furev", "n_pre", "rev0", "frev0", "fcrev0", "furev0"):
        r[k] = float(r[k] or 0)
RL = [("chaoR", "超R"), ("daR", "大R"), ("zhongR", "中R"), ("xiaoR", "小R"), ("none", "快照外")]
ts = lambda s: dt.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S") if s else None
L, E, FL = ts(M["L"]), ts(M["E"]), ts(M["fest_L"])
H_W = (E - L).total_seconds() / 3600; H_0 = (L - FL).total_seconds() / 3600
P2 = dict(pay_rate=0.020, arppu=167.7)
med = lambda xs: st.median(xs) if xs else None

def block(rr):
    pay = [r for r in rr if r["rev"] > 0]
    b = [r for r in pay if r["n_pre"] > 0]
    fp = [r for r in pay if r["frev"] > 0]
    pre = sum(r["pre_rev"] for r in pay)
    return dict(payers=len(pay), fest_payers=len(fp), buyers=len(b), rev=round(pre, 2),
                buy_rate=len(b) / len(pay) if pay else None,
                buy_rate_of_fest_payers=len(b) / len(fp) if fp else None,
                arpu=pre / len(pay) if pay else None, arppu=pre / len(b) if b else None,
                repeat=sum(r["n_pre"] for r in b) / len(b) if b else None,
                fest_rev=round(sum(r["frev"] for r in pay), 2),
                pre_share_of_fest=pre / sum(r["frev"] for r in pay) if fp else None)

S = dict(meta=M, H_window=round(H_W, 2), H_pre=round(H_0, 2), p2=P2, by_r={}, buyers=[], notes=[])
for k, nm in RL + [("all", "合计")]:
    rr = rows if k == "all" else [r for r in rows if r["rlevel"] == k]
    S["by_r"][nm] = block(rr)
# 未计入：不在 R 快照的买家（新付费）已单列「快照外」，不丢
buyers = [r for r in rows if r["n_pre"] > 0]
name = dict(RL)
for r in sorted(buyers, key=lambda r: r["t_buy"]):
    other_fest = r["frev"] - r["pre_rev"]
    S["buyers"].append(dict(user=r["user_id"], sid=r["sid"], r=name[r["rlevel"]], t_buy=r["t_buy"][:16],
                            total_w=round(r["rev"], 2), fest_w=round(r["frev"], 2), fest_excl_pre=round(other_fest, 2),
                            fubox_w=round(r["furev"], 2), fubox_chain_w=round(r["fcrev"], 2), fest_pre_window=round(r["frev0"], 2),
                            fubox_pre_window=round(r["furev0"], 2), total_pre_window=round(r["rev0"], 2),
                            d3=r["t_d3"][:16] if r["t_d3"] else None, skin=bool(r["t_skin"]), skin_reasons=r["skin_reasons"],
                            last_login=r["last_login"][:16] if r["last_login"] else None))
B = S["buyers"]
# 2. 收鲸口：构成 / 节日花费分布 / 只买预购 vs 同时买福箱
S["composition"] = {nm: sum(1 for b in B if b["r"] == nm) for _, nm in RL}
bk = [(0, 100, "只预购 $99.99"), (100.01, 199.99, "$100-199"), (200, 499.99, "$200-499"), (500, 999.99, "$500-999"), (1000, 1e9, "$1000+")]
S["fest_spend_dist"] = {lab: sum(1 for b in B if lo <= b["fest_w"] <= hi) for lo, hi, lab in bk}
S["fest_spend_median"] = med([b["fest_w"] for b in B]); S["total_spend_median"] = med([b["total_w"] for b in B])
S["only_preorder_in_fest"] = sum(1 for b in B if b["fest_excl_pre"] <= 0)
S["also_fubox"] = sum(1 for b in B if b["fubox_w"] > 0)
S["also_fubox_chain"] = sum(1 for b in B if b["fubox_chain_w"] > 0)
S["also_other_fest_not_fubox"] = sum(1 for b in B if b["fest_excl_pre"] > 0 and b["fubox_w"] <= 0)
S["pre_share_of_buyer_fest"] = sum(99.99 for _ in B) / max(sum(b["fest_w"] for b in B), 1)
# 新增 vs 分流（方向，未验证）：同 R 级、两段窗都在场（预购前窗也付过费）的人，节日（除预购）每小时花费 前窗→预购窗
def rate(rr, key0, key1):
    a = sum(r[key0] for r in rr) / H_0; b = sum(r[key1] for r in rr) / H_W
    up = sum(1 for r in rr if r[key1] / H_W > r[key0] / H_0); down = sum(1 for r in rr if r[key1] / H_W < r[key0] / H_0)
    return dict(n=len(rr), pre_per_h=round(a, 2), win_per_h=round(b, 2), ratio=(b / a) if a else None, n_up=up, n_down=down)
S["shift"] = {}
# 人群 = 两段窗都付过费（rev0>0 且 rev>0），买家/非买家同一筛选条件，避免「买家必在窗内付费」的选择偏差
for k, nm in RL[:4] + [("all", "合计")]:
    rr = [r for r in rows if (k == "all" or r["rlevel"] == k) and r["rev0"] > 0 and r["rev"] > 0]
    for r in rr: r["frev_x"] = r["frev"] - r["pre_rev"]
    by = [r for r in rr if r["n_pre"] > 0]; nb = [r for r in rr if r["n_pre"] == 0]
    S["shift"][nm] = dict(buyers=dict(fest_excl_pre=rate(by, "frev0", "frev_x"), fubox=rate(by, "furev0", "furev"), total=rate(by, "rev0", "rev")),
                          nonbuyers=dict(fest_excl_pre=rate(nb, "frev0", "frev_x"), fubox=rate(nb, "furev0", "furev"), total=rate(nb, "rev0", "rev")))
# 同窗对照：同 R 级窗口付费人里，没买预购的人「节日除预购」人均 vs 买家
S["same_window"] = {}
for k, nm in RL[:4]:
    pay = [r for r in rows if r["rlevel"] == k and r["rev"] > 0]
    by = [r for r in pay if r["n_pre"] > 0]; nb = [r for r in pay if r["n_pre"] == 0]
    f = lambda xs, key: (sum(r[key] for r in xs) / len(xs)) if xs else None
    S["same_window"][nm] = dict(n_b=len(by), n_nb=len(nb),
                                b_fest_excl_pre=f([dict(x=r["frev"] - r["pre_rev"]) for r in by], "x"),
                                nb_fest=f(nb, "frev"), b_fubox=f(by, "furev"), nb_fubox=f(nb, "furev"),
                                b_total=f(by, "rev"), nb_total=f(nb, "rev"))
# 3. 免费档 D3 领取
unl = ts(M["free_unlock"]["19403"] + ":00")
d3 = [b for b in B if b["d3"]]
no = [b for b in B if not b["d3"]]
S["d3"] = dict(unlock=M["free_unlock"]["19403"], hours_since_unlock=round((E - unl).total_seconds() / 3600, 2),
               claimed=len(d3), buyers=len(B), rate=len(d3) / len(B) if B else None,
               minutes_to_claim_median=med([(ts(b["d3"] + ":00") - unl).total_seconds() / 60 for b in d3]),
               not_claimed=[dict(user=b["user"], r=b["r"], last_login=b["last_login"],
                                 logged_after_unlock=bool(b["last_login"] and ts(b["last_login"] + ":00") >= unl)) for b in no])
S["claims_all"] = g["claims_all"]
# 4. 部署异常
S["anomaly"] = dict(skin_delivered=sum(1 for b in B if b["skin"]), buyers=len(B),
                    skin_other_channels=sorted({x for b in B if b["skin_reasons"] for x in b["skin_reasons"].split(",")}),
                    buyer_servers={}, repeat_buy=[b["user"] for b in B if False])
for b in B: S["anomaly"]["buyer_servers"][b["sid"]] = S["anomaly"]["buyer_servers"].get(b["sid"], 0) + 1
S["anomaly"]["multi_buy"] = [r["user_id"] for r in buyers if r["n_pre"] > 1]
json.dump(S, open(os.path.join(D, f"summary_{tag}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

pc = lambda x: "-" if x is None else f"{100*x:.1f}%"
mo = lambda x: "-" if x is None else f"${x:,.1f}"
print(f"窗口 {M['L']} → {M['E']}（{H_W:.1f}h），{M['n_servers']} 服；前窗 {H_0:.1f}h")
for nm, a in S["by_r"].items():
    print(f"{nm}: 付费{a['payers']} 节日付费{a['fest_payers']} 买家{a['buyers']} 购买率{pc(a['buy_rate'])} (÷节日付费{pc(a['buy_rate_of_fest_payers'])}) "
          f"收入${a['rev']:,.2f} ARPU{mo(a['arpu'])} ARPPU{mo(a['arppu'])} 复购{a['repeat']} 占节日流水{pc(a['pre_share_of_fest'])}")
print("构成", S["composition"], "节日花费分布", S["fest_spend_dist"], "中位", S["fest_spend_median"], S["total_spend_median"])
print("只买预购", S["only_preorder_in_fest"], "同买福箱", S["also_fubox"], "福箱连锁", S["also_fubox_chain"], "其他节日非福箱", S["also_other_fest_not_fubox"], "预购占买家节日", pc(S["pre_share_of_buyer_fest"]))
for nm, x in S["shift"].items(): print("shift", nm, json.dumps(x, ensure_ascii=False))
for nm, x in S["same_window"].items(): print("same", nm, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in x.items()})
print("D3", json.dumps(S["d3"], ensure_ascii=False))
print("anomaly", json.dumps(S["anomaly"], ensure_ascii=False)); print("claims_all", g["claims_all"])
for b in B: print(b)
