"""raw/*.json -> gt.json (ground truth; every number computed once). Run: python -X utf8 compute.py"""
import json, csv, statistics as S, collections as C, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parent
P1 = Path(r"C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_首期回归_20261103")
CFG2 = json.loads((ROOT / "config/phase2.json").read_text(encoding="utf-8"))
L = lambda n: json.loads((ROOT / "raw" / f"{n}.json").read_text(encoding="utf-8"))["rows"]
TIERS = ["超R", "大R", "中R", "小R", "非R"]
RMAP = {"chaoR": "超R", "daR": "大R", "zhongR": "中R", "xiaoR": "小R"}
DAYS = ["2026-11-14", "2026-11-15", "2026-11-16", "2026-11-17", "2026-11-18"]  # 比赛日（北京 08:00 切 = UTC 0 点重置）
P1SV = set(json.loads((Path(r"C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控\config\monitor.json")).read_text(encoding="utf-8"))["servers"])  # 首期 108 服
PASS_TH = CFG2["personal_thresholds"]
PASS_MAX = PASS_TH[-1]
NODE = [tuple(x) for x in CFG2["guild_nodes"]]  # ActvGuildRegattaNode 9321 @master 78e72b6b1e1（档位重定后）
BUYMAX, PASSX = 10, 5  # BuyChancePrices 10 档；VoyageExtraChance=5，船长×2（GuildRegattaUtils.GetMaxTimes）


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def med(v):
    return S.median(v) if v else None


def mean(v):
    return round(sum(v) / len(v), 2) if v else None


login = {x["user_id"]: x for x in L("u_login")}
for x in login.values():
    x["gd"] = set(x["gdays"].split(","))
active = {u for u, x in login.items() if any(d <= "2026-11-18" for d in x["gd"])}
rsnap = {x["user_id"]: RMAP.get(x["rlevel"]) for x in L("u_rlevel")}
ltv = {x["user_id"]: x["usd"] or 0 for x in L("u_ltv")}


def tier(u):
    if rsnap.get(u):
        return rsnap[u]
    v = ltv.get(u, 0)
    return "超R" if v >= 1500 else "大R" if v >= 500 else "中R" if v >= 50 else "小R" if v > 0 else "非R"


R = {u: tier(u) for u in login}
r_src = C.Counter("快照" if rsnap.get(u) else ("累充估档" if ltv.get(u, 0) > 0 else "零充=非R") for u in active)
task = {x["user_id"]: x for x in L("u_task")}
assert set(task) <= set(login)
for x in task.values():
    x["gd"] = set(x["gdays"].split(","))
tday = C.defaultdict(dict)
for x in L("u_task_day"):
    tday[x["user_id"]][x["gday"]] = x
assert sum(x["n"] for x in L("u_task_day")) == sum(x["n"] for x in task.values())
order = {x["user_id"]: x for x in L("u_order")}
assert all(x["rows_"] == x["orders"] for x in order.values())
obase = {x["user_id"]: x["usd"] or 0 for x in L("u_order_base")}
gem = C.defaultdict(lambda: {"rows": 0, "amt": 0})
for x in L("u_gem"):
    assert x["asset_id"] == "Item_1002" and x["change_type"] == "2"
    gem[x["user_id"]]["rows"] += x["rows_"]
    gem[x["user_id"]]["amt"] += x["amt"]
reward = {x["user_id"]: x for x in L("u_reward")}


def passlv(u):
    o = order.get(u) or {}
    return "船长" if (o.get("captain") or o.get("upgrade")) else "远航" if o.get("voyage") else "未购"


def lvl(score):
    return sum(1 for t in PASS_TH if (score or 0) >= t)


def chances(u):  # 本期次数上限 = 15 + 买次数(≤10) + 通行证 远航5/船长10（GuildRegattaUtils.GetMaxTimes @78e72b6b1e1）
    pl = passlv(u)
    return 15 + min(gem[u]["rows"], BUYMAX) + (2 * PASSX if pl == "船长" else PASSX if pl == "远航" else 0)


