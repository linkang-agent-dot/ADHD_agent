"""X3 黑五 OAP 网页金砖累充回归 · 计算 → gt_<mode>.json（ground truth，HTML 只读它）。
用法：python compute.py [stage|full]   （先跑 query.py 同 mode）
口径全部见 口径统一.md；这里每个数只算一次。
"""
import sys, os, json, datetime as dt
from collections import defaultdict, Counter
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MODE = sys.argv[1] if len(sys.argv) > 1 else "stage"
sys.argv = [sys.argv[0], MODE]
from query import PARAMS

T = lambda s: dt.datetime.fromisoformat(s[:19])
S, E, P0 = T(PARAMS["S"]), T(PARAMS["E"]), T(PARAMS["P0"])
L = (E - S).days                                   # 活动窗天数（阶段版 7）
GPU = 105                                          # 1 美元 ≈ 105 金砖（网页 $0.99≈100 基础 +5% 赠送；用户口径）
TH = [100, 500, 1000, 3000, 5000, 10000, 15000, 20000, 40000, 60000, 80000, 100000]
RW = [5, 20, 25, 100, 200, 500, 750, 750, 3000, 4000, 4000, 4000]   # Pack__OapTopUp 131~142 → Reward 8260011~22（origin/master 核过）
PEAK_DAYS = {"2026-11-13", "2026-11-14", "2026-11-15", "2026-11-16"}  # 黑五 W1 福箱开场峰（与 双倍券/折扣券 口径一致），长基线剔除


def load(name):
    return json.load(open(os.path.join(HERE, "data", f"{MODE}_{name}.json"), encoding="utf-8"))["rows"]


def dkey(ts):  # 北京 08:00 日切
    return (T(ts) - dt.timedelta(hours=8)).date().isoformat()


# ---------- 1. 网页到账分类 ----------
GOLD_ONLY = {200: 0.99, 600: 4.99, 550: 4.99, 21000: 199.99}           # 只在 GoldPrice（金砖商城）出现
MONTH = {1000: 9.99, 5000: 49.99}                                       # 网页月卡（不计累充）
AMBIG = {1050: 9.99, 2100: 19.99, 5250: 49.99, 10500: 99.99}           # GoldPrice 与 WebPrice 同数同价
WEB_ONLY = {105, 210, 315, 420, 525, 840, 1365, 1575, 1890, 3150, 3675, 4200, 6300, 7875}  # 只在 WebPrice（游戏内礼包网页收银台）


def classify(r):
    g, p = r["g"], r["pay_price"]
    if g in MONTH and abs(p - MONTH[g]) < .001: return "month"
    if g in GOLD_ONLY and abs(p - GOLD_ONLY[g]) < .001: return "gold"
    if g in WEB_ONLY: return "gift"
    if g in AMBIG and abs(p - AMBIG[g]) < .001: return "gift" if r["paired"] else "gold"
    return "other"


web = load("web_rows")
for r in web:
    r["cls"] = classify(r); r["t"] = T(r["ts"]); r["d"] = dkey(r["ts"])
    r["val"] = int(round(r["pay_price"])) * 100 if r["cls"] == "gold" else 0   # = ResolveOapTopupValue（美元价取整×100，不含赠送）
cls_check = Counter((r["cls"], r["g"], r["paired"]) for r in web if r["t"] < E)
other = [r for r in web if r["cls"] == "other"]
false_pair = sum(1 for r in web if r["g"] in (550, 600) and r["paired"]) / max(1, sum(1 for r in web if r["g"] in (550, 600)))

# ---------- 2. 窗口 ----------
WIN = {"A": (S, E), "B1": (S - dt.timedelta(7), S), "B2": (S - dt.timedelta(14), S - dt.timedelta(7)),
       "B3": (P0, P0 + dt.timedelta(L)), "B4": (S - dt.timedelta(28), S)}
