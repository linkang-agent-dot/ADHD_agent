"""钓鱼3749 整期投放总账（11-10 20:00 总收口，Claude）。

口径：全部礼包内容、BP、拼图、每日补给、每日豪礼都从 !5327 工作树 TSV 现读（tip 写进输出），
钓鱼本身的鱼币产出用 等级返还曲线_1130/tiered_rewards.json 的逐条模拟累计值（脚本先核对它的三目标分档表 == 现行 OrderRule 19~58，
不一致直接报错）。BP 等级 = 常规任务积分情景 + 20×耗饵（同 spend_to_coins.py）。
鱼币 = 普通鱼 Point × 竿倍率 + 三目标币 + 每日补给币；1 鱼币 = $0.048。福箱标尺取 直接鱼币重算_1038 的同预算勋章数。
用法：python -X utf8 season_total.py [tsv目录]  → 输出 season_total.json
"""
import io, os, sys, json, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__))
TSV = sys.argv[1] if len(sys.argv) > 1 else r"C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv"
COIN_USD, BAIT = 0.048, 9201070
PRICE = {}

def load(t):
    L = io.open(os.path.join(TSV, t + ".tsv"), encoding="utf-8").read().split("\n")
    hi = max(j for j, l in enumerate(L[:150]) if l.split("\t")[0] in ("ID", "Id"))
    H = L[hi].split("\t"); out = []
    for l in L[hi + 1:]:
        if not l.strip(): continue
        r = l.split("\t"); r += [""] * (len(H) - len(r)); d = {}
        for h, v in zip(H, r):
            if h and h not in d: d[h] = v
        out.append(d)
    return out

RW = collections.defaultdict(list)
for r in load("Reward__Reward"): RW[r["RewardID"]].append((int(r["ItemID"]), int(r["MinNum"] or 0)))
def item(g, it): return sum(n for i, n in RW.get(str(g), []) if i == it)
DOLLAR = {r["Id"]: int(r["Dollar"]) / 100 for r in load("Pack__PackPrice")}
PACK = {r["ID"]: r for r in load("Pack__Pack")}
def pack(pid):
    p = PACK[str(pid)]; return DOLLAR[p["Price"]], item(p["Content"], BAIT), p["Content"]

# ---- 核对模拟用的分档表 == 现行配置
tr = json.load(open(os.path.join(HERE, "..", "等级返还曲线_1130", "tiered_rewards.json"), encoding="utf-8"))
rules = [r for r in load("ActvFishingGameOrderRule__ActvFishingGameOrderRule") if r["RuleKind"] in ("TARGET_HIT_REWARD", "TARGET_COMPLETE_REWARD") and r["OrderQuality"] in "123" and r["OrderQuality"]]
def cfg_val(kind, q, lv):
    c = [r for r in rules if r["RuleKind"] == kind and int(r["OrderQuality"]) == q and int(r["MatchCount"]) <= lv]
    r = max(c, key=lambda r: int(r["MatchCount"])); return json.loads(r["RewardOutcomeJson"].strip('"').replace('""', '"'))[0]["count"]
for L in range(1, 9):
    for q in (1, 2, 3):
        assert tuple(tr["table"][f"{L}-{q}"]) == (cfg_val("TARGET_HIT_REWARD", q, L), cfg_val("TARGET_COMPLETE_REWARD", q, L)), (L, q)
ROD_BP = {int(r["Level"]): int(r["ScoreBonusBp"]) for r in load("ActvFishingGameRod__ActvFishingGameRod")}

CUM = [(0, [0.0, 0.0, 0.0])] + sorted((int(n), v) for n, v in tr["cumulative"].items())
def at(n):
    for (n0, v0), (n1, v1) in zip(CUM, CUM[1:]):
        if n <= n1:
            t = (n - n0) / (n1 - n0); return [a + (b - a) * t for a, b in zip(v0, v1)]
    (n0, v0), (n1, v1) = CUM[-2], CUM[-1]; t = (n - n1) / (n1 - n0)
    return [b + (b - a) * t for a, b in zip(v0, v1)]

# ---- BP（现读）
bp = sorted([r for r in load("ActvBattlePassScore__BattlePassScoreReward") if r["Group"] == "9230"], key=lambda r: int(r["Level"]))
TH, acc = [], 0
for r in bp: TH.append(acc); acc += int(r["Count"])
BPB = {k: [] for k in ("FreeReward", "AdvanceReward", "SuperReward")}
for k in BPB:
    s = 0
    for r in bp: s += item(r[k], BAIT); BPB[k].append(s)
def bp_lv(score): return max(i + 1 for i, t in enumerate(TH) if score >= t)

