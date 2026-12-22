# 节日套卡「一箱一张 + 箱子保底」模拟。规则：满级的卡移出卡池（按剩余权重重新归一）；可选品质保底。
import random, sys
sys.stdout.reconfigure(encoding="utf-8")
CARDS = [('普通', .10, 4)]*6 + [('稀有', .075, 3)]*4 + [('传说', .05, 2)]*2
PITY_LEG = int(sys.argv[1]) if len(sys.argv) > 1 else 0   # N 箱没出传说则下一箱必出传说（0=不开）
T = 20000; n = len(CARDS); need = [c[2] for c in CARDS]
def run():
    cnt = [0]*n; since_leg = 0; first_all = None; first_leg = None
    for k in range(1, 41):
        pool = [i for i in range(n) if cnt[i] < need[i]]
        if PITY_LEG and since_leg + 1 >= PITY_LEG:
            leg = [i for i in pool if CARDS[i][0] == '传说']
            if leg: pool = leg
        i = random.choices(pool, weights=[CARDS[j][1] for j in pool])[0]
        cnt[i] += 1
        since_leg = 0 if CARDS[i][0] == '传说' else since_leg + 1
        if CARDS[i][0] == '传说' and first_leg is None: first_leg = k
        if first_all is None and all(cnt): first_all = k
    return first_all, first_leg
res = [run() for _ in range(T)]
fa = sorted(r[0] for r in res); fl = sorted(r[1] for r in res)
q = lambda a, p: a[int(len(a)*p)]
print(f"传说保底={PITY_LEG or '无'}  集齐12张所需箱数 中位{q(fa,.5)} P90 {q(fa,.9)}  | 第1张传说 中位{q(fl,.5)} P90 {q(fl,.9)} 最晚{fl[-1]}")
for k in (20, 28, 30, 35, 40): print(f"  {k}箱集齐率 {sum(x<=k for x in fa)/T:.1%}")
