# -*- coding: utf-8 -*-
"""汇总 _cache → ground_truth.json（一个数只算一次，HTML 只读它）。"""
import json, sys, collections
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as bf
from compute import WINDOWS, HOURS, actual_hours

SLOT_EXTRA = {**{str(i): "星璃老虎机·连锁" for i in range(3791100, 3791114)},
              **{str(i): "星璃老虎机·锚点" for i in range(3791121, 3791126)}}
BFMAP = {**bf.BF_OVERRIDE, **SLOT_EXTRA}
HWMAP = dict(bf._HW_PACK_MODULE)
# 日报 BF_OVERRIDE 本来就有的老虎机 SKU（用于量化日报漏算）
# 12-01 修复前的日报 BF_OVERRIDE 老虎机 SKU（修复后日报已全登记；整期版按修复前口径量化「不修会漏多少」）
DAILY_SLOT_IDS = {"3791101", "3791102", "3791103", "3791104", "3791105", "3791106", "3791201", "3791202"}
DAILY_SLOT_IDS_NOW = {k for k, v in bf.BF_OVERRIDE.items() if v.startswith("星璃老虎机")}
# 主模块（可比的「第二抽奖/主抽奖」核心 SKU，不含通行证）
CORE = {
    "W3_老虎机": ["星璃老虎机·连锁", "星璃老虎机·锚点"],
    "W2_挖孔": ["深渊探宝(挖孔)"],
    "W1_福箱": ["黑五福箱·连锁", "黑五福箱·钥匙锚点"],
    "万圣段3_弹珠": ["阿迪娜弹弹乐·连锁", "阿迪娜弹弹乐·锚点"],
}
PASS = {"W3_老虎机": ["星璃老虎机通行证"], "W2_挖孔": ["深渊探宝通行证"], "W1_福箱": ["福箱通行证"], "万圣段3_弹珠": []}
RS = ["超R", "大R", "中R", "小R", "非R"]

def stat(users_rev, base_payers):
    rev = sum(users_rev.values()); n = len(users_rev)
    return {"rev": round(rev, 2), "buyers": n, "base_payers": base_payers,
            "payrate": round(n / base_payers, 4) if base_payers else None,
            "arpc": round(rev / base_payers, 2) if base_payers else None,
            "arppu": round(rev / n, 2) if n else None,
            "max": round(max(users_rev.values()), 2) if n else 0}