loki = {}
for k in ["enter", "join", "accept"]:
    p = ROOT / "raw" / f"loki_{k}.json"
    if p.exists():
        loki[k] = set(json.loads(p.read_text(encoding="utf-8"))["users"])
gt = {"meta": {"window": "2026-11-14 07:00 ~ 2026-11-19 08:00 北京", "servers": 103, "generated": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
               "r_rule": "dl_user_rlevel_all_info 2026-11-13 快照；未命中按上线前累充估档(≥$1500超/≥$500大/≥$50中/>0小)，零充=非R",
               "r_source": dict(r_src), "loki_steps": sorted(loki), "pass_max": PASS_MAX, "active": len(active), "participants": len(task)}}
gt["tier_sizes"] = dict(C.Counter(R[u] for u in active))

# ---------- 1 覆盖与触达 ----------
cov = {}
for t in TIERS + ["全体"]:
    us = {u for u in active if t == "全体" or R[u] == t}
    row = {"active": len(us)}
    for k in ["enter", "join", "accept"]:
        if k in loki:
            row[k] = len(us & loki[k])
    row["done"] = len(us & set(task))
    row["claimed"] = len(us & set(reward))
    row["lv10"] = sum(1 for u in us & set(task) if lvl(task[u]["pscore"]) >= 10)
    row["max"] = sum(1 for u in us & set(task) if (task[u]["pscore"] or 0) >= PASS_MAX)
    cov[t] = row
gt["coverage"] = cov
if loki:
    gt["loki_check"] = {k: {"users": len(v), "not_in_login": len(v - set(login)), "done_not_in_step": len(set(task) - v)} for k, v in loki.items()}
gt["pool"] = {}
for name, f in [("首期也在的服", lambda s: s in P1SV), ("二期新增服", lambda s: s not in P1SV)]:
    us = {u for u in active if f(login[u]["sid"])}
    tu = us & set(task)
    gt["pool"][name] = {"active": len(us), "done": len(tu), "rate": pct(len(tu), len(us)), "avg_n": mean([task[u]["n"] for u in tu])}
gs = L("g_score")
groups = C.defaultdict(list)
for g in gs:
    groups[(g["activity_id"], g["group_id"])].append(g)
gt["guild"] = {"guilds": len(gs), "groups": len(groups), "instances": len({g["activity_id"] for g in gs}),
               "guilds_per_group": dict(sorted(C.Counter(len(v) for v in groups.values()).items())),
               "cross_server_groups": sum(1 for v in groups.values() if len({g["sid"] for g in v}) > 1),
               "players_per_guild_med": med([g["players"] for g in gs]), "players_per_guild_mean": mean([g["players"] for g in gs]),
               "guild_1_3_players": sum(1 for g in gs if g["players"] <= 3)}

# ---------- 2 任务参与 ----------
BK = ["1-3", "4-9", "10-14", "15", "16-25", "26-35"]


def bucket(n):
    return "1-3" if n <= 3 else "4-9" if n <= 9 else "10-14" if n <= 14 else "15" if n == 15 else "16-25" if n <= 25 else "26-35"


eng = {}
for t in TIERS + ["全体"]:
    us = [u for u in task if t == "全体" or R[u] == t]
    ns = [task[u]["n"] for u in us]
    b = C.Counter(bucket(n) for n in ns)
    base = [u for u in us if task[u]["n"] >= 15]
    eng[t] = {"players": len(us), "rate_of_active": pct(len(us), cov[t]["active"]), "n_mean": mean(ns), "n_med": med(ns),
              "guild_share": pct(sum(task[u]["n_guild"] for u in us), sum(ns)),
              "days_mean": mean([len(task[u]["gd"]) for u in us]),
              "dist": {k: pct(b[k], len(us)) for k in BK},
              "base_used": pct(len(base), len(us)),
              "buy_rate": pct(sum(1 for u in us if gem[u]["rows"]), len(us)),
              "buy_rate_of_base_used": pct(sum(1 for u in base if gem[u]["rows"]), len(base)),
              "buy_times_mean": mean([min(gem[u]["rows"], BUYMAX) for u in us if gem[u]["rows"]]),
              "buy_max": sum(1 for u in us if gem[u]["rows"] >= BUYMAX),
              "gems": sum(gem[u]["amt"] for u in us),
              "exhausted": pct(sum(1 for u in us if task[u]["n"] >= chances(u)), len(us))}
