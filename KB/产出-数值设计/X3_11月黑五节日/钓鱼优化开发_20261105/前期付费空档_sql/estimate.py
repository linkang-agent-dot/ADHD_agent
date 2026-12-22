# 估算：把黑五W2钓鱼（82 成熟服）的比率换算到前期服候选窗口。输入 q8_fish_w2.json / blocks.json / q7_level.json / q9_mature_level.json，输出 estimate.json
# 三种换算（各自只用比率，不搬金额）：
#  a = 钓鱼ARPC(钓鱼收入/同窗全游戏付费人数) × 窗口每服日付费人数
#  b = 钓鱼收入/DAU × 窗口每服日DAU
#  c = 钓鱼收入占全游戏收入比 × 窗口每服日收入
# 7天外推（未验证）：只有 D1/D2 实测；低=D3~D7 按 D2/D1 比例逐日继续衰减，高=D3~D7 持平 D2
import json, io, os
H = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(io.open(os.path.join(H, f), encoding='utf-8'))
f = {r['d']: r for r in L('q8_fish_w2.json')}
d1, d2 = f[1], f[2]
def ratios(r): return dict(arpc=r['fish_rev']/r['payers'], per_dau=r['fish_rev']/r['dau'], share=r['fish_rev']/r['all_rev'],
                           payrate=r['fish_buyers']/r['payers'], part=r['fish_players']/r['dau'], buyer_dau=r['fish_buyers']/r['dau'])
R1, R2 = ratios(d1), ratios(d2)
pre = [f[k] for k in range(-7, 0)]
pre_rev = sum(x['all_rev'] for x in pre)/7; pre_pay = sum(x['payers'] for x in pre)/7
mat_lv = L('q9_mature_level.json')[0]; mat_ge5 = mat_lv['ge5']/mat_lv['n']
lv = {r['age']: r['ge5']/r['n'] for r in L('q7_level.json')}
B = {b['block']: b for b in L('blocks.json')}
def proj(k):
    q = R2[k]/R1[k]
    lo = R1[k] + R2[k] + sum(R2[k]*q**i for i in range(1, 6))
    hi = R1[k] + R2[k]*6
    return R1[k] + R2[k], lo, hi
P = {k: proj(k) for k in ('arpc', 'per_dau', 'share')}
wins = [('候选① 服龄D33起7天(D33-D39)', 'D33-39', 33, 39), ('候选①b 服龄D38起7天(D38-D44)', 'D38-44', 38, 44), ('候选② 服龄D16起7天(D16-D22)', 'D16-22', 16, 22)]
out = dict(benchmark=dict(d1=R1, d2=R2, pre7_avg_all_rev=pre_rev, pre7_avg_payers=pre_pay, d1d2_avg_all_rev=(d1['all_rev']+d2['all_rev'])/2,
                          d1d2_avg_payers=(d1['payers']+d2['payers'])/2, mature_lv5_share=mat_ge5, proj7=P), windows=[])
for name, blk, a0, a1 in wins:
    b = B[blk]
    base = dict(a=b['payers_per_srvday'], b=b['dau_per_srvday'], c=b['rev_per_srvday'])
    key = dict(a='arpc', b='per_dau', c='share')
    two = {m: base[m]*P[key[m]][0] for m in 'abc'}
    lo7 = {m: base[m]*P[key[m]][1] for m in 'abc'}
    hi7 = {m: base[m]*P[key[m]][2] for m in 'abc'}
    base7 = b['rev_per_srvday']*7
    lv5 = sum(lv[a] for a in range(a0, a1+1))/(a1-a0+1)
    w = dict(name=name, block=b, lv5_share=lv5,
             participants_per_srvday=[b['dau_per_srvday']*R2['part']*lv5/mat_ge5, b['dau_per_srvday']*R1['part']*lv5/mat_ge5],
             fish_buyers_per_srvday_d1=[b['payers_per_srvday']*R1['payrate'], b['dau_per_srvday']*R1['buyer_dau']],
             gross_2day_per_srv=two, gross_7day_per_srv_lo=lo7, gross_7day_per_srv_hi=hi7,
             gross_7day_range=[min(lo7.values()), max(hi7.values())], window_base_rev_7day_per_srv=base7,
             gross_7day_pct_of_base=[min(lo7.values())/base7, max(hi7.values())/base7])
    out['windows'].append(w)
json.dump(out, io.open(os.path.join(H, 'estimate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