def window(name):
    rows = json.load(open(f"_cache/orders_{name}.json", encoding="utf-8"))["rows"]
    mp = HWMAP if name.startswith("万圣") else BFMAP
    rb = {}; tot = collections.defaultdict(float)
    mod_u = collections.defaultdict(lambda: collections.defaultdict(float))
    iap_u = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in rows:
        u = r["user_id"]; rb[u] = r["rb"]; tot[u] += r["rev"]
        m = mp.get(str(r["iap_id"]))
        if m: mod_u[m][u] += r["rev"]
        iap_u[str(r["iap_id"])][u] += r["rev"]
    P = len(tot)
    out = {"window": WINDOWS[name][:2], "hours": HOURS, "actual_hours": actual_hours(name), "servers": len(WINDOWS[name][3].split(",")),
           "total": stat(tot, P), "modules": {}, "by_r": {}}
    fest = collections.defaultdict(float)
    for m, d in mod_u.items():
        out["modules"][m] = stat(d, P)
        for u, v in d.items(): fest[u] += v
    out["festival"] = stat(fest, P)
    core = collections.defaultdict(float); ps = collections.defaultdict(float)
    for m in CORE[name]:
        for u, v in mod_u.get(m, {}).items(): core[u] += v
    for m in PASS[name]:
        for u, v in mod_u.get(m, {}).items(): ps[u] += v
    out["core"] = stat(core, P); out["pass"] = stat(ps, P)
    for g in RS:
        us = [u for u in tot if rb[u] == g]; Pg = len(us)
        out["by_r"][g] = {"payers": Pg, "total_rev": round(sum(tot[u] for u in us), 2),
                          "fest": stat({u: fest[u] for u in us if u in fest}, Pg),
                          "core": stat({u: core[u] for u in us if u in core}, Pg)}
    # 头部：窗口总花费 Top N 里多少人买了本期主模块（各窗口同口径）
    top = sorted(tot, key=lambda u: -tot[u])
    out["top_spenders"] = {}
    for N in (10, 20, 50, 100):
        t = top[:N]
        out["top_spenders"][f"top{N}"] = {"spend": round(sum(tot[u] for u in t), 2),
            "core_buyers": sum(1 for u in t if u in core), "core_rev": round(sum(core.get(u, 0) for u in t), 2),
            "fest_rev": round(sum(fest.get(u, 0) for u in t), 2)}
    if name == "W3_老虎机":
        out["slot_iap"] = {i: stat(iap_u[i], P) for i in sorted(iap_u) if i.startswith("3791")}
        miss = collections.defaultdict(float); hit = collections.defaultdict(float)
        for i, d in iap_u.items():
            if i.startswith("3791"):
                for u, v in d.items():
                    (hit if i in DAILY_SLOT_IDS else miss)[u] += v
        out["daily_report_counted"] = stat(hit, P); out["daily_report_missed"] = stat(miss, P)
        out["daily_report_fixed_now"] = all(str(i) in DAILY_SLOT_IDS_NOW for i in list(range(3791121, 3791126)) + [3791111])
        out["top_users_detail"] = [{"rank": i + 1, "rb": rb[u], "spend": round(tot[u], 2), "fest": round(fest.get(u, 0), 2),
                                    "slot": round(core.get(u, 0), 2), "slot_pass": round(ps.get(u, 0), 2)} for i, u in enumerate(top[:30])]

    if name == "W3_老虎机":
        # 同期零和：W3 各节日模块 × R 级（收入/买家），以及老虎机买家与其它模块的重叠
        mr = {}
        for m, d in mod_u.items():
            mr[m] = {g: {"rev": round(sum(v for u, v in d.items() if rb[u] == g), 2),
                         "buyers": sum(1 for u in d if rb[u] == g)} for g in RS}
        out["module_by_r"] = mr
        slot_buyers = set(core)
        out["overlap"] = {m: {"buyers": len(d), "also_slot": len(slot_buyers & set(d)),
                              "rev_from_slot_buyers": round(sum(v for u, v in d.items() if u in slot_buyers), 2)}
                          for m, d in mod_u.items() if not m.startswith("星璃老虎机")}
        nonslot_fest = {u: fest[u] for u in fest if u not in slot_buyers}
        out["fest_spend_slot_buyers_vs_not"] = {
            "slot_buyers": {"n": len(slot_buyers), "fest_per_user": round(sum(fest[u] for u in slot_buyers) / max(1, len(slot_buyers)), 2),
                            "nonslot_fest_per_user": round(sum(fest[u] - core[u] - ps.get(u, 0) for u in slot_buyers) / max(1, len(slot_buyers)), 2)},
            "fest_buyers_without_slot": {"n": len(nonslot_fest), "fest_per_user": round(sum(nonslot_fest.values()) / max(1, len(nonslot_fest)), 2)}}
        hr = json.load(open("_cache/slot_by_hour.json", encoding="utf-8"))["rows"]
        out["slot_hourly"] = hr
        # 逐活动日（北京 08:00 切日）；整期版看最后一天冲榜占比
        bd = json.load(open("_cache/slot_by_day.json", encoding="utf-8"))["rows"]
        out["slot_by_day"] = bd
        sd = round(sum(r["rev"] for r in bd), 2)
        out["slot_by_day_sum"] = sd
        out["slot_by_day_matches_core"] = abs(sd - out["core"]["rev"]) < 0.05
        out["slot_last_day"] = {"d": bd[-1]["d"], "rev": bd[-1]["rev"], "buyers": bd[-1]["u"], "share": round(bd[-1]["rev"] / sd, 4)}
        out["slot_first33h_rev"] = round(sum(r["rev"] for r in hr if r["h"] < "2026-12-01 17"), 2)
    return out