# ---- 每日补给 / 拼图 / 豪礼（现读）
sup = [r for r in load("ActvTask__ActvTask") if r["ContentID"] == "34304"]
SUP_COIN_DAY = sum(item(r["Reward"], 9201077) for r in sup); SUP_BAIT_DAY = sum(item(r["Reward"], BAIT) for r in sup)
pz_task = [r for r in load("ActvPuzzle__ActvPuzzleTask") if r["Group"] == "117"]
pz_rw = [r for r in load("ActvPuzzle__ActvPuzzleReward") if r["Group"] == "1117"]
PZ_ALL = sum(item(r["Reward"], BAIT) for r in pz_task) + sum(item(r["RewardID"], BAIT) for r in pz_rw)
PZ_FREE = PZ_ALL - sum(item(r["Reward"], BAIT) for r in pz_task if r["TaskType"] == "901") - 4  # 付费格 + 全亮奖饵（缺 1 格不全亮）
# 每日豪礼 10072112：用户 11-11 取消（e8 在 !5327 下线），不再计入；配置里还在也按 0 算
DAILY_GIFT_CANCELLED = True
_kt = [r for r in load("ActvKVKTask__ActvKvkTask") if r["ID"] == "130"]
DAILY_GIFT_CFG = item(_kt[0]["Reward"], BAIT) if _kt else 0
DAILY_GIFT = 0 if DAILY_GIFT_CANCELLED else DAILY_GIFT_CFG

ROD = {"免费竿": (0, 0, 0), "×5竿$4.99": (4.99, pack(4903086)[1], ROD_BP[2]),
       "全购$49.99": (49.99, pack(4903086)[1] + pack(4903087)[1] + pack(4903088)[1], ROD_BP[6])}

def season(reg, rod, adv, sup_, bait_packs, buy_days, paid):
    cost_rod, rod_bait, bonus = ROD[rod]
    n = 200.0
    for _ in range(80):
        p, t, fc = at(n)
        lv = bp_lv(reg + 20 * n)
        b = SUP_BAIT_DAY * 7 + BPB["FreeReward"][lv - 1] + (BPB["AdvanceReward"][lv - 1] if adv else 0) \
            + (BPB["SuperReward"][lv - 1] if sup_ else 0) + bait_packs + rod_bait + (PZ_ALL if paid else PZ_FREE) \
            + DAILY_GIFT * buy_days + fc
        n = 0.5 * n + 0.5 * b
    p, t, fc = at(n)
    fish_coin = p * (1 + bonus / 1e4) + t
    lvl = max(int(r["Level"]) for r in load("ActvFishingGameLevel__ActvFishingGameLevel") if int(r["FarmID"]) == 21760002 and int(r["ExpThreshold"]) <= n)
    return {"bait": round(n), "fish_level": lvl, "bp_lv": bp_lv(reg + 20 * n), "fish_coin": round(fish_coin),
            "supply_coin": SUP_COIN_DAY * 7, "coins": round(fish_coin + SUP_COIN_DAY * 7)}

FUKU = {"免费": 72.25, "小额": 525.996, "一般": 7833.46, "最优": 7833.46}  # 直接鱼币重算_1038 同预算勋章（$0 / $14.97 / $169.79）
REG = 16870
paths = {}
c = season(REG, "免费竿", 0, 0, 0, 0, False); paths["免费"] = dict(c, cost=0.0, buy="不花钱")
c = season(REG, "×5竿$4.99", 1, 0, 0, 2, True); paths["小额"] = dict(c, cost=14.98, buy="×5竿 $4.99 + 高级BP $9.99")
gen_packs = pack(4903079)[1] + pack(4903081)[1]
c = season(REG, "全购$49.99", 1, 1, gen_packs, 5, True)
paths["一般"] = dict(c, cost=round(49.99 + 9.99 + 19.99 + 19.99 + 99.99, 2), buy="鱼竿一键全购 $49.99 + 高级BP $9.99 + 至尊BP $19.99 + 补给 $19.99 + 补给 $99.99")
opt_ids = [4903063, 4903064, 4903065, 4903066, 4903067, 4903068]
# 成就礼包：用户 11-11「ROI 大概是普通锚点的 1.5 倍」⇒ 饵 = 补给礼包 5 饵/$ × 1.5 = 7.5 饵/$（四舍五入）；钻石/VIP/助力不动（已 = 锚点 1×）。
# 配置还没改时按新值算（ACH_NEW），配置改完后 cfg 与新值一致，结果不变。
ACH_IDS = [4903063, 4903064, 4903065, 4903066, 4903067, 4903068, 4903069, 4903070, 4903123, 4903124]
ANCHOR_BAIT_PER_USD = pack(4903077)[1] / pack(4903077)[0]  # 补给 $4.99/25 = 5.01
ACH_NEW = {i: round(7.5 * pack(i)[0]) for i in ACH_IDS}
def ach_bait(i): return ACH_NEW[i]
ACH_TABLE = [{"pack": i, "usd": pack(i)[0], "reward": pack(i)[2], "old_bait": pack(i)[1], "new_bait": ACH_NEW[i],
              "old_ratio": round(pack(i)[1] / pack(i)[0] / 5, 2), "new_ratio": round(ACH_NEW[i] / pack(i)[0] / 5, 2)} for i in ACH_IDS]