WLAB = {"A": f"活动窗 {S:%m-%d %H:%M}→{E:%m-%d %H:%M}（{L} 天）",
        "B1": "前一周 11-16→11-23（黑五 W1 福箱后半 + 双倍券首 2 天）",
        "B2": "前两周 11-09→11-16（万圣已结束；含黑五 W1 开场 11-13~16）",
        "B3": f"万圣同周期 {P0:%m-%d}→{(P0 + dt.timedelta(L)):%m-%d}（万圣第 11 天起，同为周一 08:00 开始；万圣无 OAP 累充）",
        "B4": "长基线 10-26→11-23（28 天，剔除 11-13~16 开场峰，按星期几加权日均）"}
DAYS_ALL = [(S - dt.timedelta(28) + dt.timedelta(i)).date().isoformat() for i in range(28 + L)]


def in_win(t, w):
    a, b = WIN[w]; return a <= t < b


# 日序列
daily = defaultdict(lambda: defaultdict(float))
dbuy = defaultdict(lambda: defaultdict(set))
for r in web:
    if r["t"] >= E or r["t"] < P0: continue
    daily[r["d"]][r["cls"]] += r["pay_price"]; daily[r["d"]][r["cls"] + "_n"] += 1
    dbuy[r["d"]][r["cls"]].add(r["user_id"])
for x in load("iap_daily"):
    daily[x["d"]]["iap"] = x["rev"]; daily[x["d"]]["iap_u"] = x["u"]
asset_chk = {x["d"]: x for x in load("asset_1700_check")}
series = []
for d in DAYS_ALL:
    if d >= E.date().isoformat(): break
    v = daily[d]
    series.append(dict(d=d, dow=dt.date.fromisoformat(d).strftime("%a"), gold=round(v["gold"], 2), gold_n=int(v["gold_n"]),
                       gold_u=len(dbuy[d]["gold"]), gift=round(v["gift"], 2), month=round(v["month"], 2), iap=round(v["iap"], 2),
                       iap_u=int(v["iap_u"]), web_charge_gold=(asset_chk.get(d) or {}).get("g"),
                       tmc_gold=sum(r["g"] for r in web if r["d"] == d and r["t"] < E)))


def win_daily_avg(w, key):
    """窗口日均；B4 = 剔除开场峰后按星期几加权（先各星期几平均，再 7 个取平均）"""
    a, b = WIN[w]
    ds = [x for x in series if a.date() <= dt.date.fromisoformat(x["d"]) < b.date()]
    if w != "B4":
        return sum(x[key] for x in ds) / len(ds), len(ds)
    ds = [x for x in ds if x["d"] not in PEAK_DAYS]
    byw = defaultdict(list)
    for x in ds: byw[x["dow"]].append(x[key])
    return sum(sum(v) / len(v) for v in byw.values()) / len(byw), len(ds)


# 人维度（窗口去重）
def users_in(w, cls):
    return {r["user_id"] for r in web if r["cls"] == cls and in_win(r["t"], w)}


uw = defaultdict(lambda: defaultdict(float))    # (user) -> {(w,iap)}
iap_user_day = load("user_win_0") + load("user_win_1")
for x in iap_user_day:
    t = dt.datetime.fromisoformat(x["d"] + " 08:00:00")
    for w in WIN:
        if w == "B4" and x["d"] in PEAK_DAYS: continue          # B4 人级同样剔开场峰
        if in_win(t, w): uw[x["user_id"]][(w, "iap")] += x["rev"]
for r in web:
    if r["t"] >= E: continue
    for w in WIN:
        if w == "B4" and r["d"] in PEAK_DAYS: continue
        if in_win(r["t"], w): uw[r["user_id"]][(w, r["cls"])] += r["pay_price"]


def payers(w):
    return {u for u, v in uw.items() if any(v.get((w, c), 0) > 0 for c in ("iap", "gift", "gold", "month"))}