def funnel():
    """触达漏斗 + 币流水 + 外显拥有（资产侧，W3 窗口 82 服）。"""
    C = lambda n: json.load(open(f"_cache/{n}.json", encoding="utf-8"))["rows"]
    od = C("orders_W3_老虎机")
    core_ids = set(SLOT_EXTRA)
    payers = {r["user_id"]: r["rb"] for r in od}
    buyers = {r["user_id"] for r in od if str(r["iap_id"]) in core_ids}
    sp = {r["user_id"]: r["n"] for r in C("coin_spend_user")}
    B = [(1, 10), (11, 25), (26, 50), (51, 125), (126, 250), (251, 500), (501, 1000), (1001, 2000), (2001, 2999), (3000, 4999), (5000, 10**9)]
    buckets = []
    for a, b in B:
        us = [u for u, n in sp.items() if a <= n <= b]
        buckets.append({"lo": a, "hi": b, "users": len(us), "payers": sum(1 for u in us if u in payers),
                        "slot_buyers": sum(1 for u in us if u in buyers)})
    byr = {g: {"payers": sum(1 for u in payers if payers[u] == g),
               "spun": sum(1 for u in payers if payers[u] == g and u in sp),
               "bought": sum(1 for u in payers if payers[u] == g and u in buyers)} for g in RS}
    flow = C("coin_flow")
    gain = {r["reason_id"]: {"users": r["u"], "coins": r["n"]} for r in flow if r["change_type"] == "1"}
    spend = sum(r["n"] for r in flow if r["change_type"] == "2" and r["reason_id"] == "slot_machine")
    recycled = sum(r["n"] for r in flow if r["change_type"] == "2" and r["reason_id"] != "slot_machine")
    paid = gain.get("buy_gift", {}).get("coins", 0)
    tot_gain = sum(v["coins"] for v in gain.values())
    H = {r["user_id"] for r in C("xingli_hero_owners")}
    hero = len(H); hero_payers = len(H & set(payers))
    hero_split = {"with_hero": {"payers": hero_payers, "bought": len(H & buyers)},
                  "without_hero": {"payers": len(payers) - hero_payers, "bought": len(buyers - H)}}
    # 跨服榜：进榜积分 = 消耗币数（×倍率），用窗口内 slot_machine 消耗当代理；至尊皮 5304411 = 榜前 20（结束后邮件发）
    sc = sorted(sp.values(), reverse=True)
    sup = {r["user_id"] for r in C("supreme_skin_users")}
    top20 = set(sorted(sp, key=lambda u: -sp[u])[:20])
    rank = {"eligible_2500": sum(1 for v in sc if v >= 2500), "ge3000": sum(1 for v in sc if v >= 3000), "ge5000": sum(1 for v in sc if v >= 5000),
            "score_top1": sc[0] if sc else 0, "score_20th": sc[19] if len(sc) >= 20 else None, "score_100th": sc[99] if len(sc) >= 100 else None,
            "supreme_skin_users": len(sup), "supreme_in_spend_top20": len(sup & top20),
            "supreme_bought_slot": len(sup & buyers), "supreme_payers": len(sup & set(payers)),
            "supreme_by_r": {g: sum(1 for u in sup if payers.get(u) == g) for g in RS},
            "supreme_slot_rev": None,
            "skin_after_end": C("skin_after_end")}
    return {"rank": rank, "active_users": C("active_users")[0]["u"], "spinners": len(sp), "payers": len(payers),
            "payers_spun": sum(1 for u in payers if u in sp), "slot_buyers": len(buyers),
            "rank_event_users": C("actv_rank_users")[0]["u"],
            "spend_buckets": buckets, "by_r": byr, "coin_gain_by_reason": gain, "coin_spent": spend, "coin_recycled_at_close": recycled,
            "coin_gain_total": tot_gain, "coin_paid_buy_gift": paid,
            "coin_free_share": round(1 - paid / tot_gain, 4) if tot_gain else None,
            "skin_before_window": C("skin_before"), "skin_in_window": C("skin_in_window"),
            "xingli_hero_owners_82": hero, "xingli_hero_owners_among_payers": hero_payers, "hero_split": hero_split}

def reach_compare(f):
    C = lambda n: json.load(open(f"_cache/{n}.json", encoding="utf-8"))["rows"]
    out = {"W3_老虎机": {"active": f["active_users"], "players": f["spinners"], "item": "老虎机币 3791001",
                         "free_share": f["coin_free_share"]}}
    for k, it in {"W1_福箱": "钥匙 1242", "万圣段3_弹珠": "弹珠 1214", "W2_挖孔": "铲 8501001"}.items():
        rows = C(f"use_{k}")
        use = max(r["u"] for r in rows if r["change_type"] == "2")
        gain = sum(r["n"] for r in rows if r["change_type"] == "1")
        paid = sum(r["n"] for r in rows if r["change_type"] == "1" and r["reason_id"] == "buy_gift")
        out[k] = {"active": C(f"active_{k}")[0]["u"], "players": use, "item": it,
                  "free_share": round(1 - paid / gain, 4) if gain else None}
    for v in out.values(): v["reach"] = round(v["players"] / v["active"], 4)
    srv = C("by_server_reach")
    out["W3_by_server"] = {"servers": len(srv), "servers_zero_spin": sum(1 for r in srv if r["spin"] == 0),
                           "min_reach": round(min(r["spin"] / max(1, r["active"]) for r in srv), 3),
                           "max_reach": round(max(r["spin"] / max(1, r["active"]) for r in srv), 3),
                           "got_coin_users": sum(r["got"] for r in srv)}
    return out