opt_cost = sum(pack(i)[0] for i in opt_ids); opt_bait = sum(ach_bait(i) for i in opt_ids)
c = season(REG, "全购$49.99", 1, 1, opt_bait, 7, True)
paths["最优"] = dict(c, cost=round(49.99 + 9.99 + 19.99 + opt_cost, 2), buy=f"鱼竿一键全购 $49.99 + 高级BP + 至尊BP + 成就礼包 Lv1~Lv6（${opt_cost:.2f}，{opt_bait} 饵）")
for k, v in paths.items():
    v["coin_usd"] = round(v["coins"] * COIN_USD, 2)
    v["return_pct"] = round(v["coin_usd"] / v["cost"] * 100) if v["cost"] else None
    v["fuku_medal"] = FUKU[k]
    v["vs_fuku_pct"] = round((v["coins"] / FUKU[k] - 1) * 100) if k in ("免费",) else None
# 同预算福箱：按福箱 $169.79→7833 勋章（46.14/美元）线性换到本路径花费
for k in ("小额", "一般", "最优"):
    v = paths[k]; ref = 46.136 * v["cost"] if k != "小额" else FUKU["小额"] * v["cost"] / 14.97
    v["fuku_medal"] = round(ref); v["vs_fuku_pct"] = round((v["coins"] / ref - 1) * 100)

# ---- 成就礼包 Lv1~6 下压情景（用户 11-11 问）：只改这 6 档的饵量，钻石/VIP 不动；最优路径在「成就礼包」和「存钱罐低档 ×N + 成就礼包补零头」里取币多的
FUKU_PER_USD = 46.136
base_cost = 49.99 + 9.99 + 19.99
budget = 200 - base_cost
piggy_low = pack(4903120)
scen = []
for per_usd in (10, 7.5, 6.5, 5):
    scale = per_usd / 10
    ach = [(pack(i)[0], round(pack(i)[1] * scale)) for i in opt_ids]
    cands = []
    c1 = sum(a for a, _ in ach); b1 = sum(b for _, b in ach)
    cands.append(("成就礼包 Lv1~6", c1, b1))
    for n_pig in range(1, 7):
        rest = budget - n_pig * piggy_low[0]
        if rest < 0: break
        # 余钱按成就礼包从便宜往上补（每档限 1）
        cc, bb = 0, 0
        for a, b in sorted(ach):
            if cc + a <= rest: cc += a; bb += b
        cands.append((f"存钱罐低档 ×{n_pig} + 成就礼包补零头", n_pig * piggy_low[0] + cc, n_pig * piggy_low[1] + bb))
    best = None
    for name, cost, bait in cands:
        r = season(REG, "全购$49.99", 1, 1, bait, 7, True)
        tot = round(base_cost + cost, 2)
        row = {"per_usd": per_usd, "ach_bait": [b for _, b in ach], "how": name, "cost": tot, "pack_bait": bait,
               "coins": r["coins"], "vs_fuku_pct": round((r["coins"] / (FUKU_PER_USD * tot) - 1) * 100)}
        if best is None or row["coins"] > best["coins"]: best = row
    scen.append(best)
for r in scen: print("情景", r)

tip = subprocess.run(["git", "-C", os.path.dirname(os.path.dirname(TSV)), "rev-parse", "--short=11", "HEAD"], capture_output=True, text=True).stdout.strip()
out = {"tip": tip, "supply_coin_day": SUP_COIN_DAY, "supply_bait_day": SUP_BAIT_DAY, "puzzle_bait_all": PZ_ALL, "puzzle_bait_free": PZ_FREE,
       "daily_gift_bait": DAILY_GIFT, "daily_gift_cancelled": DAILY_GIFT_CANCELLED, "daily_gift_cfg_bait": DAILY_GIFT_CFG, "ach_scenarios": scen, "ach_table": ACH_TABLE, "bp_bait_total": {k: v[-1] for k, v in BPB.items()}, "bp_thresholds": TH, "paths": paths,
       "packs": {pid: dict(zip(("usd", "bait", "reward"), pack(pid))) for pid in [4903063, 4903064, 4903065, 4903066, 4903067, 4903068, 4903069, 4903070,
                 4903077, 4903078, 4903079, 4903080, 4903081, 4903082, 4903083, 4903084, 4903086, 4903087, 4903088, 4903089,
                 4903120, 4903121, 4903122, 4903123, 4903124, 4903130, 4903131]}}
json.dump(out, open(os.path.join(HERE, "season_total.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in out if k != "packs"}, ensure_ascii=False, indent=1))