gt["engagement"] = eng
first = {u: min(task[u]["gd"]) for u in task}
gt["daily"] = [{"day": d, "players": sum(1 for u in task if d in task[u]["gd"]), "new": sum(1 for u in task if first[u] == d),
                "completions": sum(tday[u].get(d, {}).get("n", 0) for u in task),
                "active": sum(1 for u in active if d in login[u]["gd"])} for d in DAYS]
TN = json.loads((ROOT / "config/task_names.json").read_text(encoding="utf-8"))
gt["_task_names_type"] = type(TN).__name__


def tname(tid):
    v = TN.get(tid) if isinstance(TN, dict) else None
    if isinstance(v, dict):  # 同 TaskType 不同数量合并为一类行为：数字替换成 N
        import re
        return re.sub(r"\s*N\s*", " N ", re.sub(r"[\d][\d,，.]*", "N", v.get("备注") or tid)).strip()
    return v or tid


tt = C.defaultdict(lambda: C.defaultdict(lambda: {"n": 0, "users": set(), "score": 0}))
for x in L("u_taskcfg"):
    nm = tname(x["task_id"])
    for k in (R.get(x["user_id"], "非R"), "全体"):
        e = tt[k][nm]
        e["n"] += x["n"]
        e["users"].add(x["user_id"])
        e["score"] += x["score"] or 0
tot = {k: sum(e["n"] for e in v.values()) for k, v in tt.items()}
gt["task_types"] = {k: sorted([{"name": nm, "n": e["n"], "share": pct(e["n"], tot[k]), "players": len(e["users"]), "score": e["score"]}
                               for nm, e in v.items()], key=lambda z: -z["n"]) for k, v in tt.items()}
gt["score_per_task"] = round(sum(x["score"] or 0 for x in task.values()) / sum(x["n"] for x in task.values()), 1)

# ---------- 3 积分 · 通行证满级 · 公会节点 ----------
sc = {}
for t in TIERS + ["全体"]:
    us = [u for u in task if t == "全体" or R[u] == t]
    ps = sorted(task[u]["pscore"] or 0 for u in us)
    sc[t] = {"players": len(us), "pscore_med": med(ps), "pscore_mean": mean(ps), "lv_mean": mean([lvl(p) for p in ps]),
             "lv10": pct(sum(1 for p in ps if lvl(p) >= 10), len(us)), "lv15": pct(sum(1 for p in ps if lvl(p) >= 15), len(us)),
             "max": sum(1 for p in ps if p >= PASS_MAX), "max_rate": pct(sum(1 for p in ps if p >= PASS_MAX), len(us)),
             "p90": ps[int(len(ps) * 0.9)] if ps else None}
gt["score"] = sc
gt["pass_by_type"] = {}
for pl in ["未购", "远航", "船长"]:
    us = [u for u in task if passlv(u) == pl]
    ps = [task[u]["pscore"] or 0 for u in us]
    gt["pass_by_type"][pl] = {"players": len(us), "n_mean": mean([task[u]["n"] for u in us]), "pscore_med": med(ps),
                              "lv_mean": mean([lvl(p) for p in ps]), "max": sum(1 for p in ps if p >= PASS_MAX),
                              "max_rate": pct(sum(1 for p in ps if p >= PASS_MAX), len(us)),
                              "lv15": pct(sum(1 for p in ps if lvl(p) >= 15), len(us)),
                              "buy_chance": pct(sum(1 for u in us if gem[u]["rows"]), len(us))}
