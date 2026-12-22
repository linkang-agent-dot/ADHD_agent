"""每级 × 本轮档位：平均几饵集齐一轮 + P50/P90。等级冻结，逐条结算。
目标抽取逐行复刻 FishingGameRules.RollTargets（档位强制指定，品质按 FishQualityNWeight，三种不重复，限当前渔场已解锁）。"""
import sys, random, json, bisect
sys.argv = [sys.argv[0], r"C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv", "_unused.json"]
import level_curve_sim as S
N = 20000
SEC = 17  # 现役 X3 录屏一竿约 17 秒（钓鱼优化方向_参考视频拆解_20261105.md:108）
QW = dict(S.QW)

def roll(rng, fish, oq):
    w = S.FQW[oq]; sel = []
    for _ in range(3):
        left = [f for f in fish if f not in sel]
        qs = [q for q in (1, 2, 3, 4) if any(S.Q[f] == q for f in left)]
        if sum(w[q - 1] for q in qs) > 0:
            q = S.pick(rng, qs, lambda q: w[q - 1])
        else:
            q = qs[rng.randrange(len(qs))]
        c = [f for f in left if S.Q[f] == q]
        sel.append(c[rng.randrange(len(c))])
    return sel

out = []
for li, lv in enumerate(S.FARM_LV):
    exp = int(lv["ExpThreshold"]); pool = S.POOL[int(lv["DropPoolID"])]
    un = S.unlocked(exp)
    fish = sorted(k for k in S.FISH if int(S.FISH[k]["FarmID"]) == S.FARM and k in un)
    ids = [p[0] for p in pool]; cum = []; t = 0
    for p in pool: t += p[1]; cum.append(t)
    prob = {ids[i]: pool[i][1] / t for i in range(len(ids))}
    row = {"level": li + 1, "species": len(fish)}
    for oq in (1, 2, 3):
        rng = random.Random(100 * li + oq); res = []
        for _ in range(N):
            tg = set(roll(rng, fish, oq)); n = 0
            while tg:
                n += 1
                tg.discard(ids[bisect.bisect_right(cum, rng.randrange(t))])
            res.append(n)
        res.sort()
        row[oq] = {"mean": sum(res) / N, "p50": res[N // 2], "p90": res[int(N * 0.9)]}
    tw = sum(QW.values())
    row["mix_mean"] = sum(row[q]["mean"] * QW[q] for q in (1, 2, 3)) / tw
    row["mix_min"] = row["mix_mean"] * SEC / 60
    out.append(row)
    print(f"Lv{li+1} 种{len(fish):2d} | 稀有 {row[1]['mean']:6.1f} P90 {row[1]['p90']:4d} | 史诗 {row[2]['mean']:6.1f} P90 {row[2]['p90']:4d} | 传说 {row[3]['mean']:6.1f} P90 {row[3]['p90']:4d} | 综合 {row['mix_mean']:6.1f} ≈{row['mix_min']:.1f}分钟", flush=True)
json.dump({"weights": QW, "sec_per_cast": SEC, "rows": out}, open("rounds_per_level.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
