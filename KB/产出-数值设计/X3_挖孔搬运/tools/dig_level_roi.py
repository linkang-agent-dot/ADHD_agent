# -*- coding: utf-8 -*-
"""每关：消耗铲子 / 铲子美刀价值 / 奖励价值 / ROI  —— 口径 1 USD = 1000 钻，能量铲 $0.20/个"""
import csv, io, json, collections

GPU = 1000.0
SHOVEL_USD = 0.20
# 钻石估值（来源见 KB 18_ 文档）
GEM = {
    '8501001': 200,      # 打捞铲 $0.20 × 1000钻/USD = 200钻（☠曾误填100=500钻/USD口径，逐关/分段ROI虚高一倍）
    '8501002': 0.2,      # 核心电量（补给站 500 电量→1 铲）
    '19003': 1000,       # 传奇技能书
    '52003': 5000,       # 万能传奇信物
    '55101': 600,        # 神秘金属
    '55100': 300,        # 高级木板
    '11004': 800,        # 1小时通用加速
    '1142': 0.03,        # 驯养经验
    '1008': 0.03,        # 冒险阅历
    '8501003': 6400,     # ★深海自选箱：5选1取最优 = 加速x8 = 6,400
    '1002': 1,           # 钻石
}
NO_ANCHOR = {'4800020': '缚饰自选匣-紫', '54001': '海妖皮肤(永久)', '54002': '海妖皮肤(7天)', '2022': 'VIP点数'}

def load(n): return list(csv.reader(io.open('dig/' + n, encoding='utf-8'), delimiter='\t'))
def hdr(rows, key):
    for i, r in enumerate(rows[:12]):
        if key in r: return {n: j for j, n in enumerate(r) if n}, i + 1
    return None, None

rw = load('Reward.tsv'); hr, sr = hdr(rw, 'RewardID')
BY = collections.defaultdict(list)
for r in rw[sr:]:
    if len(r) > hr['RewardID'] and r[hr['RewardID']].strip().isdigit():
        BY[int(r[hr['RewardID']])].append((r[hr['ItemID']].strip(), float(r[hr['MinNum']] or 0)))
it = load('Item.tsv'); hi, si = hdr(it, 'ID')
NAME = {r[0].strip(): r[hi['Name']] for r in it[si:] if r and r[0].strip()}

D = json.load(io.open('built.json', encoding='utf-8'))
main = sorted([x for x in D['levels'] if 0 < x['lv'] < 9000], key=lambda x: x['lv'])
bonus = sorted([x for x in D['levels'] if x['lv'] < 0], key=lambda x: -x['lv'])

def val(rid):
    gem = 0.0; parts = []; un = []
    for iid, n in BY.get(int(rid) if str(rid).strip().isdigit() else -1, []):
        nm = NAME.get(iid, iid)
        if iid in GEM:
            v = GEM[iid] * n; gem += v
            parts.append('%s×%g' % (nm, n))
        else:
            un.append('%s×%g' % (nm, n)); parts.append('%s×%g(无锚)' % (nm, n))
    return gem, parts, un

rows = []
for x in main:
    exp = x.get('exp', 0)
    cost_gem = exp * GEM['8501001']
    g, parts, un = val(x['rid'])
    rows.append(dict(lv=x['lv'], cost_n=x['cost'], exp=exp, cost_usd=exp * SHOVEL_USD,
                     cost_gem=cost_gem, gem=g, usd=g / GPU,
                     roi=(g / cost_gem) if cost_gem else None, items=' + '.join(parts), un=un))

json.dump(rows, io.open('levelroi.json', 'w', encoding='utf-8'), ensure_ascii=False)
o = io.open('levelroi.txt', 'w', encoding='utf-8')
o.write('口径：1 USD = 1000 钻 · 能量铲 $0.20/个 · 深海自选箱 8501003 = 6,400 钻（5选1取最优）\n')
tc = tg = 0.0
o.write('%-4s %-6s %-8s %-10s %-11s %-9s %-7s %s\n' % ('关', '单格', '期望铲', '消耗$', '奖励钻值', '奖励$', 'ROI', '奖励内容'))
for r in rows:
    tc += r['cost_usd']; tg += r['gem']
    o.write('%-4s %-6s %-8s $%-9.2f %-11s $%-8.2f %-7s %s\n' % (
        r['lv'], r['cost_n'], r['exp'], r['cost_usd'],
        '{:,}'.format(int(r['gem'])), r['usd'],
        ('%.2fx' % r['roi']) if r['roi'] else '—', r['items'][:56]))
o.write('\n合计：消耗 $%.2f | 奖励 %s 钻 = $%.2f | 全程 ROI %.2fx\n' % (tc, '{:,}'.format(int(tg)), tg / GPU, tg / (tc * GPU)))
un_lv = [r['lv'] for r in rows if r['un']]
o.write('仍含无锚道具的关（%d 个）：%s\n' % (len(un_lv), un_lv))
# 分段
o.write('\n分段 ROI：\n')
for lo, hi in [(1, 10), (11, 20), (21, 30), (31, 50), (51, 70), (71, 85), (86, 100)]:
    seg = [r for r in rows if lo <= r['lv'] <= hi and r['cost_gem'] > 0]
    if seg:
        o.write('  L%-3d-%-3d  消耗 $%-8.2f  奖励 $%-9.2f  ROI %.2fx\n' % (
            lo, hi, sum(s['cost_usd'] for s in seg), sum(s['gem'] for s in seg) / GPU,
            sum(s['gem'] for s in seg) / sum(s['cost_gem'] for s in seg)))
# 里程碑累计
o.write('\n累计里程碑：\n')
cc = cg = 0.0
for r in rows:
    cc += r['cost_usd']; cg += r['gem']
    if r['lv'] in (5, 10, 20, 29, 30, 50, 70, 85, 100):
        o.write('  到第%-4d关  累计消耗 $%-9.2f  累计奖励 $%-9.2f  累计 ROI %.2fx\n' % (
            r['lv'], cc, cg / GPU, cg / (cc * GPU)))
o.close()
print(io.open('levelroi.txt', encoding='utf-8').read()[:400])
