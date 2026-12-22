# -*- coding: utf-8 -*-
"""q2d_raw.json → q2d_agg.json（全部计算在这里只做一次）。"""
import sys, io, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "q2d_raw.json"), encoding="utf-8"))
RL_NAME = {"chaoR": "超R", "daR": "大R", "zhongR": "中R", "xiaoR": "小R", "none": "未分级"}
TIERS = ["超R", "大R", "中R", "小R", "未分级"]
common = set.intersection(*[set(v["srv"].split(",")) for v in raw.values()])

def calc(p, srv_keep=None):
    users = [u for u in p["users"] if srv_keep is None or str(u["sid"]) in srv_keep]
    cons = [c for c in p["cons"] if srv_keep is None or str(c["sid"]) in srv_keep]
    for u in users:
        for k in ("total", "chain", "anchor", "daily", "bp"): u[k] = float(u[k] or 0)
        u["core"] = u["chain"] + u["anchor"]; u["line"] = u["core"] + u["daily"] + u["bp"]
    payers = len(users); rev_all = sum(u["total"] for u in users)
    cu = {}
    for c in cons: cu[c["user_id"]] = cu.get(c["user_id"], 0) + int(float(c["c"] or 0))
    spend = {u["user_id"]: u for u in users}
    def line(key):
        b = [u for u in users if u[key] > 0]; r = sum(u[key] for u in b)
        return dict(rev=round(r, 2), buyers=len(b), payrate=round(len(b) / payers, 4) if payers else 0,
                    arpu=round(r / payers, 2) if payers else 0, arppu=round(r / len(b), 2) if b else 0,
                    max=round(max([u[key] for u in b] or [0]), 2), share=round(r / rev_all, 4) if rev_all else 0)
    res = dict(n_srv=None, payers=payers, rev_all=round(rev_all, 2),
               core=line("core"), line=line("line"), chain=line("chain"), anchor=line("anchor"), daily=line("daily"), bp=line("bp"),
               participants=len(cu), units=sum(cu.values()),
               units_pp=round(sum(cu.values()) / len(cu), 1) if cu else 0,
               free_participants=sum(1 for k in cu if spend.get(k, {}).get("line", 0) == 0),
               paid_participants=sum(1 for k in cu if spend.get(k, {}).get("line", 0) > 0))
    # 线内花费分布（line 口径）
    bands = [(0.01, 20), (20, 100), (100, 500), (500, 1e9)]
    res["bands"] = [dict(band=f"${lo:g}-{hi:g}" if hi < 1e9 else f"${lo:g}+", n=sum(1 for u in users if lo <= u["line"] < hi),
                         rev=round(sum(u["line"] for u in users if lo <= u["line"] < hi), 2)) for lo, hi in [(0, 20), (20, 100), (100, 500), (500, 1e9)]]
    res["bands"][0]["n"] = sum(1 for u in users if 0 < u["line"] < 20)
    res["bands"][0]["rev"] = round(sum(u["line"] for u in users if 0 < u["line"] < 20), 2)
    res["bands"][0]["band"] = "$0-20"
    # 消耗分布
    cb = [(1, 10), (10, 50), (50, 200), (200, 1000), (1000, 10**9)]
    res["unit_bands"] = [dict(band=f"{lo}-{hi-1}" if hi < 10**9 else f"{lo}+", n=sum(1 for v in cu.values() if lo <= v < hi)) for lo, hi in cb]
    # R 级
    rl = p["rlevel"]
    if srv_keep is None:
        act_rl = {RL_NAME.get(r["rl"], r["rl"]): int(r["n"]) for r in p["active_rl"]}
        tiers = []
        for t in TIERS:
            tu = [u for u in users if RL_NAME.get(rl.get(u["user_id"], "none"), "未分级") == t]
            tc = [k for k in cu if RL_NAME.get(rl.get(k, "none"), "未分级") == t]
            tb = [u for u in tu if u["line"] > 0]; tr = sum(u["line"] for u in tb)
            cb_ = [u for u in tu if u["core"] > 0]; cr = sum(u["core"] for u in cb_)
            tiers.append(dict(tier=t, active=act_rl.get(t, 0), participants=len(tc),
                              part_rate=round(len(tc) / act_rl[t], 4) if act_rl.get(t) else None,
                              units_pp=round(sum(cu[k] for k in tc) / len(tc), 1) if tc else 0,
                              payers=len(tu), buyers=len(tb), payrate=round(len(tb) / len(tu), 4) if tu else 0,
                              rev=round(tr, 2), arpu=round(tr / len(tu), 2) if tu else 0, arppu=round(tr / len(tb), 2) if tb else 0,
                              core_buyers=len(cb_), core_payrate=round(len(cb_) / len(tu), 4) if tu else 0, core_rev=round(cr, 2),
                              core_arpu=round(cr / len(tu), 2) if tu else 0, core_arppu=round(cr / len(cb_), 2) if cb_ else 0,
                              rev_all=round(sum(u["total"] for u in tu), 2),
                              share=round(tr / sum(u["total"] for u in tu), 4) if tu and sum(u["total"] for u in tu) else 0))
        res["tiers"] = tiers
    return res

out = {"common_srv": sorted(common, key=int)}
for name, p in raw.items():
    r = calc(p); r["n_srv"] = p["n_srv"]; r["win"] = p["win"]; r["snap"] = p["snap"]; r["items"] = p["items"]
    r["active"] = int(p["active"][0]["n"]); r["part_rate"] = round(r["participants"] / r["active"], 4)
    r["core_per_srv_day"] = round(r["core"]["rev"] / p["n_srv"] / 2, 2); r["line_per_srv_day"] = round(r["line"]["rev"] / p["n_srv"] / 2, 2)
    r["sku"] = p["sku"]
    rc = calc(p, set(common)); r["common"] = dict(n_srv=len(common), payers=rc["payers"], core=rc["core"], line=rc["line"],
                                                  participants=rc["participants"])
    out[name] = r
json.dump(out, open(os.path.join(HERE, "q2d_agg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n, r in out.items():
    if n == "common_srv": print("共同服", len(r)); continue
    print(f"\n== {n} {r['win']} {r['n_srv']}服 活跃{r['active']} 付费{r['payers']} 全游戏${r['rev_all']}")
    for k in ("core", "line", "chain", "anchor", "daily", "bp"): print(" ", k, r[k])
    print("  参与", r["participants"], r["part_rate"], "人均消耗", r["units_pp"], "免费参与", r["free_participants"], "付费参与", r["paid_participants"])
    print("  bands", r["bands"]); print("  units", r["unit_bands"])
    for t in r["tiers"]: print("  ", t["tier"], "付费", t["payers"], "核心买家", t["core_buyers"], t["core_payrate"], "核心$", t["core_rev"], "ARPU", t["core_arpu"], "ARPPU", t["core_arppu"])
    print("  共同服", r["common"])