gt["level_dist"] = {str(l): sum(1 for u in task if lvl(task[u]["pscore"]) == l) for l in range(0, 21)}
TROWS = list(csv.reader(open(ROOT / "config/ActvGuildRegatta__ActvGuildRegattaTask.tsv", encoding="utf-8"), delimiter="\t"))
TP = {x[0]: (x[1], int(x[8]) if x[8].isdigit() else 0, int(x[9]) if x[9].isdigit() else 0) for x in TROWS[6:] if x and x[0].isdigit()}
pool = C.defaultdict(lambda: {"n": 0, "score": 0, "users": set()})
for x in L("u_taskcfg"):
    p = TP.get(x["task_id"], ("?", 0, 0))[0]
    pool[p]["n"] += x["n"]; pool[p]["score"] += x["score"] or 0; pool[p]["users"].add(x["user_id"])
PN = {"9315": "破冰（个人）", "9311": "个人任务池", "9312": "公会任务池"}
gt["pool_score"] = {PN.get(k, k): {"n": v["n"], "share": pct(v["n"], sum(z["n"] for z in pool.values())), "avg": round(v["score"] / v["n"], 1),
                                   "players": len(v["users"]),
                                   "cfg_weighted_avg": round(sum(w * s for (pp, w, s) in TP.values() if pp == k) / max(1, sum(w for (pp, w, s) in TP.values() if pp == k)), 1)}
                    for k, v in sorted(pool.items())}
nb = round(sum(pool[k]["score"] for k in ("9311", "9312")) / sum(pool[k]["n"] for k in ("9311", "9312")), 1)
gt["pass_theory_pool"] = {"normal_avg": nb, "ice_per_player": round(pool["9315"]["n"] / len(task), 2),
                          "ice3_plus_12": round(3 * 60 + 12 * nb), "ice3_plus_12_lv": lvl(3 * 60 + 12 * nb), "ice3_plus_22": round(3 * 60 + 22 * nb), "ice3_plus_22_lv": lvl(3 * 60 + 22 * nb),
                          "normal_needed": round(PASS_MAX / nb, 1), "max_task_score": max(s for (_, _, s) in TP.values())}
spt = gt["score_per_task"]
gt["pass_theory"] = {"score_per_task": spt, "base15": round(15 * spt), "base15_lv": lvl(15 * spt), "buy25": round(25 * spt),
                     "buy25_lv": lvl(25 * spt), "all35": round(35 * spt), "all35_lv": lvl(35 * spt), "tasks_needed": round(PASS_MAX / spt, 1)}
gt["max_players"] = [{"tier": R[u], "n": task[u]["n"], "pscore": task[u]["pscore"], "pass": passlv(u), "buy": min(gem[u]["rows"], BUYMAX)}
                     for u in task if (task[u]["pscore"] or 0) >= PASS_MAX]
# 用满 25 次（基础+买满）的人实际拿到多少分（满级是否在设计上可达）
full = [task[u]["pscore"] or 0 for u in task if task[u]["n"] >= 25]  # 基础15+买满10
gt["full_users_score"] = {"n": len(full), "med": med(full), "max": max(full) if full else None, "reach_max": sum(1 for p in full if p >= PASS_MAX)}
gsc = [g["score"] or 0 for g in gs]
gt["guild_nodes"] = [{"node": i + 1, "score": s, "pmin": p, "guilds": sum(1 for v in gsc if v >= s), "rate": pct(sum(1 for v in gsc if v >= s), len(gsc))}
                     for i, (s, p) in enumerate(NODE)]
gt["guild_score"] = {"med": med(gsc), "mean": mean(gsc), "max": max(gsc), "p90": sorted(gsc)[int(len(gsc) * 0.9)]}
by_union = C.defaultdict(list)
for u, x in task.items():
    by_union[x["union_id"]].append(u)
