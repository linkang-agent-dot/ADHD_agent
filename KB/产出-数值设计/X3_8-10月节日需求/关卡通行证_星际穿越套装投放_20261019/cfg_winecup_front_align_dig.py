# -*- coding: utf-8 -*-
"""猜酒杯 L2-29 关卡奖励对齐挖孔同关位（10-21 用户：「前面加速包刚给多了」→ 选「对齐挖孔同位」）。
为什么：!4108 按「0.7x × 折算消耗」倒推前段奖励，但 L1-25 玩家花的是免费券（没有美元锚），倒推出每关 1h 加速 8-13 个，前 20 关奖励 $190 vs 挖孔 $43。
规则：品类沿用现版（加速小关=1h 加速），数量照挖孔 df 同关位：加速小关统一 1h×2；信物/技能书/经验/金属关数量取挖孔同关；
纪念卡关 L10/L20 撤掉 !4108 补的加速行（挖孔同位只给卡）；自选箱关按挖孔同位钻值折算（最少 1）。L1 与 L30+ 不动。
usage: python cfg_winecup_front_align_dig.py <worktree> [--apply]
"""
import io, sys, json, collections
sys.stdout.reconfigure(encoding='utf-8')
WT = sys.argv[1].rstrip('/'); APPLY = '--apply' in sys.argv
ROOT = WT + '/gdconfig/tsv/'
GEM = {'8501001': 200, '19003': 1000, '52003': 5000, '55101': 600, '55100': 300, '11004': 800, '11002': 800 / 12, '11003': 400,
       '1142': 0.03, '1008': 0.03, '8501003': 6400, '9201004': 6400, '1002': 1}
def load(n):
    raw = io.open(ROOT + n, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl
RW, nl = load('Reward__Reward.tsv')
rows_of = collections.defaultdict(list)
for i, l in enumerate(RW):
    c = l.split('\t')
    if len(c) > 5 and c[1].isdigit(): rows_of[c[1]].append(i)
LV, _ = load('ActvWineCup__ActvWineCupLevel.tsv')
wc = {int(c[1]): c[4] for c in (l.split('\t') for l in LV) if len(c) > 4 and c[0].isdigit()}
D = json.load(io.open(r'C:/ADHD_agent/KB/产出-数值设计/X3_挖孔搬运/tools/built.json', encoding='utf-8'))
dig_rid = {x['lv']: str(x['rid']) for x in D['levels'] if 0 < x['lv'] < 9000}
def dig_val(L): return sum(GEM.get(RW[i].split('\t')[3], 0) * float(RW[i].split('\t')[5]) for i in rows_of[dig_rid[L]])
def dig_qty(L, iid): return sum(float(RW[i].split('\t')[5]) for i in rows_of[dig_rid[L]] if RW[i].split('\t')[3] == iid)
drop = []
for L in range(2, 30):
    rg = wc[L]; dv = dig_val(L)
    for i in rows_of[rg]:
        c = RW[i].split('\t'); iid = c[3]
        if iid not in GEM: continue
        if iid == '11004':
            if L in (10, 20):
                drop.append(i); print('L%d 撤 11004×%s（挖孔同位只给纪念卡）' % (L, c[5])); continue
            q = 2
        elif dig_qty(L, iid) > 0:
            q = int(dig_qty(L, iid))
        else:
            q = max(1, int(round(dv / GEM[iid]))) if iid not in ('1142', '1008') else max(1000, int(round(dv / GEM[iid] / 1000.0)) * 1000)
        if str(q) != c[5]:
            print('L%d %s×%s → ×%d（挖孔同位 $%.2f）' % (L, iid, c[5], q, dv / 1000))
            c[5] = str(q)
            c[11] = '猜酒杯 Level %d 通关奖励：%s×%d（10-21 用户「前面加速包刚给多了」：免费券段对齐挖孔同关位，加速小关统一 1h×2）' % (L, iid, q)
            RW[i] = '\t'.join(c)
if APPLY:
    for i in drop:
        g = RW[i].split('\t')[1]; ids = sorted(int(RW[j].split('\t')[0]) for j in rows_of[g])
        assert int(RW[i].split('\t')[0]) == ids[-1], '只删组内最后一行才能保持行号连续'
    RW = [l for k, l in enumerate(RW) if k not in set(drop)]
    io.open(ROOT + 'Reward__Reward.tsv', 'wb').write(nl.join(RW).encode('utf-8'))
    print('applied')