WINDAYS = {w: (WIN[w][1] - WIN[w][0]).days for w in WIN}
WINDAYS["B4"] -= len(PEAK_DAYS)                                   # 人级 B4 = 24 天（剔峰，未做星期加权）
summary = {}
for w in WIN:
    m = {}
    for k in ("gold", "gift", "month", "iap"):
        m[k + "_daily"], m["ndays"] = win_daily_avg(w, k)
    m["nonoap_daily"] = m["gift_daily"] + m["iap_daily"]
    m["total_daily"] = m["nonoap_daily"] + m["gold_daily"] + m["month_daily"]
    m["gold_share"] = m["gold_daily"] / m["total_daily"]
    if w == "B4":   # 人数：4 个自然周（周一 08:00 切）各自去重后平均
        wk = []
        for i in range(4):
            a = S - dt.timedelta(28 - 7 * i); b = a + dt.timedelta(7)
            gu = {r["user_id"] for r in web if r["cls"] == "gold" and a <= r["t"] < b}
            pu = {r["user_id"] for r in web if a <= r["t"] < b} | {x["user_id"] for x in iap_user_day
                  if a <= dt.datetime.fromisoformat(x["d"] + " 08:00:00") < b}
            wk.append((len(gu), len(pu)))
        m["gold_buyers"] = sum(x[0] for x in wk) / 4; m["payers"] = sum(x[1] for x in wk) / 4
        m["gold_buyers_weeks"] = wk; m["gold_buy_rate"] = m["gold_buyers"] / m["payers"]
        m["gold_total"] = m["gold_daily"] * 7; m["note"] = "人数=4 个自然周各自去重后平均；金额=星期加权日均×7"
        m["arpu"] = m["gold_total"] / m["payers"]; m["arppu"] = m["gold_total"] / m["gold_buyers"]
    else:
        m["gold_buyers"] = len(users_in(w, "gold")); m["payers"] = len(payers(w))
        m["gold_buy_rate"] = m["gold_buyers"] / m["payers"]
        m["gold_total"] = sum(r["pay_price"] for r in web if r["cls"] == "gold" and in_win(r["t"], w))
        m["gold_orders"] = sum(1 for r in web if r["cls"] == "gold" and in_win(r["t"], w))
        m["gift_total"] = sum(r["pay_price"] for r in web if r["cls"] == "gift" and in_win(r["t"], w))
        m["webcharge_all_total"] = sum(r["pay_price"] for r in web if r["cls"] in ("gold", "gift", "month") and in_win(r["t"], w))
        per = Counter(); cnt = Counter()
        for r in web:
            if r["cls"] == "gold" and in_win(r["t"], w): per[r["user_id"]] += r["pay_price"]; cnt[r["user_id"]] += 1
        m["arpu"] = m["gold_total"] / m["payers"]; m["arppu"] = m["gold_total"] / m["gold_buyers"]
        m["repeat"] = sum(1 for v in cnt.values() if v > 1) / len(cnt); m["max_user"] = max(per.values())
    summary[w] = m

# 抬升系数 + 净增
A = summary["A"]
net = {}
for b in ("B1", "B2", "B3", "B4"):
    B = summary[b]
    k = A["nonoap_daily"] / B["nonoap_daily"]
    k_iap = A["iap_daily"] / B["iap_daily"]
    exp_daily = B["gold_daily"] * k
    net[b] = dict(k=k, k_iap_only=k_iap, base_daily=B["gold_daily"], exp_daily=exp_daily, act_daily=A["gold_daily"],
                  raw_net_daily=A["gold_daily"] - B["gold_daily"], net_daily=A["gold_daily"] - exp_daily,
                  net_total=(A["gold_daily"] - exp_daily) * L, raw_net_total=(A["gold_daily"] - B["gold_daily"]) * L,
                  lift_raw=A["gold_daily"] / B["gold_daily"] - 1, lift_adj=A["gold_daily"] / exp_daily - 1,
                  net_daily_iapk=A["gold_daily"] - B["gold_daily"] * k_iap)