gscore = {g["union_id"]: g["score"] or 0 for g in gs}
blk = []
for i, (s, p) in enumerate(NODE):
    if p == 0:
        continue
    mem = [u for un, us in by_union.items() if gscore.get(un, 0) >= s for u in us]
    nb = sum(1 for u in mem if (task[u]["pscore"] or 0) < p)
    blk.append({"node": i + 1, "score": s, "pmin": p, "members": len(mem), "blocked": nb, "rate": pct(nb, len(mem))})
gt["node_block"] = blk
# 公会人数 vs 公会分
sz = C.defaultdict(list)
for g in gs:
    k = "1-3人" if g["players"] <= 3 else "4-9人" if g["players"] <= 9 else "10-19人" if g["players"] <= 19 else "20人+"
    sz[k].append(g["score"] or 0)
gt["guild_by_size"] = {k: {"guilds": len(v), "score_med": med(v), "node3": pct(sum(1 for x in v if x >= NODE[2][0]), len(v)),
                           "node12": sum(1 for x in v if x >= NODE[-1][0])} for k, v in sz.items()}

# 分组实况：每组 公会分 均值/中位/头名/末名、组内做任务人数与人均分
grp = []
for (aid, gid), v in groups.items():
    s = sorted((g["score"] or 0 for g in v), reverse=True)
    pl = sum(g["players"] for g in v)
    grp.append({"pool": "103服一池", "group": gid[-6:], "guilds": len(v), "servers": len({g["sid"] for g in v}),
                "players": pl, "total": sum(s), "mean": round(sum(s) / len(s)), "med": med(s), "top": s[0], "last": s[-1],
                "per_player": round(sum(s) / pl) if pl else None, "top_share": pct(s[0], sum(s)) if sum(s) else None,
                "gap12": (s[0] - s[1]) if len(s) > 1 else None})
grp.sort(key=lambda z: -z["mean"])
gt["groups"] = grp
gm = [x["mean"] for x in grp]; gmd = [x["med"] for x in grp]; gpp = [x["per_player"] for x in grp if x["per_player"]]
gt["groups_summary"] = {"groups": len(grp), "mean_of_mean": mean(gm), "med_of_mean": med(gm), "med_of_med": med(gmd),
                        "per_player_med": med(gpp), "top_share_med": med([x["top_share"] for x in grp if x["top_share"] is not None]),
                        "mean_buckets": {k: sum(1 for v in gm if lo <= v < hi) for k, lo, hi in [("<750", 0, 750), ("750-3,000", 750, 3000), ("3,000-9,000", 3000, 9000), ("9,000-21,000", 9000, 21000), ("≥21,000", 21000, 10**9)]},
                        "single_guild": sum(1 for x in grp if x["guilds"] == 1),
                        "dominated": sum(1 for x in grp if x["guilds"] > 1 and (x["top_share"] or 0) >= 70)}

# ---------- 4 留存与流失 ----------
ret = []
for d0, d1 in zip(DAYS, DAYS[1:]):
    for t in ["全体"] + TIERS:
        co = [u for u in task if first[u] == d0 and (t == "全体" or R[u] == t)]
        if not co:
            continue
        ret.append({"cohort": d0, "tier": t, "n": len(co), "next_task": pct(sum(1 for u in co if d1 in task[u]["gd"]), len(co)),
                    "next_login": pct(sum(1 for u in co if d1 in login[u]["gd"]), len(co))})
gt["retention"] = ret
LAST2 = {"2026-11-17", "2026-11-18"}
churn = []
for t in TIERS + ["全体"]:
    for b in BK:
        co = [u for u in task if first[u] <= "2026-11-16" and bucket(task[u]["n"]) == b and (t == "全体" or R[u] == t)]
        if not co:
            continue
        stop = [u for u in co if not (LAST2 & task[u]["gd"])]
        churn.append({"tier": t, "bucket": b, "n": len(co), "still": pct(len(co) - len(stop), len(co)),
                      "stop_play": pct(sum(1 for u in stop if LAST2 & login[u]["gd"]), len(co)),
                      "stop_gone": pct(sum(1 for u in stop if not (LAST2 & login[u]["gd"])), len(co)),
                      "stop_exhausted": pct(sum(1 for u in stop if task[u]["n"] >= chances(u)), len(stop)) if stop else None})
