# 节日集卡册「总坑深」：从零集齐 54 件，期望要开多少宝箱、值多少钱（P2 算法口径，卡价 3★$0.08/4★$0.5/5★$2/6★$8）
import random, statistics
N = {3: 32, 4: 13, 5: 6, 6: 3}
VAL = {3: 0.08, 4: 0.5, 5: 2.0, 6: 8.0}
POOL = {'紫': {3: .8, 4: .2}, '橙': {3: .7, 4: .22, 5: .08}, '红': {3: .6, 4: .25, 5: .10, 6: .05}}
CHEST = {  # 每个宝箱开出的槽位：('pool', 色) 随机卡池 / ('fix', 星) 保底星级
    '蓝': [('fix', 3)],
    '紫': [('pool', '紫'), ('fix', 4)],
    '橙': [('pool', '橙'), ('pool', '橙'), ('fix', 5)],
    '红': [('pool', '红'), ('pool', '红'), ('fix', 6)],
}
def slot_star(slot):
    kind, x = slot
    if kind == 'fix': return x
    r = random.random(); acc = 0
    for s, p in POOL[x].items():
        acc += p
        if r < acc: return s
    return s
def chest_val(c):
    v = 0
    for kind, x in CHEST[c]:
        v += VAL[x] if kind == 'fix' else sum(p * VAL[s] for s, p in POOL[x].items())
    return v
CV = {c: chest_val(c) for c in CHEST}
ORDER = ['红', '橙', '紫', '蓝']  # 从高到低买：哪个星级还没齐就买能保底它的宝箱
TARGET = {'红': 6, '橙': 5, '紫': 4, '蓝': 3}
def one_player():
    got = {s: set() for s in N}; cnt = {c: 0 for c in CHEST}; draws = {s: 0 for s in N}
    for c in ORDER:
        s_need = TARGET[c]
        while len(got[s_need]) < N[s_need]:
            cnt[c] += 1
            for slot in CHEST[c]:
                s = slot_star(slot); draws[s] += 1; got[s].add(random.randrange(N[s]))
    dup = {s: draws[s] - N[s] for s in N}
    return cnt, dup
T = 5000; res = [one_player() for _ in range(T)]
print('宝箱期望价值($):', {c: round(v, 2) for c, v in CV.items()})
tot = []
for c in ORDER:
    xs = [r[0][c] for r in res]; tot.append(statistics.mean(xs) * CV[c])
    print(f'{c}宝箱 期望开 {statistics.mean(xs):5.1f} 个 (P50 {statistics.median(xs):.0f} / P90 {sorted(xs)[int(T*.9)]})  ≈ ${statistics.mean(xs)*CV[c]:.1f}')
money = [sum(r[0][c] * CV[c] for c in CHEST) for r in res]
print(f'总坑深 期望 ${statistics.mean(money):.1f}  P50 ${statistics.median(money):.1f}  P90 ${sorted(money)[int(T*.9)]:.1f}  ≈ {statistics.mean(money)*500:.0f} 钻(500钻=$1)')
print('卡面总价值(54件各1张) $', sum(N[s]*VAL[s] for s in N))
print('期望重复张数', {s: round(statistics.mean(r[1][s] for r in res), 1) for s in N},
      '→ 按 P2 回收 10% 卡价折回 $', round(statistics.mean(sum(r[1][s]*VAL[s]*0.1 for s in N) for r in res), 1))
