# -*- coding: utf-8 -*-
"""extra_raw.json + box3_raw.json → extra_agg.json：抢购对比 / 两条皮肤路径合看 / 10-23~25 增量拆解。"""
import json, os, sys, io, subprocess
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
X = json.load(open(os.path.join(HERE, "extra_raw.json"), encoding="utf-8"))
B = json.load(open(os.path.join(HERE, "box3_raw.json"), encoding="utf-8"))
txt = subprocess.check_output(["git", "-C", r"C:\x3-project", "show", "origin/dev_festival:gdconfig/tsv/Pack__Pack.tsv"]).decode("utf-8", "replace")
pname = {r[0]: r[2] for r in (l.split("\t") for l in txt.split("\n")) if len(r) > 2 and r[0].isdigit()}
agg = {}
# ① 抢购：按档位序号对齐（三次 9 档同构，820x01..820x12）
TIER = ["钻500·加速", "$4.99·钥匙25", "$19.99·罗盘50", "$49.99·信物25", "$99.99·钥匙500", "$99.99·罗盘250", "$19.99·玫瑰50", "$19.99·美酒25", "$99.99·玫瑰200"]
PACKS = {"周年W1抢购": [211126,211130,211131,211132,211133,211143,211151,211152,211153],
         "周年W3抢购": [211134,211138,211139,211140,211141,211144,211148,211149,211150],
         "万圣A抢购": [211154,211155,211156,211157,211158,211159,211160,211161,211162]}
fs = {}
for k, v in X["flashsale"].items():
    by = defaultdict(lambda: dict(rev=0.0, u=0, n=0)); days = defaultdict(float)
    for r in v["sku"]:
        p = int(r["iap_id"]); by[p]["rev"] += float(r["rev"]); by[p]["u"] += int(r["u"]); by[p]["n"] += int(r["n"]); days[r["d"]] += float(r["rev"])
    payers = int(v["den"]["payers"]); rev = float(v["tot"]["rev"] or 0); u = int(v["tot"]["u"])
    fs[k] = dict(win=v["win"], n_srv=v["n_srv"], rev=round(rev, 2), buyers=u, payers=payers, payrate=round(u / payers, 4),
                 arpu=round(rev / payers, 2), arppu=round(rev / u, 2) if u else 0, days={d: round(x, 2) for d, x in sorted(days.items())},
                 tiers=[dict(tier=TIER[i], pack=p, **{kk: round(vv, 2) if isinstance(vv, float) else vv for kk, vv in by[p].items()}) for i, p in enumerate(PACKS[k])])
    print(k, fs[k]["rev"], u, payers, fs[k]["payrate"], fs[k]["days"])
    for t in fs[k]["tiers"]: print("   ", t)
agg["flashsale"] = fs
# ② 万圣挚礼累充：每人累计，过 $800 的 UTC 日；和福箱本服榜得主合看
per = defaultdict(lambda: dict(total=0.0, sid=None, days={}))
for r in X["recharge"]["rows"]:
    p = per[r["user_id"]]; p["days"][r["d"]] = p["days"].get(r["d"], 0) + float(r["rev"]); p["sid"] = r["sid"]
cross = {}
for uid, p in per.items():
    c = 0.0
    for d in sorted(p["days"]):
        c += p["days"][d]
        if c >= 799.5 and uid not in cross: cross[uid] = d   # 积分 = round(price×10)，$799.55 已能领（见累充超R转化 README）
    p["total"] = c
hw = B["万圣·夜玫瑰"]
box_sp = {r["user_id"]: r["total"] for r in hw["buy"]}
q = sorted([o for o in hw["opens"] if o["opens"] >= 2500], key=lambda o: -o["opens"])
by_srv = defaultdict(list)
for o in q: by_srv[o["sid"]].append(o)
local = {o["user_id"] for l in by_srv.values() for o in sorted(l, key=lambda o: -o["opens"])[:3]}
crossers = set(cross)
cross_by_day = defaultdict(int)
for d in cross.values(): cross_by_day[d] += 1
both = local & crossers
cr_box = sum(box_sp.get(u, 0) for u in crossers); cr_fest = sum(per[u]["total"] for u in crossers)
p1 = B["周年池1·凌霜"]; p1_5000 = {o["user_id"] for o in p1["opens"] if o["opens"] >= 5000}
agg["skin"] = dict(
    anniv_5000=len(p1_5000),
    hw_local=len(local), hw_recharge=len(crossers), hw_both=len(both), hw_union=len(local | crossers),
    hw_recharge_only=len(crossers - local), hw_local_only=len(local - crossers),
    recharge_cross_by_day=dict(sorted(cross_by_day.items())),
    recharge_box_spend=round(cr_box, 2), recharge_fest_spend=round(cr_fest, 2),
    recharge_box_share=round(cr_box / cr_fest, 4) if cr_fest else 0,
    recharge_nobox=sum(1 for u in crossers if box_sp.get(u, 0) == 0),
    near_500_799=sum(1 for p in per.values() if 500 <= p["total"] < 799.5),
)
print("skin", agg["skin"])
# ③ 10-23~25 增量：对 10-20~22 日均，按归类
fest = set(X["jump"]["festival_ids"])
sys.path.insert(0, "C:/ADHD_agent/skills/x3-festival-monitor"); import x3_halloween_daily as H
t = defaultdict(lambda: defaultdict(float))
for r in X["jump"]["rows"]: t[str(r["iap_id"])][r["d"]] += float(r["rev"])
B3 = ["2026-10-20", "2026-10-21", "2026-10-22"]; J3 = ["2026-10-23", "2026-10-24", "2026-10-25"]
def mod_of(i):
    if i in fest: return "节日·" + H.PACK_OVERRIDE.get(i, "其他节日礼包")
    return "非节日"