# ---------- 3. R 级（11-22 官方快照，缺的按段前终身真金固定档兜底） ----------
RL = {x["user_id"]: x["rlevel"] for x in load("rlevel")}
LIFE = {x["user_id"]: x["iap"] + x["web"] for x in load("lifetime")}
RMAP = {"chaoR": "超R", "daR": "大R", "zhongR": "中R", "xiaoR": "小R"}


def rlevel(u):
    if u in RL: return RMAP.get(RL[u], RL[u]), "官方"
    v = LIFE.get(u, 0)
    lv = "超R" if v >= 1000 else "大R" if v >= 200 else "中R" if v >= 50 else "小R" if v > 0 else "非R/新"
    return lv, "兜底"


RORDER = ["超R", "大R", "中R", "小R", "非R/新"]

# ---------- 4. DID：两窗都真金付费的人，网页金砖买家 vs 非买家，游戏内真金（非TOKEN订单+网页礼包）日均倍数 ----------
did = {}
for b in ("B1", "B2", "B3", "B4"):
    pa, pb = payers("A"), payers(b)
    pop = pa & pb
    g = {"W": [], "N": []}
    for u in pop:
        g["W" if uw[u].get(("A", "gold"), 0) > 0 else "N"].append(u)
    res = {}
    for grp, us in g.items():
        ing_a = sum(uw[u].get(("A", "iap"), 0) + uw[u].get(("A", "gift"), 0) for u in us) / WINDAYS["A"]
        ing_b = sum(uw[u].get((b, "iap"), 0) + uw[u].get((b, "gift"), 0) for u in us) / WINDAYS[b]
        gold_a = sum(uw[u].get(("A", "gold"), 0) for u in us) / WINDAYS["A"]
        gold_b = sum(uw[u].get((b, "gold"), 0) for u in us) / WINDAYS[b]
        res[grp] = dict(n=len(us), ingame_a=ing_a, ingame_b=ing_b, r_ingame=ing_a / ing_b if ing_b else None,
                        gold_a=gold_a, gold_b=gold_b, total_a=ing_a + gold_a, total_b=ing_b + gold_b,
                        r_total=(ing_a + gold_a) / (ing_b + gold_b) if ing_b + gold_b else None)
    W, N = res["W"], res["N"]
    exp_ing = W["ingame_b"] * N["r_ingame"]
    shift_daily = max(0.0, exp_ing - W["ingame_a"])
    # W 拆：基线也买过金砖（老） vs 基线没买过（新）
    sub = {}
    for name, cond in (("W_老网页买家", lambda u: uw[u].get((b, "gold"), 0) > 0), ("W_新网页买家", lambda u: uw[u].get((b, "gold"), 0) == 0)):
        us = [u for u in g["W"] if cond(u)]
        ia = sum(uw[u].get(("A", "iap"), 0) + uw[u].get(("A", "gift"), 0) for u in us) / WINDAYS["A"]
        ib = sum(uw[u].get((b, "iap"), 0) + uw[u].get((b, "gift"), 0) for u in us) / WINDAYS[b]
        ga = sum(uw[u].get(("A", "gold"), 0) for u in us) / WINDAYS["A"]
        gb = sum(uw[u].get((b, "gold"), 0) for u in us) / WINDAYS[b]
        sub[name] = dict(n=len(us), ingame_a=ia, ingame_b=ib, r_ingame=ia / ib if ib else None, gold_a=ga, gold_b=gb,
                         shift_daily=max(0.0, ib * N["r_ingame"] - ia))
    # 按 R 分层（只取负向格 = 最坏情形）
    byr = {}
    for lv in RORDER:
        wu = [u for u in g["W"] if rlevel(u)[0] == lv]; nu = [u for u in g["N"] if rlevel(u)[0] == lv]
        def agg(us, w, d):
            return sum(uw[u].get((w, "iap"), 0) + uw[u].get((w, "gift"), 0) for u in us) / d
        wa, wb, na, nb = agg(wu, "A", WINDAYS["A"]), agg(wu, b, WINDAYS[b]), agg(nu, "A", WINDAYS["A"]), agg(nu, b, WINDAYS[b])
        rn = na / nb if nb else None; rw = wa / wb if wb else None
        byr[lv] = dict(nW=len(wu), nN=len(nu), rW=rw, rN=rn, shift_daily=max(0.0, wb * rn - wa) if (rn and wb) else 0.0)
    did[b] = dict(pop=len(pop), W=W, N=N, W_net_daily_did=W["total_a"] - W["total_b"] * N["r_total"], expected_ingame_W=exp_ing, shift_daily=shift_daily, shift_total=shift_daily * L,
                  sub=sub, byR=byr, shift_worst_daily=sum(x["shift_daily"] for x in byr.values()),
                  W_total_lift_vs_N=(W["r_total"] / N["r_total"] - 1) if W["r_total"] and N["r_total"] else None)