if __name__ == "__main__":
    gt = {"hours": HOURS, "windows": {k: window(k) for k in WINDOWS}}
    gt["funnel"] = funnel()
    gt["reach"] = reach_compare(gt["funnel"])
    gt["config"] = json.load(open("_cache/config_facts.json", encoding="utf-8"))
    pb = json.load(open("_cache/pinball_full_by_day.json", encoding="utf-8"))["rows"]
    gt["pinball_full_by_day"] = pb
    pbs = round(sum(r["rev"] for r in pb), 2)
    gt["pinball_last_day"] = {"d": pb[-1]["d"], "rev": pb[-1]["rev"], "sum": pbs, "share": round(pb[-1]["rev"] / pbs, 4),
                              "matches_core": abs(pbs - gt["windows"]["万圣段3_弹珠"]["core"]["rev"]) < 0.05}
    # 至尊皮获得者在老虎机核心 SKU 上的花费
    sup = {r["user_id"] for r in json.load(open("_cache/supreme_skin_users.json", encoding="utf-8"))["rows"]}
    rows = json.load(open("_cache/orders_W3_老虎机.json", encoding="utf-8"))["rows"]
    sr = round(sum(r["rev"] for r in rows if r["user_id"] in sup and str(r["iap_id"]) in SLOT_EXTRA), 2)
    gt["funnel"]["rank"]["supreme_slot_rev"] = sr
    gt["funnel"]["rank"]["supreme_slot_rev_share"] = round(sr / gt["windows"]["W3_老虎机"]["core"]["rev"], 4)
    # 期中版（33h，12-01）关键值，供整期版「期中值」列对照（原样取自 ground_truth_期中版_20261201.json）
    M = json.load(open("ground_truth_期中版_20261201.json", encoding="utf-8"))
    gt["midterm"] = {"hours": M["hours"], "data_cutoff": "2026-12-01 17:00",
        "windows": {k: {"core": M["windows"][k]["core"], "superR_core": M["windows"][k]["by_r"]["超R"]["core"],
                        "festival_arpc": M["windows"][k]["festival"]["arpc"]} for k in M["windows"]},
        "reach": {k: M["reach"][k]["reach"] for k in ("W3_老虎机", "W1_福箱", "万圣段3_弹珠", "W2_挖孔")},
        "payers_spun": M["funnel"]["payers_spun"], "slot_buyers": M["funnel"]["slot_buyers"],
        "payers_spun_bought_rate": M["derived"]["payers_spun_bought_rate"],
        "daily_missed": M["windows"]["W3_老虎机"]["daily_report_missed"]["rev"],
        "daily_missed_share": M["derived"]["daily_missed_share"],
        "xinwu_equiv_per_usd_slot": M["config"]["xinwu_equiv_per_usd_slot"], "xinwu_per_usd_3735": M["config"]["xinwu_per_usd_3735"]}
    # 截断自检：任何缓存行数恰好等于常见 limit 视为截断
    import glob, os
    trunc = [os.path.basename(f) for f in glob.glob("_cache/*.json") if isinstance(json.load(open(f, encoding="utf-8")), dict)
             and isinstance(json.load(open(f, encoding="utf-8")).get("rows"), list)
             and len(json.load(open(f, encoding="utf-8"))["rows"]) in (100, 500, 1000, 2000, 4000, 5000, 10000, 20000, 50000, 100000)]
    gt["truncation_suspects"] = trunc
    print("truncation suspects:", trunc)
    json.dump(gt, open("ground_truth.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, w in gt["windows"].items():
        print("==", k, "payers", w["total"]["buyers"], "totrev", w["total"]["rev"], "fest", w["festival"]["rev"], w["festival"]["buyers"])
        print("  core", w["core"]); print("  pass", w["pass"])
        for g, d in w["by_r"].items(): print("   ", g, d["payers"], "core", d["core"]["rev"], d["core"]["buyers"], d["core"]["payrate"], "fest", d["fest"]["rev"])
        print("  modules:", sorted(((m, s["rev"], s["buyers"]) for m, s in w["modules"].items()), key=lambda x: -x[1]))
    w = gt["windows"]["W3_老虎机"]
    for i, s in w["slot_iap"].items(): print(i, s["rev"], s["buyers"])
    print("daily counted", w["daily_report_counted"]); print("missed", w["daily_report_missed"])
    [print(k, v["top_spenders"]) for k, v in gt["windows"].items()]; 
    for x in w["top_users_detail"][:30]: print(x)
