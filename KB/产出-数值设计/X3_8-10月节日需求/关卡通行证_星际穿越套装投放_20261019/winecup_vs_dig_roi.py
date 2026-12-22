# -*- coding: utf-8 -*-
"""猜酒杯 vs 挖孔 逐关 ROI，统一用「纯直购包」美元价（x3_pack_rate_compare.py UNIT，1 USD=500 钻，10-20 用户定）。
券/铲：挖孔铲 $0.20（直售链 859 恒 5 个/$）；猜酒杯券 = 铲 × 坑深比 12（锚点礼包 $99.99：挖孔 600 铲 vs 猜酒杯 50 券）= $2.40。
自选箱 = 可选项取最优。纪念卡 / 皮肤 / 缚饰匣 / 海妖皮 无锚不计。usage: python winecup_vs_dig_roi.py
"""
import io, csv, json, subprocess, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
U = {'52003': 2.0, '19003': 1.0, '55101': 0.25, '55100': 0.10, '1008': 0.00002, '1142': 0.00006,
     '11004': 1.6, '11003': 0.8, '11002': 1.6 / 12, '1002': 0.002, '8501001': 0.20, '9201001': 2.40, '8501002': 0.20 / 500}
BOX = max(U['52003'] * 1, U['55100'] * 20, U['55101'] * 10, U['11004'] * 8, U['19003'] * 5)
U['8501003'] = U['9201004'] = BOX
T = {3: 5.52, 4: 8.73, 5: 12.49, 6: 17.07, 7: 22.12}
def git(n): return [l.split('\t') for l in subprocess.run(['git', '-C', 'C:/x3-project', 'show', 'origin/dev_festival:gdconfig/tsv/' + n], capture_output=True).stdout.decode('utf-8').splitlines()]
BY = collections.defaultdict(list)
for c in git('Reward__Reward.tsv'):
    if len(c) > 5 and c[1].isdigit(): BY[c[1]].append((c[3], float(c[5] or 0)))
def val(items): return sum(U.get(i, 0) * n for i, n in items)
wc = []
for c in git('ActvWineCup__ActvWineCupLevel.tsv'):
    if c[0].isdigit(): wc.append((int(c[1]), T[int(c[2])] * U['9201001'], val(BY[c[4]]), BY[c[4]]))
# 挖孔：沿用 dig_level_roi 的 built.json（关→期望铲 + RewardID）+ 当时快照 Reward
base = r'C:/ADHD_agent/KB/产出-数值设计/X3_挖孔搬运/tools/'
D = json.load(io.open(base + 'built.json', encoding='utf-8'))
rw = list(csv.reader(io.open(base + 'dig/Reward.tsv', encoding='utf-8'), delimiter='\t'))
h = next(({n: j for j, n in enumerate(r) if n}, i + 1) for i, r in enumerate(rw[:12]) if 'RewardID' in r)
DB = collections.defaultdict(list)
for r in rw[h[1]:]:
    if len(r) > h[0]['RewardID'] and r[h[0]['RewardID']].strip().isdigit():
        DB[r[h[0]['RewardID']].strip()].append((r[h[0]['ItemID']].strip(), float(r[h[0]['MinNum']] or 0)))
dg = [(x['lv'], x.get('exp', 0) * U['8501001'], val(DB[str(x['rid'])])) for x in sorted(D['levels'], key=lambda x: x['lv']) if 0 < x['lv'] < 9000]
out = {'wc': [(L, c, v) for L, c, v, _ in wc], 'dig': dg, 'U': U}
json.dump(out, io.open(__file__.replace('.py', '_out.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('自选箱=%.2f$  券=$%.2f 铲=$%.2f' % (BOX, U['9201001'], U['8501001']))
print('段      | 猜酒杯 消耗 奖励 ROI | 挖孔 消耗 奖励 ROI')
for lo, hi in [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50), (51, 60), (61, 70), (71, 80), (81, 90), (91, 100), (1, 100)]:
    a = [x for x in wc if lo <= x[0] <= hi]; b = [x for x in dg if lo <= x[0] <= hi]
    ca, va = sum(x[1] for x in a), sum(x[2] for x in a); cb, vb = sum(x[1] for x in b), sum(x[2] for x in b)
    print('L%d-%d | $%.0f $%.0f %.2fx | $%.0f $%.0f %.2fx' % (lo, hi, ca, va, va / ca, cb, vb, vb / cb if cb else 0))
print('\n累计 | 猜酒杯 消耗 奖励 ROI | 挖孔 消耗 奖励 ROI')
for M in (10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
    a = [x for x in wc if x[0] <= M]; b = [x for x in dg if x[0] <= M]
    ca, va = sum(x[1] for x in a), sum(x[2] for x in a); cb, vb = sum(x[1] for x in b), sum(x[2] for x in b)
    print('L%d | $%.0f $%.0f %.2fx | $%.0f $%.0f %.2fx' % (M, ca, va, va / ca, cb, vb, vb / cb))
