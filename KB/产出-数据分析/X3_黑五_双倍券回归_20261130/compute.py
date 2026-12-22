# -*- coding: utf-8 -*-
"""只读 data/<tag>_*.json + config_snapshot.json → ground_truth_<tag>.json（一个数只算一次，HTML 只读它）。
复跑：python compute.py --tag stage | full
"""
import argparse, json, csv, sys, statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent
GPU = 500.0  # ★唯一换算常量：1 USD = 500 钻（充值口径，reference_x3_roi_valuation §一）
# 钻石锚：KB/方法论/tools/x3_pack_rate_compare.py UNIT（纯直购包反推）；无锚=None→「未计入」
ANCHOR = {"57005": (7, "UNIT 速效治疗药水"), "11004": (800, "UNIT 1h加速"),
          "11002": (800 / 12, "按1h锚折时长·未验证"), "11001": (800 / 60, "按1h锚折时长·未验证"),
          "52003": (1000, "UNIT 万能传奇信物(memory三值并存,取UNIT)"), "1008": (0.01, "UNIT 冒险阅历"),
          "7001": (1000, "UNIT 英雄美酒"), "7002": (1000, "UNIT 异国美酒"), "55100": (50, "UNIT 高级木板"),
          "55101": (125, "UNIT 神秘金属"), "1142": (0.03, "UNIT 驯养经验(策划参考价)"),
          "1015": (0.03, "numerical-manual 道具表 硬木板"), "5003": (None, "无锚")}
POTION_PACKS = {"3740017", "3740018", "3740019"}  # 地牢药水：纯道具直购包无单品锚 → 多发一份≈原包标价(纯直购包反推口径)
RL = {"chaoR": "超R", "daR": "大R", "zhongR": "中R", "xiaoR": "小R", "none": "无分级(非R/新)"}
RL_ORDER = ["chaoR", "daR", "zhongR", "xiaoR", "none"]


def load(tag, n):
    return json.loads((ROOT / "data" / f"{tag}_{n}.json").read_text(encoding="utf-8"))["data"]


def r2(x):
    return round(x, 2)