gt["churn"] = churn
stoppers = [u for u in task if first[u] <= "2026-11-16" and not (LAST2 & task[u]["gd"])]
gt["stoppers"] = {"base": sum(1 for u in task if first[u] <= "2026-11-16"), "n": len(stoppers),
                  "exhausted": sum(1 for u in stoppers if task[u]["n"] >= chances(u)),
                  "left_chances_med": med([chances(u) - task[u]["n"] for u in stoppers]),
                  "still_login": sum(1 for u in stoppers if LAST2 & login[u]["gd"]),
                  "le3": sum(1 for u in stoppers if task[u]["n"] <= 3)}
ex_day = C.Counter()
for u in task:
    c = 0
    for d in DAYS:
        c += tday[u].get(d, {}).get("n", 0)
        if c >= 15:
            ex_day[d] += 1
            break
gt["base_exhaust_day"] = dict(sorted(ex_day.items()))
# 用满基础 15 次的人：之后还买次数吗 / 停做吗
base_users = [u for u in task if task[u]["n"] >= 15]
gt["after_base"] = {"n": len(base_users), "bought": sum(1 for u in base_users if gem[u]["rows"]),
                    "bought_max": sum(1 for u in base_users if gem[u]["rows"] >= BUYMAX),
                    "pass": sum(1 for u in base_users if passlv(u) != "未购")}

# ---------- 5 付费 ----------
pay = {}
for t in TIERS + ["全体"]:
    act = [u for u in active if t == "全体" or R[u] == t]
    payers = [u for u in act if (order.get(u) or {}).get("usd")]
    buyers = [u for u in act if (order.get(u) or {}).get("regatta_usd")]
    part = [u for u in act if u in task]
    pay[t] = {"active": len(act), "payers": len(payers), "participants": len(part), "buyers": len(buyers),
              "buy_rate_payers": pct(len(buyers), len(payers)),
              "buy_rate_part": pct(sum(1 for u in buyers if u in task), len(part)),
              "rev": round(sum(order[u]["regatta_usd"] for u in buyers), 2),
              "voyage": sum(order[u]["voyage"] for u in buyers), "captain": sum(order[u]["captain"] for u in buyers),
              "upgrade": sum(order[u]["upgrade"] for u in buyers),
              "hero_book_buyers": sum(1 for u in act if (order.get(u) or {}).get("hero_book")),
              "hero_book_rate_payers": pct(sum(1 for u in act if (order.get(u) or {}).get("hero_book")), len(payers)),
              "chance_buyers": sum(1 for u in part if gem[u]["rows"]), "gems": sum(gem[u]["amt"] for u in part),
              "game_rev": round(sum((order.get(u) or {}).get("usd") or 0 for u in act), 2),
              "base_rev": round(sum(obase.get(u, 0) for u in act), 2)}
    p = pay[t]
    p["arpu_payer_regatta"] = round(p["rev"] / p["payers"], 3) if p["payers"] else None
    p["arppu_regatta"] = round(p["rev"] / p["buyers"], 2) if p["buyers"] else None
gt["pay"] = pay
gt["pay_check"] = {"regatta_usd_total": round(sum(x["regatta_usd"] for x in order.values()), 2),
                   "orders": sum(x["voyage"] + x["captain"] + x["upgrade"] for x in order.values()),
                   "buyers": sum(1 for x in order.values() if x["regatta_usd"]),
                   "buyers_in_active": sum(1 for u in active if (order.get(u) or {}).get("regatta_usd")),
                   "buyers_not_participant": sum(1 for u, x in order.items() if x["regatta_usd"] and u not in task)}
