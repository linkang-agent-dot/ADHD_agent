"""对比压平方案：A=目标奖按等级万分比打折(四舍五入取整)；B=Lv1~2不开三目标。复用 level_curve_sim 的复刻逻辑。"""
import sys, json, random
sys.argv = [sys.argv[0], r"C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv", "_unused.json"]
import level_curve_sim as S

def run(scale_bp, players=400, horizon=2000, seed=1000):
    """scale_bp: list[8] 每级目标奖万分比；0=该级不开目标"""
    base_hit, base_done = dict(S.HIT), dict(S.DONE)
    acc = {i: [0.0, 0.0, 0.0, 0] for i in range(8)}
    bounds = [int(r["ExpThreshold"]) for r in S.FARM_LV] + [horizon]
    for k in range(players):
        p = S.Player(random.Random(seed + k))
        for i in range(horizon):
            li = max(j for j in range(8) if bounds[j] <= i)
            bp = scale_bp[li]
            S.HIT.update({q: int(base_hit[q] * bp / 10000 + 0.5) for q in base_hit})
            S.DONE.update({q: int(base_done[q] * bp / 10000 + 0.5) for q in base_done})
            a, b, c = p.one()
            s = acc[li]; s[0] += a; s[1] += b; s[2] += c; s[3] += 1
    S.HIT.update(base_hit); S.DONE.update(base_done)
    rows = []
    for li in range(8):
        a, b, c, n = acc[li]
        coin = (a + b) / n
        rows.append({"level": li + 1, "coin": coin, "return": coin * S.COIN_USD / S.BAIT_USD,
                     "first_bait": c / n, "top_return": (a * 2 + b) / n * S.COIN_USD / S.BAIT_USD,
                     "baits": n / players})
    tot = sum(r["coin"] * r["baits"] for r in rows)
    return rows, tot

opts = {
  "现状": [10000]*8,
  "A 按种数/16打折": [2500, 5000, 7500] + [10000]*5,
  "B Lv1-2不开目标(近似=奖励0)": [0, 0] + [10000]*6,
}
out = {}
for name, bp in opts.items():
    rows, tot = run(bp)
    out[name] = {"scale_bp": bp, "rows": rows, "coin_0_2000": tot}
    print(f"== {name}  前2000饵总鱼币/人={tot:.0f}")
    for r in rows:
        print(f" Lv{r['level']} 免费 {r['coin']:5.2f}币 {r['return']*100:4.0f}%  含返饵 {(r['return']+r['first_bait'])*100:4.0f}%  最高竿 {r['top_return']*100:4.0f}%")
for q in (1,2,3):
    print("A档 Lv1/2/3 命中/集齐 档位", q, [(int(S.HIT[q]*b/10000+0.5), int(S.DONE[q]*b/10000+0.5)) for b in (2500,5000,7500)])
json.dump(out, open("option_compare.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