cat = defaultdict(lambda: dict(base=0.0, **{d: 0.0 for d in J3}))
top_nonfest = []
for i, dd in t.items():
    m = mod_of(i); b = sum(dd[d] for d in B3) / 3
    cat[m]["base"] += b
    for d in J3: cat[m][d] += dd[d]
    if m == "非节日": top_nonfest.append((sum(dd[d] for d in J3) - 3 * b, i, pname.get(i, "?")))
rows = []
for m, v in cat.items():
    inc = sum(v[d] for d in J3) - 3 * v["base"]
    rows.append(dict(module=m, base=round(v["base"], 2), **{d: round(v[d], 2) for d in J3}, inc=round(inc, 2)))
rows.sort(key=lambda r: -r["inc"])
top_nonfest.sort(reverse=True)
agg["jump"] = dict(rows=rows, daily={r["d"]: dict(payers=int(r["payers"]), rev=round(float(r["rev"]), 2)) for r in X["jump"]["daily"]},
                   top_nonfest=[dict(inc=round(a, 2), pack=i, name=n) for a, i, n in top_nonfest[:8]])
for r in rows[:16]: print(r)
print(agg["jump"]["daily"]); print(agg["jump"]["top_nonfest"])
json.dump(agg, open(os.path.join(HERE, "extra_agg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ===== v3 复检修正（extra2_raw.json）=====
Y = json.load(open(os.path.join(HERE, "extra2_raw.json"), encoding="utf-8"))
# ① 抢购各档改成去重买家；W1 改真实部署口径（每服 1 天）
def dist(rows): return {str(r["iap_id"]): (int(r["u"]), float(r["rev"])) for r in rows}
fix = {"周年W1抢购": dist(Y["w1_sku"]), "周年W3抢购": dist(Y["w3_sku"]), "万圣A抢购": dist(Y["ha_sku"])}
for k, dmap in fix.items():
    for t in agg["flashsale"][k]["tiers"]:
        u, r = dmap.get(str(t["pack"]), (0, 0.0)); t["u"] = u; t["rev"] = round(r, 2)
w1 = agg["flashsale"]["周年W1抢购"]
w1["payers"] = int(Y["w1_den"]["payers"]); w1["buyers"] = int(Y["w1_tot"]["u"]); w1["rev"] = round(float(Y["w1_tot"]["rev"]), 2)
w1["payrate"] = round(w1["buyers"] / w1["payers"], 4); w1["arpu"] = round(w1["rev"] / w1["payers"], 2); w1["arppu"] = round(w1["rev"] / w1["buyers"], 2)
w1["win_note"] = "09-11 灰度 10 服 / 09-12 其余 86 服（每服只开 1 天）"
w1["win"] = ["2026-09-11 00:00:00", "2026-09-12 23:59:59"]; w1["n_srv"] = 96
agg["flashsale"]["周年W3抢购"]["win_note"] = "09-26~27 · 94 服（每服 2 天）"
agg["flashsale"]["万圣A抢购"]["win_note"] = "10-24~25 · 102 服（每服 2 天）"
for k in agg["flashsale"]:
    f = agg["flashsale"][k]
    for t in f["tiers"]: t["payrate"] = round(t["u"] / f["payers"], 4); t["arpu"] = round(t["rev"] / f["payers"], 2)
# ② $99.99 钥匙档买家是不是福箱冲榜人群（开箱 ≥2500 次）
pool_of = {"周年W1抢购": "周年池1·凌霜", "周年W3抢购": "周年池2·柳柳", "万圣A抢购": "万圣·夜玫瑰"}
kb = {}
for k, uids in Y["key_buyers"].items():
    ops = {o["user_id"]: o["opens"] for o in B[pool_of[k]]["opens"]}
    q = {u for u, n in ops.items() if n >= 2500}
    kb[k] = dict(buyers=len(uids), in_2500=sum(1 for u in uids if u in q), qualified=len(q),
                 in_local=sum(1 for u in uids if u in local) if k == "万圣A抢购" else None,
                 in_recharge800=sum(1 for u in uids if u in crossers) if k == "万圣A抢购" else None)
agg["flashsale_key"] = kb
print("key buyers", kb)
# ③ 增量表：全部行 + 每日去重买家 / 付费率 / ARPU
mod_users = defaultdict(lambda: defaultdict(set))
for r in Y["daily_user_iap"]:
    mod_users[mod_of(str(r["iap_id"]))][r["d"]].add(r["user_id"])
for row in agg["jump"]["rows"]:
    mu = mod_users[row["module"]]
    row["buyers"] = {d: len(mu[d]) for d in B3 + J3}
    row["base_buyers"] = round(sum(len(mu[d]) for d in B3) / 3, 1)
agg["jump"]["payers_base"] = round(sum(agg["jump"]["daily"][d]["payers"] for d in B3) / 3, 1)
# ④ 10-23 当天过 $800 的人当天花费
cr23 = [u for u, d in cross.items() if d == "2026-10-23"]
agg["skin"]["cross_1023_spend"] = round(sum(per[u]["days"].get("2026-10-23", 0) for u in cr23), 2)
agg["skin"]["whitelist_1023"] = round(sum(p["days"].get("2026-10-23", 0) for p in per.values()), 2)
print("1023", agg["skin"]["cross_1023_spend"], agg["skin"]["whitelist_1023"])
json.dump(agg, open(os.path.join(HERE, "extra_agg.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