def main(tag):
    P = json.loads((ROOT / "data" / f"{tag}_params.json").read_text(encoding="utf-8"))
    cfg = json.loads((ROOT / "config_snapshot.json").read_text(encoding="utf-8"))["master@开场前"]
    S, E, PS = (datetime.strptime(P[k], "%Y-%m-%d %H:%M:%S") for k in ("S", "E", "PS"))
    win_days = (E - S).total_seconds() / 86400
    servers = load(tag, "servers")
    users = load(tag, "user")
    sku = load(tag, "sku")
    daily = load(tag, "daily")
    dau = {r["day"]: r["dau"] for r in load(tag, "dau")}
    assets = load(tag, "coupon_assets")
    disc = load(tag, "discount_daily")
    overlap = load(tag, "discount_overlap")
    recon = load(tag, "recon")[0]
    gt = {"tag": tag, "params": P, "win_days": r2(win_days), "servers": len(servers),
          "config_commit": cfg["commit"], "gpu": GPU}

    # ---------- 1. 领券 / 用券 / 收入总览 ----------
    claim = [u for u in users if u["got"] > 0]
    payw = [u for u in users if u["pay_w"] > 0]
    payp = [u for u in users if u["pay_p"] > 0]
    buyers = [u for u in users if u["cp_n"] > 0]
    got = sum(u["got"] for u in users); used = sum(u["used"] for u in users)
    cp_usd = sum(u["cp_usd"] for u in users); cp_n = sum(u["cp_n"] for u in users)
    hold = [u for u in claim if u["got"] - u["used"] > 0]
    buyers_claimed = [u for u in buyers if u["got"] > 0]
    gt["overview"] = {
        "claimers": len(claim), "coupons_issued": got, "coupons_used": used, "use_rate": r2(used / got * 100),
        "buyers": len(buyers), "buyer_rate_of_claimers": r2(len(buyers) / len(claim) * 100),
        "orders": cp_n, "revenue": r2(cp_usd), "window_payers": len(payw),
        "payrate_among_payers": r2(len(buyers) / len(payw) * 100), "arpu_payers": r2(cp_usd / len(payw)),
        "arppu": r2(cp_usd / len(buyers)), "repeat_rate": r2(sum(1 for u in buyers if u["cp_n"] > 1) / len(buyers) * 100),
        "avg_orders_per_buyer": r2(cp_n / len(buyers)), "max_user_usd": r2(max(u["cp_usd"] for u in buyers)),
        "max_user_orders": max(u["cp_n"] for u in buyers),
        "unused_coupons": got - used, "holders_unused": len(hold),
        "claimers_distribution": {k: sum(1 for u in claim if min(u["got"], 7) == k) for k in range(1, 8)},
        "buyers_without_claim_in_window": len(buyers) - len(buyers_claimed),
        "recon": recon,
    }
    # 领券张数分布 → 任务完成推断：≤3 张多为登录档；>3 张必含累充档（登录最多 3 张）
    gt["overview"]["claimers_ge4"] = sum(1 for u in claim if u["got"] >= 4)
    gt["overview"]["claimers_6"] = sum(1 for u in claim if u["got"] >= 6)

    # ---------- 2. 增量：19 族(原包+券包) 窗内 vs 开场前等长窗（同 82 服） ----------
    agg = defaultdict(lambda: {"n": 0, "usd": 0.0})
    for r in sku:
        agg[(r["win"], r["iap_id"])]["n"] += r["n"]; agg[(r["win"], r["iap_id"])]["usd"] += r["usd"]
    pairs = []
    for p in cfg["coupon_packs"]:
        c, o = p["coupon_pack"], p["original"]
        pairs.append({"coupon": c, "orig": o, "name": p["new"]["name"] or p["orig"]["name"], "usd_price": p["new"]["usd"],
                      "family": p["family"], "category": p["category"],
                      "cp_n": agg[("win", c)]["n"], "cp_usd": r2(agg[("win", c)]["usd"]),
                      "or_w_n": agg[("win", o)]["n"], "or_w_usd": r2(agg[("win", o)]["usd"]),
                      "or_p_n": agg[("pre", o)]["n"], "or_p_usd": r2(agg[("pre", o)]["usd"]),
                      "or_28_usd": r2(agg[("pre", o)]["usd"] + agg[("pre28only", o)]["usd"]),
                      "extra_items": p["extra_items"], "orig_buy_count": p["orig"]["buy_count"],
                      "orig_cycle": p["orig"]["time_cycle"]})
    fam_w = sum(x["cp_usd"] + x["or_w_usd"] for x in pairs)
    fam_p = sum(x["or_p_usd"] for x in pairs)
    or_w = sum(x["or_w_usd"] for x in pairs); or_28 = sum(x["or_28_usd"] for x in pairs)
    pre28_days = 28.0
    # 口径 A：付费玩家 ARPU 法（同窗付费人数做分母）
    arpu_w = fam_w / len(payw); arpu_p = fam_p / len(payp)
    inc_A = (arpu_w - arpu_p) * len(payw)
    # 口径 B：按 DAU 归一的日均（28 天基线，稳健性）
    days_w = [d for d in dau if P["S"][:10] <= d < P["E"][:10]]
    d28 = sorted(d for d in dau if d < P["S"][:10])[-28:]
    dau_w = statistics.mean(dau[d] for d in days_w); dau_28 = statistics.mean(dau[d] for d in d28)
    fam_per_dau_28 = (or_28 / pre28_days) / dau_28
    inc_B = (fam_w / win_days - fam_per_dau_28 * dau_w) * win_days
    gt["increment"] = {
        "family_window": r2(fam_w), "family_pre_equal": r2(fam_p), "coupon_window": r2(cp_usd), "orig_window": r2(or_w),
        "orig_pre_equal": r2(fam_p), "orig_pre28": r2(or_28), "orig_drop_vs_pre_pct": r2((or_w / fam_p - 1) * 100),
        "payers_window": len(payw), "payers_pre_equal": len(payp),
        "arpu_family_window": round(arpu_w, 3), "arpu_family_pre": round(arpu_p, 3),
        "inc_A": r2(inc_A), "dau_window": round(dau_w), "dau_pre28": round(dau_28),
        "fam_per_dau_day_pre28": round(fam_per_dau_28, 5), "fam_per_dau_day_window": round(fam_w / win_days / dau_w, 5),
        "inc_B": r2(inc_B),
        "cannibal_A": r2(fam_p * len(payw) / len(payp) - or_w),  # 原包按基线 ARPU 应卖 − 实卖
        "pairs": pairs,
    }
    # 人维度：券包买家 是否「族新客」（开场前 28 天+等长窗内没买过 19 原包）、是否回流付费（前 28 天 0 付费）
    fam_new = [u for u in buyers if u["or_28"] == 0]
    pay_new = [u for u in buyers if u["pay_28"] == 0]
    both = [u for u in users if u["pay_p"] > 0 and u["pay_w"] > 0]
    b_both = [u for u in both if u["cp_n"] > 0]; nb_both = [u for u in both if u["cp_n"] == 0]

    def ratio(g, key_w="pay_w"):
        return r2(sum(u[key_w] for u in g) / sum(u["pay_p"] for u in g)) if g else None
    gt["people"] = {
        "buyers": len(buyers), "family_new_buyers": len(fam_new), "family_new_pct": r2(len(fam_new) / len(buyers) * 100),
        "family_new_usd": r2(sum(u["cp_usd"] for u in fam_new)),
        "no_pay_28d_buyers": len(pay_new), "no_pay_28d_pct": r2(len(pay_new) / len(buyers) * 100),
        "both_window_buyers": len(b_both), "both_window_nonbuyers": len(nb_both),
        "ratio_buyers": ratio(b_both), "ratio_nonbuyers": ratio(nb_both),
        # 去掉券包消费后的其余付费比值 → 看买券包的人别处有没有少花
        "ratio_buyers_excl_coupon": r2(sum(u["pay_w"] - u["cp_usd"] for u in b_both) / sum(u["pay_p"] for u in b_both)) if b_both else None,
    }

    # ---------- 3. 让利成本 ----------
    unanch = defaultdict(int)
    cost_rows = []
    for x in pairs:
        if x["coupon"] in POTION_PACKS:
            per_d = x["usd_price"] * GPU; basis = "纯道具直购包：多发一份≈原包标价"
        else:
            per_d = 0.0; basis = []
            for it in x["extra_items"]:
                a, src = ANCHOR.get(it["item"], (None, "无锚"))
                if a is None:
                    unanch[it["name"]] += it["extra"] * x["cp_n"]; basis.append(f"{it['name']}×{it['extra']}未计入")
                else:
                    per_d += a * it["extra"]; basis.append(f"{it['name']}×{it['extra']}@{round(a,2)}钻")
            basis = "；".join(basis)
        cost_rows.append({"coupon": x["coupon"], "name": x["name"], "usd_price": x["usd_price"], "orders": x["cp_n"],
                          "extra_diamond_per_order": round(per_d), "extra_usd_per_order": r2(per_d / GPU),
                          "extra_ratio_to_price": r2(per_d / GPU / x["usd_price"]),
                          "extra_diamond_total": round(per_d * x["cp_n"]), "extra_usd_total": r2(per_d * x["cp_n"] / GPU),
                          "basis": basis})
    tot_d = sum(c["extra_diamond_total"] for c in cost_rows)
    gt["cost"] = {"policy": "赠送道具不计成本，折钻名义值仅作参考", "rows": cost_rows, "diamond_total": tot_d, "usd_total": r2(tot_d / GPU),
                  "unanchored": dict(unanch), "per_dollar_revenue": r2(tot_d / GPU / cp_usd),
                  "inc_A": r2(inc_A), "inc_B": r2(inc_B)}

    # ---------- 4. R 级 × 价位 ----------
    rl = []
    for k in RL_ORDER:
        g_pay = [u for u in payw if u["rlevel"] == k]; g_claim = [u for u in claim if u["rlevel"] == k]
        g_buy = [u for u in buyers if u["rlevel"] == k]
        usd = sum(u["cp_usd"] for u in g_buy)
        rl.append({"r": RL[k], "window_payers": len(g_pay), "claimers": len(g_claim), "buyers": len(g_buy),
                   "payrate": r2(len(g_buy) / len(g_pay) * 100) if g_pay else None,
                   "buy_of_claim": r2(len(g_buy) / len(g_claim) * 100) if g_claim else None,
                   "revenue": r2(usd), "share": r2(usd / cp_usd * 100), "arpu": r2(usd / len(g_pay)) if g_pay else None,
                   "arppu": r2(usd / len(g_buy)) if g_buy else None,
                   "orders_per_buyer": r2(sum(u["cp_n"] for u in g_buy) / len(g_buy)) if g_buy else None,
                   "used_of_got": r2(sum(u["used"] for u in g_claim) / max(1, sum(u["got"] for u in g_claim)) * 100),
                   "small": len(g_buy) < 15})
    gt["rlevel"] = rl
    tiers = [("$0.99–2.99", 0, 3), ("$4.99", 3, 5), ("$9.99", 5, 10), ("$19.99", 10, 20), ("$59.99–99.99", 20, 1000)]
    tb = {r["tier"]: r["buyers"] for r in load(tag, "tier_buyers")}
    tr = []
    for name, lo, hi in tiers:
        xs = [x for x in pairs if lo < x["usd_price"] <= hi]
        n = sum(x["cp_n"] for x in xs); usd = sum(x["cp_usd"] for x in xs)
        tr.append({"tier": name, "skus": len(xs), "orders": n, "revenue": r2(usd), "share": r2(usd / cp_usd * 100),
                   "buyers": tb.get(name, 0), "payrate": r2(tb.get(name, 0) / len(payw) * 100), "arpu": round(usd / len(payw), 3),
                   "orig_pre_usd": r2(sum(x["or_p_usd"] for x in xs)), "orig_win_usd": r2(sum(x["or_w_usd"] for x in xs)),
                   "cost_usd": r2(sum(c["extra_usd_total"] for c in cost_rows if lo < c["usd_price"] <= hi))})
    gt["tiers"] = tr

    # ---------- 5. 逐日 + 折扣券分流 ----------
    ad = defaultdict(lambda: {"got": 0, "got_users": 0, "used": 0})
    for a in assets:
        if a["change_type"] == "1" and a["reason_id"] == "activity_reward":
            ad[a["day"]]["got"] += a["qty"]; ad[a["day"]]["got_users"] += a["users"]
        if a["change_type"] == "2" and a["reason_id"] == "buy_gift":
            ad[a["day"]]["used"] += a["qty"]
    dd = defaultdict(int)
    for r in disc:
        if r["change_type"] == "2" and r["reason_id"] == "buy_gift":
            dd[r["day"]] += r["qty"]
    days = []
    for r in daily:
        if r["day"] < P["S"][:10] or r["day"] >= P["E"][:10]:
            continue
        days.append({**r, "dau": dau.get(r["day"]), "got": ad[r["day"]]["got"], "got_users": ad[r["day"]]["got_users"],
                     "discount_used": dd.get(r["day"], 0)})
    pre_days = [r for r in daily if r["day"] < P["S"][:10]]
    gt["daily"] = days
    gt["pre_daily_avg"] = {"usd": r2(statistics.mean(r["usd"] for r in pre_days[-28:])),
                           "payers": round(statistics.mean(r["payers"] for r in pre_days[-28:])),
                           "or_usd": r2(statistics.mean(r["or_usd"] for r in pre_days[-28:]))}
    d1 = [d for d in days if "2026-11-22" <= d["day"] <= "2026-11-25"]; d2 = [d for d in days if "2026-11-26" <= d["day"] <= "2026-11-28"]
    gt["diversion"] = {
        "cp_usd_1122_1125_avg": r2(statistics.mean(d["cp_usd"] for d in d1)),
        "cp_usd_1126_1128_avg": r2(statistics.mean(d["cp_usd"] for d in d2)) if d2 else None,
        "overlap": overlap,
    }
    ov = {(r["used_discount"], r["cp_before"], r["cp_after"]): r["users"] for r in overlap}
    db = ov.get((True, True, True), 0) + ov.get((True, True, False), 0)
    nb = ov.get((False, True, True), 0) + ov.get((False, True, False), 0)
    gt["diversion"].update({
        "disc_users_total": sum(v for k, v in ov.items() if k[0]),
        "disc_users_coupon_buyers": sum(v for k, v in ov.items() if k[0] and (k[1] or k[2])),
        "cont_rate_disc": r2(ov.get((True, True, True), 0) / db * 100) if db else None, "cont_base_disc": db,
        "cont_rate_nodisc": r2(ov.get((False, True, True), 0) / nb * 100) if nb else None, "cont_base_nodisc": nb})

    # ---------- 6. 锁券 ----------
    gm = list(csv.DictReader(open(r"C:\ADHD_agent\KB\_自动流水\BUG排查\20261124_双倍券残留预占GM释放\coupon_release_list_1123.csv", encoding="utf-8")))
    gm_ids = {r["user_id"] for r in gm}
    lu = [r for r in load(tag, "lock_users") if r["user_id"] in gm_ids]
    la = [r for r in load(tag, "lock_assets") if r["user_id"] in gm_ids]
    rel = "2026-11-24 20:57:00"
    bought_before = {r["user_id"] for r in lu if r["t"] < "2026-11-23 17:52:00"}
    bought_after = {r["user_id"] for r in lu if r["t"] >= rel}
    bought_between = {r["user_id"] for r in lu if "2026-11-23 17:52:00" <= r["t"] < rel}
    bal = {}
    for r in la:
        bal[r["user_id"]] = r["balance"]  # 已按时间排序 → 最后一条=截至窗口终点余额
    released = [l for l in open(r"C:\ADHD_agent\KB\_自动流水\BUG排查\20261124_双倍券残留预占GM释放\release_batch_results.txt", encoding="utf-8") if "released=" in l]
    import re
    rel_n = sum(int(re.search(r"released=(\d+)", l).group(1)) for l in released)
    rel_users = sum(1 for l in released if not re.search(r"released=0", l))
    gt["lock"] = {"gm_list_users": len(gm), "gm_list_servers": len({r["server_id"] for r in gm}),
                  "released_tokens_batch": rel_n, "released_users_batch": rel_users,
                  "released_total_incl_trial": rel_n + 3, "released_users_total": rel_users + 1,
                  "list_bought_before_outage": len(bought_before), "list_bought_during_lock": len(bought_between),
                  "list_bought_after_release": len(bought_after),
                  "list_orders_after_release": sum(1 for r in lu if r["t"] >= rel),
                  "list_usd_after_release": r2(sum(r["pay_price"] for r in lu if r["t"] >= rel)),
                  "list_holding_unused_at_end": sum(1 for u, b in bal.items() if b and b > 0),
                  "list_unused_coupons_at_end": sum(b for b in bal.values() if b and b > 0),
                  "healthcheck_repeat_no_order_users": 304, "healthcheck_low_balance_users": 91,
                  "healthcheck_window": "11-21 00:00~11-23 19:00（Loki Prepare 日志，引用①）",
                  "recon": recon}
    # ---------- 7. 净增量（与折扣券一期 口径统一.md §2/§5 对齐；窗长不等→日均归一） ----------
    import importlib.util
    spec = importlib.util.spec_from_file_location("qmod", ROOT / "query.py"); qm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(qm)
    wl = {"win": (P["S"], P["E"]), "c1": qm.C1, "c2": qm.C2}
    wdays = {k: (datetime.strptime(b, "%Y-%m-%d %H:%M:%S") - datetime.strptime(a, "%Y-%m-%d %H:%M:%S")).total_seconds() / 86400 for k, (a, b) in wl.items()}
    iw = defaultdict(dict)
    for r in load(tag, "inc_windows"):
        iw[r["w"]][r["cls"]] = r
    for r in load(tag, "inc_segments"):
        iw[r["w"]][r["cls"]] = r
    ud = load(tag, "inc_daily_utc")
    s_utc = P["S"][:10]  # 开场北京 08:00 = UTC 日起点
    def dsel(a, b):  # 北京 08:00 日切窗 → UTC 日（左闭右开，按日期字符串）
        return [r for r in ud if a <= r["d"] < b]
    ctl_days = {"c1": dsel(qm.C1[0][:10], qm.C1[1][:10]), "c2": dsel(qm.C2[0][:10], qm.C2[1][:10])}
    win_days_utc = [r for r in ud if r["d"] >= s_utc]
    fam_w = iw["win"]["fam"]["usd"]; oth_w = iw["win"]["other"]["usd"]; all_w = iw["win"]["ALL"]["usd"]
    ni = {"windows": {k: {"from": a, "to": b, "days": round(wdays[k], 3)} for k, (a, b) in wl.items()},
          "why": {"c1": "主对照：黑五 W1 福箱开场峰(11-13~16)之后、双倍券之前；W1 福箱钥匙尾单在 c1 与本窗前 3 天都有，近似平行",
                  "c2": "敏感性：万圣结束(11-07)后、黑五开场(11-13)前，无节日窗；等长前窗(11-12 16:00 起)含 W1 开场峰，弃用"},
          "family": {}, "market": {}}
    for k in ("c1", "c2"):
        dk, dw = wdays[k], wdays["win"]
        fam_c = iw[k]["fam"]["usd"]; oth_c = iw[k]["other"]["usd"]; all_c = iw[k]["ALL"]["usd"]
        lift = (oth_w / dw) / (oth_c / dk)
        exp_raw = fam_c / dk * dw
        # A 法（日归一）：Σ_本窗每日 付费人数 × (当日族 ARPU − 对照窗日均族 ARPU)
        arpu_c = statistics.mean(r["fam"] / r["payers"] for r in ctl_days[k])
        a_m = sum(r["payers"] * (r["fam"] / r["payers"] - arpu_c) for r in win_days_utc)
        # 分段：11-21~25（无折扣券） vs 11-26~29（与折扣券重叠）——每段各用本段「其他」抬升系数
        seg = {}
        for name, a, b in (("1121_1125", s_utc, "2026-11-26"), ("1126_1129", "2026-11-26", "2026-12-31")):
            rs = [r for r in win_days_utc if a <= r["d"] < b]
            if not rs: continue
            seg_days = len(rs) - (1 - (dw - int(dw))) * (1 if b == "2026-12-31" and abs(dw - round(dw)) > 1e-6 else 0)
            f_seg = sum(r["fam"] for r in rs); o_seg = sum(r["other"] for r in rs)
            lf = (o_seg / seg_days) / (oth_c / dk)
            seg[name] = {"days": round(seg_days, 3), "fam": r2(f_seg), "lift": round(lf, 4),
                         "adj": r2(f_seg - fam_c / dk * seg_days * lf), "raw": r2(f_seg - fam_c / dk * seg_days)}
        ni["family"][k] = {"fam_ctl": r2(fam_c), "fam_ctl_per_day": r2(fam_c / dk), "fam_win": r2(fam_w), "fam_win_per_day": r2(fam_w / dw),
                           "other_ctl_per_day": r2(oth_c / dk), "other_win_per_day": r2(oth_w / dw), "lift": round(lift, 4),
                           "raw": r2(fam_w - exp_raw), "adj": r2(fam_w - exp_raw * lift), "a_method": r2(a_m),
                           "arpu_ctl_daily": round(arpu_c, 4), "segments": seg}
        tot_sd = statistics.stdev(r["usd"] for r in ctl_days[k]) if len(ctl_days[k]) > 1 else None
        ni["market"][k] = {"all_ctl_per_day": r2(all_c / dk), "all_win_per_day": r2(all_w / dw),
                           "raw": r2(all_w - all_c / dk * dw), "raw_pct": r2((all_w / dw) / (all_c / dk) * 100 - 100)}
    # 大盘噪声：开场前 28 个 UTC 日的日流水标准差（剔除 W1 开场 11-13~16 一并给）
    pre = [r for r in ud if r["d"] < s_utc][-28:]
    sd28 = statistics.stdev(r["usd"] for r in pre); mean28 = statistics.mean(r["usd"] for r in pre)
    pre_cl = [r for r in pre if not ("2026-11-13" <= r["d"] <= "2026-11-16")]
    sd_cl = statistics.stdev(r["usd"] for r in pre_cl)
    dw = wdays["win"]
    # 区间只取「调整增量」（两对照窗）；A 法单列作稳健性
    adjs = [ni["family"][k]["adj"] for k in ("c1", "c2")]
    lo, hi = min(adjs), max(adjs); mid = ni["family"]["c1"]["adj"]
    ams = [ni["family"][k]["a_method"] for k in ("c1", "c2")]
    # 被吃掉的原包（机会成本）：与增量同法 = 对照窗原包日均 × 本窗天数 × 抬升系数 − 本窗原包实卖（对照窗无券包，族=原包）
    or_w = gt["increment"]["orig_window"]
    for k in ("c1", "c2"):
        f = ni["family"][k]
        f["orig_expected"] = r2(f["fam_ctl_per_day"] * dw * f["lift"]); f["cannibal"] = r2(f["orig_expected"] - or_w)
    ni["market"]["noise"] = {"pre28_daily_mean": r2(mean28), "pre28_daily_sd": r2(sd28), "pre28_daily_sd_excl_w1_peak": r2(sd_cl),
                             "window_sum_sd": r2(sd_cl * dw ** 0.5), "window_sum_95": r2(1.96 * sd_cl * dw ** 0.5),
                             "family_adj_share_of_window_total": r2(mid / all_w * 100),
                             "verdict": "判不出：两个对照窗大盘差值符号相反，族调整增量只有窗口流水的约 3%，小于大盘 95% 噪声带"}
    ni["family_range"] = {"lo": r2(lo), "hi": r2(hi), "main": r2(mid), "a_method_lo": r2(min(ams)), "a_method_hi": r2(max(ams)),
                          "old_A_equal_window": r2(inc_A), "old_B_dau": r2(inc_B),
                          "old_note": "旧 $9.0k~9.3k 未乘节日自然抬升系数（A 法等长前窗含 W1 开场峰，已作废；B 法 28 天按 DAU 归一），新方法对齐折扣券一期"}
    # 每 $1 让利换回 = 调整增量 ÷ 让利；机会成本按同一对照窗配对（C1 增量÷C1 机会成本，C2 同）
    roi = {}
    for name, give in (("名义折钻", gt["cost"]["usd_total"]), ("标价上限", gt["overview"]["revenue"])):
        roi[name] = {"give": give, "give_by_ctl": {"c1": give, "c2": give}}
    roi["机会成本"] = {"give": ni["family"]["c1"]["cannibal"], "give_by_ctl": {k: ni["family"][k]["cannibal"] for k in ("c1", "c2")}}
    for name, v in roi.items():
        per = {k: round(ni["family"][k]["adj"] / v["give_by_ctl"][k], 2) for k in ("c1", "c2")}
        v.update(per1_main=per["c1"], per1_lo=min(per.values()), per1_hi=max(per.values()), per1_by_ctl=per,
                 verdict="赚" if min(per.values()) > 1 else ("亏" if max(per.values()) < 1 else "盈亏线附近"))
    ni["cost_policy"] = "11-30 用户定：多发道具/金砖是赠送的游戏内资源，不是真钱，不计成本；不再算「每 $1 让利换回」与赚/亏判词（roi 字段已删）"
    ni["segments_exact"] = {sk: {"fam": iw[sk]["fam"]["usd"], "fam_buyers": iw[sk]["fam"]["buyers"], "payers": iw[sk]["ALL"]["buyers"],
                                 "payrate": r2(iw[sk]["fam"]["buyers"] / iw[sk]["ALL"]["buyers"] * 100), "arpu": round(iw[sk]["fam"]["usd"] / iw[sk]["ALL"]["buyers"], 3)}
                            for sk in ("s1", "s2") if sk in iw}
    ni["win_payrate"] = {k: {"fam_buyers": iw[k]["fam"]["buyers"], "payers": iw[k]["ALL"]["buyers"],
                             "payrate": r2(iw[k]["fam"]["buyers"] / iw[k]["ALL"]["buyers"] * 100), "arpu": round(iw[k]["fam"]["usd"] / iw[k]["ALL"]["buyers"], 3)}
                         for k in ("win", "c1", "c2")}
    # ---- 7b. 长基线（第三档敏感性）：开场前 28 个 UTC 日（=北京 08:00 日切），基线期只有原包 ----
    pre28 = [r for r in ud if r["d"] < s_utc][-28:]
    lb = {}
    for key, excl, why in (
            ("L28a", lambda d: "2026-11-13" <= d <= "2026-11-16", "28 天去 W1 福箱开场峰 11-13~16（含万圣尾巴 10-24~11-07）"),
            ("L28b", lambda d: "2026-11-13" <= d <= "2026-11-16" or d <= "2026-11-07", "28 天去 W1 开场峰 + 万圣尾巴（剩 11-08~12、11-17~20 共 9 天 = C1∪C2）")):
        rs = [r for r in pre28 if not excl(r["d"])]
        nd = len(rs); fpd = sum(r["fam"] for r in rs) / nd; opd = sum(r["other"] for r in rs) / nd
        lift = (oth_w / dw) / opd
        lb[key] = {"why": why, "days": nd, "from": rs[0]["d"], "to": rs[-1]["d"], "fam_ctl_per_day": r2(fpd),
                   "other_ctl_per_day": r2(opd), "lift": round(lift, 4), "raw": r2(fam_w - fpd * dw), "adj": r2(fam_w - fpd * dw * lift),
                   "orig_expected": r2(fpd * dw * lift), "cannibal": r2(fpd * dw * lift - or_w)}
    ni["long_base"] = lb
    # ---- 7c. 族外挤压 DID（两窗都付过费；买家 vs 非买家；族外花费日均变化倍数）----
    du = load(tag, "did_user")
    crowd = {}
    for k in ("c1", "c2"):
        dk = wdays[k]
        def grp(f):
            g = [u for u in du if u[f"all_{k}"] > 0 and f(u)]
            nw = sum(u["nf_w"] for u in g); nc = sum(u[f"nf_{k}"] for u in g)
            return {"n": len(g), "nf_win_per_day": r2(nw / dw), "nf_ctl_per_day": r2(nc / dk), "ratio": round((nw / dw) / (nc / dk), 3) if nc else None}
        b = grp(lambda u: u["buyer"]); nbc = grp(lambda u: (not u["buyer"]) and u["claimed"]); nba = grp(lambda u: not u["buyer"])
        byr = {}
        for rk in ("chaoR", "daR", "zhongR", "xiaoR"):
            bb = grp(lambda u, rk=rk: u["buyer"] and u["rlevel"] == rk); nn = grp(lambda u, rk=rk: (not u["buyer"]) and u["claimed"] and u["rlevel"] == rk)
            byr[RL[rk]] = {"buyer": bb, "nonbuyer_claimed": nn}
        # R 分层 DID（控制买家偏头部的构成差）：每层 max(0, 非买家倍数−买家倍数)×买家对照族外日均×本窗天数；n<15 标波动大
        strat = 0.0; strat_signed = 0.0
        for rk, v in byr.items():
            bb, nn = v["buyer"], v["nonbuyer_claimed"]
            if bb["ratio"] is None or nn["ratio"] is None:
                v["crowd_usd"] = None; continue
            g2 = bb["ratio"] - nn["ratio"]; cu = max(0.0, -g2) * bb["nf_ctl_per_day"] * dw
            v.update(gap=round(g2, 3), crowd_usd=r2(cu), small=nn["n"] < 15 or bb["n"] < 15)
            strat += cu; strat_signed += -g2 * bb["nf_ctl_per_day"] * dw
        strat_out = {"crowd_usd": r2(strat), "signed_usd": r2(strat_signed)}
        gap = b["ratio"] - nbc["ratio"]  # <0 才算挤出
        crowd_usd = max(0.0, -gap) * b["nf_ctl_per_day"] * dw
        crowd[k] = {"buyer": b, "nonbuyer_claimed": nbc, "nonbuyer_all": nba, "ratio_gap": round(gap, 3),
                    "crowd_usd": r2(crowd_usd), "crowd_per_day": r2(crowd_usd / dw), "by_r": byr, "stratified": strat_out}
    ni["crowd_out"] = crowd
    # ---- 7d. 主净增 = 窗内（原包+双倍包）合计 − 基线原包日均×天数×抬升；族内替换已含在内不重复扣；只扣族外挤压 ----
    fin = {}
    for k in ("c1", "c2"):
        f = ni["family"][k]
        net = f["adj"] - crowd[k]["crowd_usd"]
        fin[k] = {"fam_win": r2(fam_w), "fam_win_per_day": r2(fam_w / dw), "base_orig_per_day": f["fam_ctl_per_day"], "lift": f["lift"],
                  "net": f["adj"], "net_per_day": r2(f["adj"] / dw), "crowd": crowd[k]["crowd_usd"],
                  "net_after_crowd": r2(net), "net_after_crowd_per_day": r2(net / dw),
                  "cannibal_ref": f["cannibal"], "cannibal_ref_per_day": r2(f["cannibal"] / dw)}
    for k, v in lb.items():
        fin[k] = {"fam_win": r2(fam_w), "fam_win_per_day": r2(fam_w / dw), "base_orig_per_day": v["fam_ctl_per_day"], "lift": v["lift"],
                  "net": v["adj"], "net_per_day": r2(v["adj"] / dw), "crowd": None, "net_after_crowd": None, "net_after_crowd_per_day": None,
                  "cannibal_ref": v["cannibal"], "cannibal_ref_per_day": r2(v["cannibal"] / dw)}
    na = [fin[k]["net_after_crowd"] for k in ("c1", "c2")]
    ni["final"] = {"rows": fin, "lo": r2(min(na)), "hi": r2(max(na)), "lo_per_day": r2(min(na) / dw), "hi_per_day": r2(max(na) / dw),
                   "win_days": round(dw, 3),
                   "worst_case": {k: {"crowd": crowd[k]["stratified"]["crowd_usd"], "net": r2(fin[k]["net"] - crowd[k]["stratified"]["crowd_usd"]),
                                      "net_per_day": r2((fin[k]["net"] - crowd[k]["stratified"]["crowd_usd"]) / dw)} for k in ("c1", "c2")},
                   "note": "主口径族外挤压=合并 DID（买家族外倍数高于非买家⇒0）；最坏情形=R 分层只取负向格（仅 C1 超R n=14 波动大，C2 同格无挤出）"}
    for k in ("c1", "c2"):
        for sk in ("1121_1125", "1126_1129"):
            sg = ni["family"][k]["segments"][sk]
            sg["fam_per_day"] = r2(sg["fam"] / sg["days"]); sg["adj_per_day"] = r2(sg["adj"] / sg["days"])
    gt["net_inc"] = ni
    print("NET", json.dumps(ni, ensure_ascii=False)[:3000])

    out = ROOT / f"ground_truth_{tag}.json"
    out.write_text(json.dumps(gt, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: gt[k] for k in ("overview", "increment", "people", "diversion", "lock")}, ensure_ascii=False, indent=0, default=str)[:6000])
    print("cost", gt["cost"]["usd_total"], gt["cost"]["unanchored"], gt["cost"]["per_dollar_revenue"])
    for r in rl: print(r)
    for r in tr: print(r)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="stage")
    main(ap.parse_args().tag)