# ---------- 5. 进度 / 档位 / 返利 ----------
def progress(w=None, t0=None, t1=None):
    p = defaultdict(int)
    for r in web:
        if r["cls"] != "gold": continue
        if w and not in_win(r["t"], w): continue
        if t0 and r["t"] < t0: continue
        if t1 and r["t"] >= t1: continue
        p[r["user_id"]] += r["val"]
    return p


def tier(p): return sum(1 for t in TH if p >= t)
def due(p): return sum(rw for t, rw in zip(TH, RW) if p >= t)


progA = progress("A")
funnel = {}
for w in ("A", "B1", "B2", "B3"):
    pr = progress(w)
    funnel[w] = [sum(1 for v in pr.values() if v >= t) for t in TH]
# B4 自然到达：4 个自然周各算再平均
wk = []
for i in range(4):
    a = S - dt.timedelta(28 - 7 * i)
    pr = progress(t0=a, t1=a + dt.timedelta(7)); wk.append([sum(1 for v in pr.values() if v >= t) for t in TH])
funnel["B4"] = [sum(x[i] for x in wk) / 4 for i in range(len(TH))]
funnel["B4_weeks"] = wk

# 分 R 漏斗（活动窗；基线窗同一 R 口径）
funnel_r = {}
for w in ("A", "B1", "B2", "B3"):
    pr = progress(w); fr = {}
    for lv in RORDER:
        vs = [v for u, v in pr.items() if rlevel(u)[0] == lv]
        fr[lv] = dict(buyers=len(vs), reach=[sum(1 for v in vs if v >= t) for t in TH], gold_usd=None,
                      payers=sum(1 for u in payers(w) if rlevel(u)[0] == lv))
    funnel_r[w] = fr
for w in ("A", "B1", "B2", "B3"):
    for lv in RORDER:
        funnel_r[w][lv]["gold_usd"] = sum(r["pay_price"] for r in web if r["cls"] == "gold" and in_win(r["t"], w) and rlevel(r["user_id"])[0] == lv)
# 超R 拉深：超R 人数基数（窗口真金付费的超R）+ 各窗 ≥$600/$800/$1000 到达 + 条件转化
deep = {}
for w in ("A", "B1", "B2", "B3"):
    pr = progress(w)
    sup_pay = [u for u in payers(w) if rlevel(u)[0] == "超R"]
    sup = [pr.get(u, 0) for u in sup_pay]
    reach = {t: sum(1 for v in sup if v >= t) for t in (20000, 40000, 60000, 80000, 100000)}
    deep[w] = dict(super_payers=len(sup_pay), super_gold_buyers=sum(1 for v in sup if v > 0), reach=reach,
                   conv_60_80=reach[80000] / reach[60000] if reach[60000] else None,
                   conv_80_100=reach[100000] / reach[80000] if reach[80000] else None,
                   super_gold_usd=sum(uw[u].get((w, "gold"), 0) for u in sup_pay),
                   super_total_usd=sum(sum(uw[u].get((w, c), 0) for c in ("iap", "gift", "gold", "month")) for u in sup_pay))