pbd = C.Counter()
for x in order.values():
    if x["first_pass_ts"]:
        pbd[(dt.datetime.fromisoformat(x["first_pass_ts"][:19]) - dt.timedelta(hours=8)).strftime("%Y-%m-%d")] += 1
gt["pass_buy_day"] = dict(sorted(pbd.items()))
gt["buyer_vs_non"] = {k: {"players": len(v), "n_mean": mean([task[u]["n"] for u in v]), "pscore_med": med([task[u]["pscore"] or 0 for u in v]),
                          "days_mean": mean([len(task[u]["gd"]) for u in v]), "buy_chance": pct(sum(1 for u in v if gem[u]["rows"]), len(v))}
                      for k, v in {"买过通行证": [u for u in task if passlv(u) != "未购"], "没买": [u for u in task if passlv(u) == "未购"]}.items()}

# ---------- 6 跨期对照（首期 raw 直接读，不重算首期口径） ----------
L1 = lambda n: json.loads((P1 / "raw" / f"{n}.json").read_text(encoding="utf-8"))["rows"]
t1 = {x["user_id"]: x for x in L1("u_task")}
g1 = L1("g_score")
u1 = {}
for g in g1:
    u1[g["union_id"]] = max(u1.get(g["union_id"], 0), g["score"] or 0)
u2 = {g["union_id"] for g in gs}
lg2 = C.Counter(str(x.get("lg_max")) for x in task.values())
gt["cross"] = {"p1_participants": len(t1), "p1_back_login": sum(1 for u in t1 if u in active), "p1_back_task": sum(1 for u in t1 if u in task),
               "p2_new_participants": sum(1 for u in task if u not in t1),
               "p1_unions": len(u1), "p1_unions_back": sum(1 for un in u1 if un in u2), "p2_unions_new": sum(1 for un in u2 if un not in u1),
               "p1_ge40000_unions": [{"union": un[-6:], "p1_score": v, "in_p2": un in u2,
                                      "p2_league": sorted({str(x["lg_max"]) for x in task.values() if x["union_id"] == un})} for un, v in u1.items() if v >= 40000],
               "p1_ge3000_unions": sum(1 for v in u1.values() if v >= 3000),
               "p2_league_dist_users": dict(lg2),
               "back_by_tier": {t: {"p1": sum(1 for u in t1 if R.get(u, "非R") == t), "back_task": sum(1 for u in t1 if u in task and R.get(u, "非R") == t)} for t in TIERS}}
sm = {x["mail"]: x for x in L("settle_mail")}
gt["settle_check"] = {"personal_mail_users": sm.get("1000063", {}).get("users", 0), "personal_mail_rows": sm.get("1000063", {}).get("rows_", 0),
                      "union_mail_users": sm.get("1000062", {}).get("users", 0), "union_settle_logs": 0, "center_settle_done": 1}
# 次数上限指纹：完成数分布尾部（>30 只能是船长×2 生效；>25 需要通行证加成）
nmax = C.Counter()
for u, x in task.items():
    nmax[passlv(u)] = max(nmax[passlv(u)], x["n"])
gt["cap_fingerprint"] = {"max_n_by_pass": dict(nmax), "over_cap": sum(1 for u in task if task[u]["n"] > chances(u)),
                         "over_cap_sample": [{"n": task[u]["n"], "cap": chances(u), "pass": passlv(u), "buy": gem[u]["rows"]} for u in task if task[u]["n"] > chances(u)][:10],
                         "gem_rows_gt_max": sum(1 for u in gem if gem[u]["rows"] > BUYMAX)}
(ROOT / "gt.json").write_text(json.dumps(gt, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
for k in ["meta", "tier_sizes", "pool", "guild", "pass_theory", "full_users_score", "stoppers", "after_base", "pay_check", "pass_buy_day", "base_exhaust_day", "guild_score", "_task_names_type", "cross", "cap_fingerprint", "guild_nodes", "score"]:
    print(k, json.dumps(gt[k], ensure_ascii=False))
