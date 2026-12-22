"""钓鱼3749 各等级返还率曲线（2026-11-10，Claude 接手版）。

只读 e8 工作树 TSV，逐条复刻当前代码：
- 经验：每耗 1 饵 +1（Catch.cs ApplyFishingCatch: levelExp += catches.Count）
- 抽鱼：当前等级掉落池按 Weight（FishingGameRules.GenerateCatch）
- 目标：RollTargets（本轮档位 RandomWeight → 该档 FishQualityNWeight 逐条抽品质，三种不重复，限当前渔场已解锁）
- 结算：逐条判命中 / 集齐，集齐立即重抽（TARGET_REFRESH=1），重抽时经验 = 批前经验 + i
- 命中奖 / 集齐奖按本轮档位取 TARGET_HIT_REWARD / TARGET_COMPLETE_REWARD，不乘竿倍率
- 鱼币 = Point × (1 + ScoreBonusBp/10000)，零头跨批累计 ⇒ 期望值就是精确乘积
- 首次钓到某种鱼：FirstRewardID 发鱼饵（不吃加成），按「钓到即领」计
用法：python -X utf8 level_curve_sim.py <tsv目录> <输出json>
"""
import csv, json, random, sys, hashlib, os
from collections import defaultdict

TSV = sys.argv[1] if len(sys.argv) > 1 else r"C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "level_curve.json"
FARM = 21760002
COIN_USD = 0.048          # 1 鱼币 = 1 勋章 = 24 钻
BAIT_USD = 4.99 / 25      # 鱼饵补给 4903077：$4.99 / 25 饵
RODS = {"免费竿": 0, "×5竿 $4.99": 2000, "×10竿 $19.99": 6000, "最高竿 $49.99": 10000}


def load(name):
    path = os.path.join(TSV, f"{name}__{name}.tsv")
    raw = open(path, "rb").read()
    rows = list(csv.reader(raw.decode("utf-8").splitlines(), delimiter="\t"))
    head = rows[5]
    data = [dict(zip(head, r)) for r in rows[6:] if r and r[0].strip() and not r[0].startswith("#")]
    return data, hashlib.sha256(raw).hexdigest()


src = {}
fish_rows, src["Fish"] = load("ActvFishingGameFish")
drop_rows, src["Drop"] = load("ActvFishingGameDrop")
lvl_rows, src["Level"] = load("ActvFishingGameLevel")
rule_rows, src["OrderRule"] = load("ActvFishingGameOrderRule")
rod_rows, src["Rod"] = load("ActvFishingGameRod")
cfg_rows, src["Cfg"] = load("ActvFishingGameCfg")
assert int(cfg_rows[0]["DefaultFarmID"]) == FARM

FISH = {int(r["ID"]): r for r in fish_rows}
Q = {k: int(v["Quality"]) for k, v in FISH.items()}
PT = {k: int(v["Point"]) for k, v in FISH.items()}
FIRST_BAIT = {k: int(v["ActivationBaitCount"]) for k, v in FISH.items()}
LEVELS = sorted([r for r in lvl_rows], key=lambda r: int(r["ExpThreshold"]))
FARM_LV = [r for r in LEVELS if int(r["FarmID"]) == FARM]
POOL = defaultdict(list)
for r in drop_rows:
    POOL[int(r["PoolID"])].append((int(r["FishID"]), int(r["Weight"])))
for k in POOL:
    POOL[k].sort()


def ids(s):
    return [int(x) for x in s.replace(" ", "").split("|") if x]


def level_of(exp):
    cur = None
    for r in FARM_LV:
        if int(r["ExpThreshold"]) <= exp:
            cur = r
    return cur


def unlocked(exp):
    s = set()
    for r in LEVELS:
        if int(r["ExpThreshold"]) <= exp:
            s.update(ids(r["NewlyUnlockedFishIDs"]))
    return s


rules = sorted(rule_rows, key=lambda r: int(r["ID"]))
QW = [(int(r["OrderQuality"]), int(r["RandomWeight"])) for r in rules if r["RuleKind"] == "ORDER_QUALITY_WEIGHT"]
FQW = {int(r["OrderQuality"]): [int(r[f"FishQuality{i}Weight"]) for i in range(1, 5)]
       for r in rules if r["RuleKind"] == "FISH_QUALITY_WEIGHT"}


def reward(kind, q):
    cand = [r for r in rules if r["RuleKind"] == kind]
    r = next((x for x in cand if int(x["OrderQuality"]) == q), None) or next((x for x in cand if int(x["OrderQuality"]) == 0), None)
    return sum(o["count"] for o in json.loads(r["RewardOutcomeJson"]) if o["itemID"] == 9201077) if r else 0


HIT = {q: reward("TARGET_HIT_REWARD", q) for q in (1, 2, 3)}
DONE = {q: reward("TARGET_COMPLETE_REWARD", q) for q in (1, 2, 3)}


def pick(rng, items, w):
    tot = sum(w(x) for x in items)
    c = rng.randrange(tot)
    for x in items:
        c -= w(x)
        if c < 0:
            return x