# 门槛堆积：落在 [T, 1.1T) 的人数 ÷ 落在 [0.9T, T) 的人数（>1 = 过线就停 / 被门槛拉过去）
bunch = {}
for w in ("A", "B1", "B2", "B3"):
    pr = progress(w); bunch[w] = {}
    for t in (1000, 5000, 10000, 20000, 40000, 60000, 100000):
        above = sum(1 for v in pr.values() if t <= v < 1.1 * t); below = sum(1 for v in pr.values() if 0.9 * t <= v < t)
        bunch[w][t] = dict(above=above, below=below)

# 返利：应返（活动窗进度）、已领（到数据最新）、对账（进度到数据最新 vs 已领）
reb = load("rebate_rows")
got = defaultdict(list); claw = []
for x in reb:
    if x["reason_id"] == "oap_topup_deliver" and x["change_type"] == "1": got[x["user_id"]].append(x["c"])
    elif x["reason_id"] == "oap_topup_refund_recycle": claw.append(x)
data_max = max(r["t"] for r in web)
reb_max = max(T(x["ts"]) for x in reb)
prog_now = progress(t0=S)                             # 窗口起 → 数据最新（对账用）
due_stage = {u: due(p) for u, p in progA.items()}
recon = Counter(); over = []; dup_bad = []
allu = set(got) | set(prog_now)
for u in allu:
    p = prog_now.get(u, 0); d_list = [rw for t, rw in zip(TH, RW) if p >= t]
    extra = Counter(got.get(u, [])) - Counter(d_list); left = Counter(d_list) - Counter(got.get(u, []))
    if extra: recon["OVER"] += 1; over.append(dict(user=u, prog=p, got=got[u], due=d_list))
    elif left and u in got: recon["PARTIAL"] += 1
    elif left: recon["UNCLAIMED"] += 1
    elif u in got: recon["OK"] += 1
claimed_gold = sum(map(sum, got.values()))
claimed_stage = sum(x["c"] for x in reb if x["reason_id"] == "oap_topup_deliver" and T(x["ts"]) < E)
rebate = dict(due_gold=sum(due_stage.values()), due_users=sum(1 for v in due_stage.values() if v > 0),
              due_usd=sum(due_stage.values()) / GPU, claimed_gold_now=claimed_gold, claimed_users_now=len(got),
              claimed_usd_now=claimed_gold / GPU, claimed_gold_before_E=claimed_stage,
              due_gold_now=sum(due(p) for p in prog_now.values()), recon=dict(recon), over=over[:20], refund_recycle_rows=len(claw),
              data_max=str(data_max), rebate_data_max=str(reb_max),
              claimed_usd_before_E=claimed_stage / GPU,
              due_usd_per_user=sum(due_stage.values()) / GPU / max(1, sum(1 for v in due_stage.values() if v > 0)),
              rate_of_gold=sum(due_stage.values()) / GPU / A["gold_daily"] / L)
for b in net:
    net[b]["per_due_usd"] = net[b]["net_total"] / rebate["due_usd"]
    net[b]["after_shift_total"] = net[b]["net_total"] - did[b]["shift_total"]
    net[b]["after_shift_daily"] = net[b]["net_daily"] - did[b]["shift_daily"]
    net[b]["after_shift_per_due_usd"] = net[b]["after_shift_total"] / rebate["due_usd"]
    net[b]["per_claimed_usd"] = net[b]["net_total"] / (rebate["claimed_gold_before_E"] / GPU)   # 窗口内已领（同窗）

# ---------- 6. 事故：11-23 08:00~15:00 活动未启用 ----------
def slot(day, h0=8, h1=15, cls="gold"):
    a = dt.datetime.fromisoformat(f"{day} {h0:02d}:00:00"); b = dt.datetime.fromisoformat(f"{day} {h1:02d}:00:00")
    rs = [r for r in web if r["cls"] == cls and a <= r["t"] < b]
    return dict(orders=len(rs), buyers=len({r["user_id"] for r in rs}), usd=round(sum(r["pay_price"] for r in rs), 2))
