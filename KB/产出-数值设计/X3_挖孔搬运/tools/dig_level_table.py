# -*- coding: utf-8 -*-
"""挖孔（海底探秘）—— 1-100 关逐关「美刀成本 / 美刀价值 / ROI」明细表

复用 dig_budget_1000.py 已算好的两张表：
  NEED[lv] = 该关期望铲子需求 = K(N+1)/(K+1) x CostNum
  LGEM[lv] = 该关奖励钻值（口径 1 USD = 1000 钻，见 reference_x3_roi_valuation.md §一·五）
成本双口径：
  ① 直售锚 $0.20/铲（$9.99/19.99/49.99 纯铲档一致 5.00 铲/$）
  ② 有效价   $1000 最优买法实测单铲价（BP至尊+成就+连锁贪心后的加权价）
无钻锚项（缚饰自选匣-紫 4800020、外显 54001/54002）按 §一·六 单列不并入。
用法：python dig_level_table.py [--md]
"""
import sys
import collections

sys.stdout.reconfigure(encoding='utf-8')
MD = '--md' in sys.argv
sys.argv = [sys.argv[0]]
import dig_budget_1000 as D

GPU = D.GPU
ANCHOR = D.SHOVEL_USD                      # 0.20
r1000 = D.run(1000.0, verbose=False)
EFF = r1000['spent'] / r1000['paid']       # 有效单铲价

NOANCHOR = {'4800020': '缚饰自选匣-紫', '54001': '外显54001', '54002': '外显54002'}
NAME = {}
it = D.load('Item__Item.tsv'); hi, si = D.hdr(it, 'ID')
for r in it[si:]:
    if r and r[0].strip():
        NAME[r[0].strip()] = r[hi['Name']].strip()

# 逐关奖励明细 + 无锚项
lv = D.load('ActvDigKeys__ActvDigKeysLevel.tsv'); hl, sl = D.hdr(lv, 'Level')
DETAIL, NOA, DIG, COSTNUM = {}, {}, {}, {}
for r in lv[sl:]:
    if not r or not r[0].strip():
        continue
    g = lambda k: r[hl[k]] if k in hl and len(r) > hl[k] else ''
    L = int(g('Level') or 0)
    if not (1 <= L <= 100):
        continue
    items = D.BY.get(g('RewardID').strip(), [])
    DETAIL[L] = [(i, n) for i, n in items if i not in NOANCHOR]
    NOA[L] = [(i, n) for i, n in items if i in NOANCHOR]

rows = []
for L in range(1, 101):
    need = D.NEED.get(L, 0)
    gem = D.LGEM.get(L, 0.0)
    rows.append(dict(lv=L, need=need, gem=gem,
                     c_a=need * ANCHOR, c_e=need * EFF, val=gem / GPU,
                     noa=NOA.get(L, []), det=DETAIL.get(L, [])))

def desc(L):
    s = []
    for i, n in rows[L - 1]['det']:
        if i == '8501001':
            s.append('打捞铲x%g(不计价)' % n)
        else:
            s.append('%sx%g' % (NAME.get(i, i)[:8], n))
    for i, n in rows[L - 1]['noa']:
        s.append('%sx%g★无锚' % (NOANCHOR[i], n))
    return '、'.join(s) or '—'

print('=' * 132)
print('挖孔（海底探秘）1-100 关逐关成本/价值明细')
print('=' * 132)
print('铲子需求 = 期望值 K(N+1)/(K+1) x CostNum（K=宝藏格数、N=可挖格数），非最坏情况')
print('成本锚① 直售 $%.2f/铲（5.00 铲/$）   成本锚② 有效价 $%.4f/铲（$1000 最优买法：%s 付费铲 / $%.2f）'
      % (ANCHOR, EFF, '{:,}'.format(int(r1000['paid'])), r1000['spent']))
print('价值 = 关卡奖励钻值 / 1000（1 USD = 1000 钻）；奖励里的打捞铲不计价（消耗品，避免自循环）')
print('无钻锚项（缚饰自选匣-紫、外显 54001/54002）不并入价值，单列在备注')
print('=' * 132)
hd = ('%-5s %-7s %-9s %-9s %-10s %-8s %-8s %-9s %-10s %-10s %s'
      % ('关', '铲需求', '成本$@0.20', '成本$@有效', '奖励钻值', '价值$', 'ROI@锚', 'ROI@有效', '累计铲', '累计成本$', '奖励内容'))