def roll_targets(rng, exp):
    oq = pick(rng, QW, lambda x: x[1])[0]
    wts = FQW[oq]
    un = unlocked(exp)
    fish = sorted(k for k in FISH if int(FISH[k]["FarmID"]) == FARM and k in un)
    sel = []
    for _ in range(3):
        left = [f for f in fish if f not in sel]
        if not left:
            break
        qs = [q for q in (1, 2, 3, 4) if any(Q[f] == q for f in left)]
        q = pick(rng, qs, lambda q: wts[q - 1]) if sum(wts[q - 1] for q in qs) > 0 else qs[rng.randrange(len(qs))]
        c = [f for f in left if Q[f] == q]
        sel.append(c[rng.randrange(len(c))])
    return oq, sel


class Player:
    def __init__(self, rng, exp=0):
        self.rng, self.exp = rng, exp
        self.oq, self.targets = roll_targets(rng, exp)
        self.hit = set()
        self.seen = set()

    def one(self):
        """钓 1 条：返回 (point, target_coin, first_bait)。批内逐条与单条等价，只按单条推进。"""
        rng = self.rng
        pool = POOL[int(level_of(self.exp)["DropPoolID"])]
        f = pick(rng, pool, lambda x: x[1])[0]
        tc = 0
        if f in self.targets and f not in self.hit:
            self.hit.add(f)
            tc += HIT[self.oq]
            if all(t in self.hit for t in self.targets):
                tc += DONE[self.oq]
                self.oq, self.targets = roll_targets(rng, self.exp)
                self.hit = set()
        fb = 0
        if f not in self.seen:
            self.seen.add(f)
            fb = FIRST_BAIT[f]
        self.exp += 1
        return PT[f], tc, fb


def frozen(level_idx, n, seed):
    """等级冻结稳态（不升级、首次奖不计）：用来看「每级本身」给多少。"""
    lv = FARM_LV[level_idx]
    exp = int(lv["ExpThreshold"])
    rng = random.Random(seed)
    p = Player(rng, exp)
    P = T = 0
    for _ in range(n):
        p.exp = exp
        a, b, _ = p.one()
        P += a
        T += b
    return P / n, T / n


def newbie(players, horizon, seed):
    """新号从 0 经验逐条钓：按等级区间统计实际体验到的每饵产出。"""
    bounds = [int(r["ExpThreshold"]) for r in FARM_LV] + [horizon]
    acc = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for k in range(players):
        p = Player(random.Random(seed + k))
        for i in range(horizon):
            li = max(j for j in range(len(FARM_LV)) if bounds[j] <= i)
            a, b, c = p.one()
            s = acc[li]
            s[0] += a; s[1] += b; s[2] += c; s[3] += 1
    out = []
    for li in range(len(FARM_LV)):
        a, b, c, n = acc[li]
        out.append({"level": li + 1, "from": bounds[li], "to": bounds[li + 1] - 1,
                    "point": a / n, "target": b / n, "first_bait": c / n})
    return out


def rr(point, target, mult):
    coin = point * (1 + mult / 10000) + target
    return coin, coin * COIN_USD / BAIT_USD


if __name__ == "__main__":
    res = {"source_sha256": src, "farm": FARM, "hit": HIT, "done": DONE,
           "coin_usd": COIN_USD, "bait_usd": BAIT_USD, "frozen": [], "newbie": None}
    for i, lv in enumerate(FARM_LV):
        P, T = frozen(i, 400_000, 7 + i)
        row = {"level": i + 1, "exp": int(lv["ExpThreshold"]), "pool_size": len(POOL[int(lv["DropPoolID"])]),
               "point": P, "target": T}
        for name, bp in RODS.items():
            c, r = rr(P, T, bp)
            row[name] = {"coin": c, "return": r}
        res["frozen"].append(row)
    res["newbie"] = newbie(400, 2000, 1000)
    for row in res["newbie"]:
        for name, bp in RODS.items():
            c, r = rr(row["point"], row["target"], bp)
            row[name] = {"coin": c, "return": r, "return_with_bait": r + row["first_bait"]}
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("HIT", HIT, "DONE", DONE)
    print("frozen  lv exp pool  point  target | free ×5 ×10 top (返还率)")
    for r in res["frozen"]:
        print(f"Lv{r['level']} {r['exp']:5d} {r['pool_size']:3d} {r['point']:6.2f} {r['target']:6.2f} | " +
              "  ".join(f"{r[n]['coin']:5.2f}币 {r[n]['return']*100:5.0f}%" for n in RODS))
    print("newbie lv range  point target firstbait | free return (含返饵)")
    for r in res["newbie"]:
        f = r["免费竿"]
        print(f"Lv{r['level']} {r['from']}-{r['to']} {r['point']:5.2f} {r['target']:6.2f} {r['first_bait']:5.3f} | "
              f"{f['coin']:6.2f}币 {f['return']*100:5.0f}% ({f['return_with_bait']*100:5.0f}%) | 最高竿 {r['最高竿 $49.99']['return']*100:5.0f}%")