inc = {d: dict(pre=slot(d), post=slot(d, 15, 24)) for d in ("2026-10-26", "2026-11-02", "2026-11-09", "2026-11-16", "2026-11-23")}
pre_cut = dt.datetime(2026, 11, 23, 15)
pre_prog = progress(t0=S, t1=pre_cut)
pre_users = [u for u, p in pre_prog.items() if p >= TH[0]]
pre_only = [u for u in pre_users if prog_now.get(u, 0) == pre_prog[u]]
pre_due = sum(due(pre_prog[u]) for u in pre_users)
pre_claimed_users = [u for u in pre_users if Counter(got.get(u, [])) >= Counter([rw for t, rw in zip(TH, RW) if pre_prog[u] >= t])]
incident = dict(slots=inc, pre_users=len(pre_users), pre_only_users=len(pre_only), pre_due_gold=pre_due,
                pre_users_claimed_full=len(pre_claimed_users),
                pre_only_claimed_any=sum(1 for u in pre_only if u in got))

# ---------- 7. 有 vs 基线（大白话表，主基线 B4，区间给 B1~B4） ----------
gt = dict(mode=MODE, params=PARAMS, L=L, GPU=GPU, TH=TH, RW=RW, win_labels=WLAB, windays=WINDAYS,
          cls_check={f"{k[0]}|{k[1]}|{k[2]}": v for k, v in sorted(cls_check.items())}, other_rows=len(other), gold_false_pair_rate=false_pair,
          series=series, summary=summary, net=net, did=did, funnel=funnel, funnel_r=funnel_r, deep=deep, bunch=bunch,
          rebate=rebate, incident=incident,
          rl_source=Counter(rlevel(u)[1] for u in progA), rl_buyers=Counter(rlevel(u)[0] for u in progA),
          generated=dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
json.dump(gt, open(os.path.join(HERE, f"gt_{MODE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

# ---------- 控制台摘要 ----------
print(f"数据到 {data_max}；返利到 {reb_max}；other 行 {len(other)}；纯金砖误配对率 {false_pair:.2%}")
for w in WIN:
    m = summary[w]
    print(w, f"金砖日均 ${m['gold_daily']:,.0f} 礼包日均 ${m['gift_daily']:,.0f} 月卡 ${m['month_daily']:,.0f} IAP日均 ${m['iap_daily']:,.0f} 占比 {m['gold_share']:.1%}",
          {k: m[k] for k in m if k in ("gold_buyers", "payers", "gold_buy_rate", "gold_buyers_week_avg", "ndays")})
for b, x in net.items():
    print(b, f"k={x['k']:.3f} 基线日均 ${x['base_daily']:,.0f} 期望 ${x['exp_daily']:,.0f} 实际 ${x['act_daily']:,.0f} 净增日均 ${x['net_daily']:,.0f} 总 ${x['net_total']:,.0f} 原始+{x['lift_raw']:.1%} 调整+{x['lift_adj']:.1%} | 挤压 ${did[b]['shift_total']:,.0f} 扣后 ${x['after_shift_total']:,.0f} 每$1返利 {x['per_due_usd']:.2f}/{x['after_shift_per_due_usd']:.2f}")
for b, x in did.items():
    print("DID", b, x["pop"], {g: (x[g]["n"], round(x[g]["r_ingame"] or 0, 3), round(x[g]["r_total"] or 0, 3)) for g in ("W", "N")},
          {k: (v["n"], round(v["r_ingame"] or 0, 3), round(v["shift_daily"])) for k, v in x["sub"].items()}, "worst", round(x["shift_worst_daily"]))
print("rebate", {k: v for k, v in rebate.items() if k not in ("over",)})
for w in funnel: print("funnel", w, funnel[w] if w != "B4_weeks" else "")
print("deep", json.dumps(deep, ensure_ascii=False, default=str))
print("incident", json.dumps(incident, ensure_ascii=False))
print("RL", gt["rl_source"], gt["rl_buyers"])