print(hd)
print('-' * 132)
ca = ce = cs = cv = 0.0
csh = 0
for x in rows:
    csh += x['need']; ca += x['c_a']; ce += x['c_e']; cv += x['val']
    ra = ('%.2fx' % (x['val'] / x['c_a'])) if x['c_a'] else '—'
    re = ('%.2fx' % (x['val'] / x['c_e'])) if x['c_e'] else '—'
    print('%-5d %-7s %-9s %-9s %-10s %-8s %-8s %-9s %-10s %-10s %s'
          % (x['lv'], '{:,}'.format(x['need']), '%.2f' % x['c_a'], '%.2f' % x['c_e'],
             '{:,.0f}'.format(x['gem']), '%.2f' % x['val'], ra, re,
             '{:,}'.format(csh), '%.2f' % ca, desc(x['lv'])[:44]))
print('-' * 132)
print('合计 100 关：铲 %s | 成本 $%.2f(@0.20) / $%.2f(@有效) | 价值 $%.2f | ROI %.2fx(@0.20) / %.2fx(@有效)'
      % ('{:,}'.format(csh), ca, ce, cv, cv / ca, cv / ce))

# 分段
print()
print('【按 10 关分段】')
print('%-10s %-9s %-11s %-11s %-10s %-9s %s' % ('关段', '铲', '成本$@0.20', '成本$@有效', '价值$', 'ROI@锚', 'ROI@有效'))
for a in range(1, 101, 10):
    seg = rows[a - 1:a + 9]
    s = sum(y['need'] for y in seg); c = sum(y['c_a'] for y in seg)
    e = sum(y['c_e'] for y in seg); v = sum(y['val'] for y in seg)
    print('%-10s %-9s %-11s %-11s %-10s %-9s %s'
          % ('%d-%d' % (a, a + 9), '{:,}'.format(s), '%.2f' % c, '%.2f' % e, '%.2f' % v,
             '%.2fx' % (v / c) if c else '—', '%.2fx' % (v / e) if e else '—'))

# 关键路标
print()
print('【路标】')
# ★$1000 到达点改为读 dig_budget_1000 现算（BP 铲数变动会改这个点：曾 83，f6a944b0 后 81）
for wp in sorted({10, 25, 50, r1000['lvl'], 100}):
    s = sum(y['need'] for y in rows[:wp]); c = sum(y['c_a'] for y in rows[:wp])
    e = sum(y['c_e'] for y in rows[:wp]); v = sum(y['val'] for y in rows[:wp])
    print('  到第 %-3d 关：铲 %-7s 成本 $%-9s(@0.20) / $%-9s(@有效)  价值 $%-9s ROI %.2fx / %.2fx'
          % (wp, '{:,}'.format(s), '%.2f' % c, '%.2f' % e, '%.2f' % v, v / c, v / e))

# 零奖励关 / 无锚关
zero = [x['lv'] for x in rows if x['gem'] == 0]
noa = [(x['lv'], x['noa']) for x in rows if x['noa']]
print()
print('【零钻值关】共 %d 关（只出打捞铲或只出无锚项）：%s'
      % (len(zero), ','.join(map(str, zero)) if len(zero) < 40 else '略'))
print('【含无锚项关】%s' % ('；'.join('%d关:%s' % (l, ','.join('%sx%g' % (NOANCHOR[i], n) for i, n in v)) for l, v in noa) or '无'))
top = sorted(rows, key=lambda x: -x['val'])[:8]
print('【价值最高 8 关】%s' % '，'.join('%d关 $%.2f' % (x['lv'], x['val']) for x in top))
worst = sorted([x for x in rows if x['c_a']], key=lambda x: x['val'] / x['c_a'])[:8]
print('【ROI 最差 8 关】%s' % '，'.join('%d关 %.2fx' % (x['lv'], x['val'] / x['c_a']) for x in worst))
