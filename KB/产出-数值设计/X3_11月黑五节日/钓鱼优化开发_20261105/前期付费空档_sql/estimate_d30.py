# 11-27 追加：D30 前重选窗口的基线 + 估算（口径同 estimate.py，N 天外推：下限=D3起按D2/D1比例逐日衰减，上限=D3起持平D2；未验证）
# 输入 q1_dau.json / q2_pay.json / q6_fest_flag.json / q7_level.json / q8_fish_w2.json / q9_mature_level.json；输出 estimate_d30.json
import json, io, os
H = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(io.open(os.path.join(H, f), encoding='utf-8'))
D = {(r['server_id'], int(r['age'])): r['dau'] for r in L('q1_dau.json')}
P = {(r['server_id'], int(r['age'])): r for r in L('q2_pay.json')}
F = {(r['server_id'], int(r['age'])) for r in L('q6_fest_flag.json') if r['fest_users'] >= 10}
lv = {r['age']: r['ge5'] / r['n'] for r in L('q7_level.json')}
srv = sorted({k[0] for k in D})
f = {r['d']: r for r in L('q8_fish_w2.json')}
def R(r): return dict(arpc=r['fish_rev']/r['payers'], per_dau=r['fish_rev']/r['dau'], share=r['fish_rev']/r['all_rev'], part=r['fish_players']/r['dau'], payrate=r['fish_buyers']/r['payers'])
R1, R2 = R(f[1]), R(f[2])
m = L('q9_mature_level.json')[0]; mat5 = m['ge5'] / m['n']
def proj(k, n):
    q = R2[k] / R1[k]
    lo = R1[k] + sum(R2[k] * q ** i for i in range(0, n - 1))
    hi = R1[k] + R2[k] * (n - 1)
    return lo, hi
def block(a0, a1):
    sd = [(s, a) for s in srv for a in range(a0, a1 + 1) if (s, a) not in F]
    d = sum(D.get(k, 0) for k in sd); p = sum(P[k]['payers'] for k in sd if k in P); rv = sum(P[k]['rev'] for k in sd if k in P)
    n = len(sd)
    return dict(a0=a0, a1=a1, server_days=n, dau=round(d / n, 1), payers=round(p / n, 2), rev=round(rv / n, 1), payrate=round(p / d, 4), arppu=round(rv / p, 2), arpdau=round(rv / d, 3),
                lv5=round(sum(lv[a] for a in range(a0, a1 + 1)) / (a1 - a0 + 1), 4))
wins = [('A 错开尼罗：D16 开 3 天（D16–D18）', 16, 18), ('B 叠加尼罗：D19 开 7 天（D19–D25）', 19, 25), ('B2 叠加尼罗+航行：D22 开 7 天（D22–D28）', 22, 28), ('参考 C：D8 开 5 天（D8–D12，提亚马特前）', 8, 12)]
out = []
for name, a0, a1 in wins:
    b = block(a0, a1); n = a1 - a0 + 1
    base = dict(a=b['payers'], b=b['dau'], c=b['rev']); key = dict(a='arpc', b='per_dau', c='share')
    lo = {k: base[k] * proj(key[k], n)[0] for k in 'abc'}; hi = {k: base[k] * proj(key[k], n)[1] for k in 'abc'}
    rng = [min(lo.values()), max(hi.values())]
    out.append(dict(name=name, days=n, block=b, gross_lo=lo, gross_hi=hi, gross_range=rng, base_rev_window=b['rev'] * n,
                    pct=[rng[0] / (b['rev'] * n), rng[1] / (b['rev'] * n)],
                    participants_per_srvday=[b['dau'] * R2['part'] * b['lv5'] / mat5, b['dau'] * R1['part'] * b['lv5'] / mat5]))
json.dump(out, io.open(os.path.join(H, 'estimate_d30.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for o in out:
    print(o['name'], o['block'], 'gross', [round(x) for x in o['gross_range']], 'pct', [round(100 * x) for x in o['pct']], 'part', [round(x) for x in o['participants_per_srvday']])
