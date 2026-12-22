"""三目标奖励按等级分档（用户 11-10 定：分档，Lv1~3 前期超发照旧）。

定值方法：
- Lv1~3 沿用现行 11/22/45（命中）、34/68/135（集齐），配置上就是现有 6 行，MatchCount=1。
- Lv4~8：一整轮奖励 T(L,q) = 该级该档平均集齐饵数 B(L,q) × 每饵目标价值 v(L)。
  v(L) 由「免费竿目标返还率」反推：免费竿总鱼币/饵 = 普通鱼Point(L) + v(L)，返还率 = 鱼币×0.048÷0.1996。
  目标返还率 Lv4..Lv8 = 118/120/122/124/126%（平稳略升）。
- 五五分：命中每次 = round(T/6)，集齐 = T − 3×命中。
验证：新号从 0 经验逐条钓，奖励按「钓这条之前的等级」取档（= 代码取 MatchCount ≤ 当前等级里最大的行）。
"""
import sys, random, json
sys.argv = [sys.argv[0], r"C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv", "_unused.json"]
import level_curve_sim as S

COIN_USD, BAIT_USD = S.COIN_USD, S.BAIT_USD
TARGET_RETURN = {4: 1.18, 5: 1.20, 6: 1.22, 7: 1.24, 8: 1.26}
rounds = {r["level"]: r for r in json.load(open("rounds_per_level.json", encoding="utf-8"))["rows"]}
cur = json.load(open("level_curve_current.json", encoding="utf-8"))
point = {r["level"]: r["point"] for r in cur["frozen"]}  # 冻结稳态每饵普通鱼 Point

TABLE = {}  # (level, q) -> (hit, done)
for L in (1, 2, 3):
    for q in (1, 2, 3):
        TABLE[(L, q)] = (S.HIT[q], S.DONE[q])
V = {}
K = {L: (sum(S.HIT[q] * 3 + S.DONE[q] for q in (1,)) ) for L in (1, 2, 3)}
BASE = {q: S.HIT[q] * 3 + S.DONE[q] for q in (1, 2, 3)}      # 现行一整轮 67/134/270
RATIO = {q: BASE[q] / BASE[1] for q in (1, 2, 3)}            # 1 : 2 : 4.03，大轮仍是大奖
PQ = dict(S.QW)                                               # 本轮档位出现比例 100:50:10
for L in range(4, 9):
    coin_needed = TARGET_RETURN[L] * BAIT_USD / COIN_USD
    V[L] = coin_needed - point[L]
    # 更新回报：每饵目标价值 = Σp·T / Σp·B，T = k·RATIO
    k = V[L] * sum(PQ[q] * rounds[L][str(q)]["mean"] for q in (1, 2, 3)) / sum(PQ[q] * RATIO[q] for q in (1, 2, 3))
    K[L] = k
    for q in (1, 2, 3):
        T = round(k * RATIO[q])
        hit = round(T / 6)
        TABLE[(L, q)] = (hit, T - 3 * hit)

# 手调：保证集齐奖逐级不降（Lv4 稀有轮算出 12/33 < Lv3 的 34）
TABLE[(4, 1)] = (12, 34)


def level_idx(exp):
    return max(i for i, r in enumerate(S.FARM_LV) if int(r["ExpThreshold"]) <= exp) + 1


class P(S.Player):
    def one(self):
        L = level_idx(self.exp)
        for q in (1, 2, 3):
            S.HIT[q], S.DONE[q] = TABLE[(L, q)]
        return super().one()


def newbie(players=400, horizon=2000, seed=1000):
    bounds = [int(r["ExpThreshold"]) for r in S.FARM_LV] + [horizon]
    acc = [[0.0, 0.0, 0.0, 0] for _ in range(8)]
    cum = {n: [0.0, 0.0, 0.0] for n in (20, 50, 70, 100, 170, 200, 250, 320, 400, 520, 800, 820, 1100, 1320, 2000)}
    for k in range(players):
        p = P(random.Random(seed + k)); a = b = c = 0
        for i in range(horizon):
            li = level_idx(i) - 1
            x, y, z = p.one(); a += x; b += y; c += z
            s = acc[li]; s[0] += x; s[1] += y; s[2] += z; s[3] += 1
            if i + 1 in cum:
                cum[i + 1][0] += a; cum[i + 1][1] += b; cum[i + 1][2] += c
    lv = []
    for li in range(8):
        x, y, z, n = acc[li]
        lv.append({"level": li + 1, "point": x / n, "target": y / n, "first_bait": z / n})
    cm = {n: [v / players for v in vals] for n, vals in cum.items()}
    return lv, cm


if __name__ == "__main__":
    import copy
    T2 = dict(TABLE)
    for k_ in TABLE: TABLE[k_] = (S.HIT[k_[1]], S.DONE[k_[1]]) if k_[0] <= 3 else (11 if k_[1]==1 else 22 if k_[1]==2 else 45, 34 if k_[1]==1 else 68 if k_[1]==2 else 135)
    lv0, cm0 = newbie()
    TABLE.update(T2)
    lv, cm = newbie()
    RODS = {"免费竿": 0, "$4.99竿": 2000, "$19.99竿": 6000, "$49.99竿": 10000}
    print("档位表 (命中/集齐) 稀有 史诗 传说 | v")
    for L in range(1, 9):
        print(f"Lv{L}", "  ".join(f"{TABLE[(L,q)][0]}/{TABLE[(L,q)][1]}" for q in (1, 2, 3)), f"| v={V.get(L, 0):.3f} k={K.get(L,0):.1f}")
    print("新号各级返还率")
    for r in lv:
        s = " ".join(f"{n} {((r['point']*(1+bp/1e4)+r['target'])*COIN_USD/BAIT_USD)*100:4.0f}%" for n, bp in RODS.items())
        print(f"Lv{r['level']} point {r['point']:.2f} target {r['target']:.2f} | {s}")
    print("累计（免费竿）: 饵数 -> 普通鱼币 / 目标币 / 首返饵")
    for n, (a, b, c) in cm.items():
        print(n, round(a), round(b), round(c, 1), "| 分档前目标币", round(cm0[n][1]))
    json.dump({"target_return": TARGET_RETURN, "v": V,
               "table": {f"{L}-{q}": TABLE[(L, q)] for L in range(1, 9) for q in (1, 2, 3)},
               "newbie_levels": lv, "cumulative": cm, "k": K, "baseline_cumulative": cm0, "baseline_levels": lv0}, open("tiered_rewards.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
