"""钓鱼3749 图鉴集鱼种数 → 纪念卡供给（11-10 晚，Claude）。

逐条复刻 FishingGameRules.GenerateCatch：按当前等级（经验 = 已耗饵）的 DropPoolID 抽鱼；等级 ≥ 解锁才进池。
定向辅助 9201071：每张 = 指定 1 条已解锁的鱼（wantedFishId 替换本次第一条），这里按「期末拿来补缺的鱼种」计（最优用法）。
路径耗饵 / 辅助数取 season_total.json（成就礼包新值、无每日豪礼）。图鉴档位按 11-06 FINAL 设计稿 10 档。
用法：python -X utf8 atlas_cards.py
"""
import io, os, json, random, collections
HERE = os.path.dirname(os.path.abspath(__file__))
TSV = r"C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv"
FARM = "21760002"
def load(t):
    L = io.open(os.path.join(TSV, t + ".tsv"), encoding="utf-8").read().split("\n")
    hi = max(j for j, l in enumerate(L[:150]) if l.split("\t")[0] == "ID")
    H = L[hi].split("\t")
    return [dict(zip(H, l.split("\t"))) for l in L[hi + 1:] if l.strip()]
LV = sorted([r for r in load("ActvFishingGameLevel__ActvFishingGameLevel") if r["FarmID"] == FARM], key=lambda r: int(r["ExpThreshold"]))
POOL = collections.defaultdict(list)
for r in load("ActvFishingGameDrop__ActvFishingGameDrop"): POOL[r["PoolID"]].append((r["FishID"], int(r["Weight"])))
FISH = [r["ID"] for r in load("ActvFishingGameFish__ActvFishingGameFish") if r["FarmID"] == FARM]
def level_row(exp): return [r for r in LV if int(r["ExpThreshold"]) <= exp][-1]
def unlocked(exp):
    s = set()
    for r in LV:
        if int(r["ExpThreshold"]) <= exp: s.update(x.strip() for x in r["NewlyUnlockedFishIDs"].split("|"))
    return s

# 11-06 FINAL_图鉴10档：(鱼种数, 纪念卡, 万能传奇信物)
TIERS = [(2, 0, 2), (4, 0, 2), (6, 0, 3), (8, 0, 3), (12, 0, 4), (16, 2, 0), (20, 0, 5), (22, 0, 5), (24, 2, 0), (28, 2, 6)]
CARD_CUM = [(1, 1), (2, 2), (3, 4), (4, 8), (5, 14), (6, 20)]
def card_lv(n): return max([lv for lv, need in CARD_CUM if n >= need] or [0])

S = json.load(open(os.path.join(HERE, "season_total.json"), encoding="utf-8"))
ASSIST = {"免费": 0, "小额": 0, "一般": 8 + 10 + 1, "最优": 8 + 1 + (1 + 2 + 4 + 6)}  # 全购 8；补给 $99.99 10；至尊BP Lv1 1；成就 Lv3~6 1/2/4/6
rng = random.Random(20261110)
out = {}
for k, v in S["paths"].items():
    n = v["bait"]; res = []
    for _ in range(3000):
        seen = set()
        for e in range(n):
            pool = POOL[level_row(e)["DropPoolID"]]
            tot = sum(w for _, w in pool); x = rng.random() * tot
            for f, w in pool:
                x -= w
                if x < 0: seen.add(f); break
        miss = len(unlocked(n) & set(FISH) - seen)
        res.append(len(seen) + min(miss, ASSIST[k]))
    res.sort()
    p = lambda q: res[int(q * (len(res) - 1))]
    atlas_cards = [sum(c for t, c, _ in TIERS if u >= t) for u in res]
    puzzle = 0 if k == "免费" else 1
    coins = v["coins"]; shop = min(9, max(0, coins - (5000 if k in ("一般", "最优") else 0)) // 300)
    med = sorted(atlas_cards)[len(atlas_cards) // 2]
    out[k] = {"bait": n, "assist": ASSIST[k], "species_p10": p(.1), "species_p50": p(.5), "species_p90": p(.9),
              "reach28_pct": round(sum(u >= 28 for u in res) / len(res) * 100), "atlas_cards_p50": med,
              "puzzle": puzzle, "shop": shop, "total_p50": med + puzzle + shop, "card_lv_p50": card_lv(med + puzzle + shop)}
    print(k, out[k])
json.dump({"tiers": TIERS, "paths": out, "max_total": 6 + 1 + 9}, open(os.path.join(HERE, "atlas_cards.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
