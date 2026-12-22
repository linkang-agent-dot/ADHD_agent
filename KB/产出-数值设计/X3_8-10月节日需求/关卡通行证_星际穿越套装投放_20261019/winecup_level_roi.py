# -*- coding: utf-8 -*-
"""猜酒杯逐关 ROI（10-21 用户：「前四关数值为啥是 4423」「每关对应的 ROI 过一下」）。
口径同挖孔 dig_level_roi.py：1 USD = 1000 钻（节日数值表口径）；朗姆酒券 $2.00/张（$99.99 锚点礼包 920115 = 50 券，
与挖孔 13705 $99.99=600 铲 同结构，坑深比 12）；期望用券 = 不用放大镜时 N 杯的期望（econ.py T 表）。
无钻锚：纪念卡 / 皮肤 单列不并入。usage: python winecup_level_roi.py [ref=origin/dev_festival] > out.txt
"""
import io, subprocess, sys, collections, json
sys.stdout.reconfigure(encoding='utf-8')
REF = sys.argv[1] if len(sys.argv) > 1 else 'origin/dev_festival'
GPU, TICKET_USD = 1000.0, 2.40
T = {3: 5.52, 4: 8.73, 5: 12.49, 6: 17.07, 7: 22.12}
GEM = {'9201001': TICKET_USD * GPU, '52003': 5000, '55101': 600, '19003': 1000, '11002': 800 / 12, '11003': 400, '11004': 800,
       '1142': 0.03, '1008': 0.03, '9201004': 6400, '55014': 800}
NO_ANCHOR = {'180110', '5301705'}
def tsv(n): return [l.split('\t') for l in subprocess.run(['git', '-C', 'C:/x3-project', 'show', '%s:gdconfig/tsv/%s' % (REF, n)], capture_output=True).stdout.decode('utf-8').splitlines()]
NAME = {c[0]: c[1] for c in tsv('Item__Item.tsv') if len(c) > 1}
BY = collections.defaultdict(list)
for c in tsv('Reward__Reward.tsv'):
    if len(c) > 5 and c[1].isdigit(): BY[c[1]].append((c[3], float(c[5] or 0)))
rows = []
for c in tsv('ActvWineCup__ActvWineCupLevel.tsv'):
    if not c[0].isdigit(): continue
    L, n, rg = int(c[1]), int(c[2]), c[4]
    gem, parts, un = 0.0, [], []
    for iid, k in BY[rg]:
        nm = NAME.get(iid, iid)
        if iid in GEM: gem += GEM[iid] * k; parts.append('%s×%g' % (nm, k))
        else: un.append('%s×%g' % (nm, k)); parts.append('%s×%g(无锚)' % (nm, k))
    t = T[n]
    rows.append(dict(lv=L, cups=n, t=t, cost=t * TICKET_USD, usd=gem / GPU, roi=gem / GPU / (t * TICKET_USD), items=' + '.join(parts), un=un, show=(c[6] if len(c) > 6 else '')))
json.dump(rows, io.open(__file__.replace('.py', '_out.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('关 杯 期望券 消耗$ 奖励$ ROI 奖励')
for r in rows: print('%d %d %.1f %.1f %.2f %.2fx %s' % (r['lv'], r['cups'], r['t'], r['cost'], r['usd'], r['roi'], r['items']))
print('\n分段：')
for lo, hi in [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50), (51, 60), (61, 70), (71, 80), (81, 90), (91, 100)]:
    s = [r for r in rows if lo <= r['lv'] <= hi]
    print('L%d-%d 消耗$%.0f 奖励$%.0f ROI %.2fx' % (lo, hi, sum(x['cost'] for x in s), sum(x['usd'] for x in s), sum(x['usd'] for x in s) / sum(x['cost'] for x in s)))
tc, tu = sum(r['cost'] for r in rows), sum(r['usd'] for r in rows)
print('全程 消耗$%.0f 奖励$%.0f ROI %.2fx' % (tc, tu, tu / tc))
