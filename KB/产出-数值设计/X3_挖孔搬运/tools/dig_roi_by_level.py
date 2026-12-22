# -*- coding: utf-8 -*-
"""每关「消费多少刀 / 奖励多少刀 / ROI」——口径 1 USD = 500 钻。"""
import json, io, re

# 道具钻石估值（来源逐条注明，无锚的不猜）
VALUE = {
    '8501001': (200,  '打捞铲：$0.20/个 × 1000钻/USD = 200 钻（☠曾填100=500钻/USD口径）。注：铲子出现在奖励里时本应不计价（消耗品，价值已由关卡奖励体现），此常量仅供反查'),
    '8501002': (0.2,  '核心电量：补给站 500 电量→1 铲(100钻) ⇒ 0.2 钻/点'),
    '19003':   (1000, '传奇技能书：道具表权威值'),
    '52003':   (5000, '万能传奇信物：道具表权威值'),
    '55101':   (600,  '神秘金属：钻石商店 ShopType1031 直购 600 钻'),
    '1142':    (0.03, '驯养经验：钻石商店 ShopType1011 1000 个=30 钻'),
    '1008':    (0.03, '冒险阅历：钻石商店 ShopType1011 1000 个=30 钻'),
}
NO_ANCHOR = {
    '4302':    '养成材料自选宝箱：全服无任何礼包在卖(item_price_from_packs 纯包/准纯包/混合包均 0)，只从玩法产出 ⇒ 无钻锚',
    '4800020': '缚饰自选匣-紫：同上，无钻锚',
    '54001':   '海妖皮肤·紫夜迷航(永久)：皮肤无钻锚',
    '54002':   '海妖皮肤·紫夜迷航(7天)：皮肤无钻锚',
}
USD = 500.0  # 1 USD = 500 钻
SHOVEL_USD = 0.20

D = json.load(io.open('built.json', encoding='utf-8'))
main = sorted([x for x in D['levels'] if 0 < x['lv'] < 9000], key=lambda x: x['lv'])
bonus = sorted([x for x in D['levels'] if x['lv'] < 0], key=lambda x: -x['lv'])

ITEM_RE = re.compile(r'([^+]+?)×([\d]+)')
# rtxt 形如 "万能传奇信物×33 + 养成材料自选宝箱×1"，但没带 ID；从 built.json 重新按 ID 取
import csv
def load(n): return list(csv.reader(io.open('dig/' + n, encoding='utf-8'), delimiter='\t'))
def hdr(rows, key):
    for i, r in enumerate(rows[:12]):
        if key in r: return {n: j for j, n in enumerate(r) if n}, i + 1
    return None, None
rw = load('Reward.tsv'); hr, sr = hdr(rw, 'RewardID')
import collections
BY = collections.defaultdict(list)
for r in rw[sr:]:
    if len(r) > hr['RewardID'] and r[hr['RewardID']].strip().isdigit():
        BY[int(r[hr['RewardID']])].append((r[hr['ItemID']].strip(), r[hr['MinNum']].strip()))
it = load('Item.tsv'); hi, si = hdr(it, 'ID')
NAME = {r[0].strip(): r[hi['Name']] for r in it[si:] if r and r[0].strip()}

def value_of(rid):
    """→ (可估钻值, [无锚道具描述], 明细文本)"""
    if not str(rid).strip().isdigit() or int(rid) == 0:
        return 0.0, [], ''
    gem, unanchored, parts = 0.0, [], []
    for iid, num in BY.get(int(rid), []):
        n = float(num or 0)
        nm = NAME.get(iid, iid)
        if iid in VALUE:
            v = VALUE[iid][0] * n
            gem += v
            parts.append('%s×%g=%s钻' % (nm, n, format(int(v), ',')))
        else:
            unanchored.append('%s×%g' % (nm, n))
            parts.append('%s×%g=?' % (nm, n))
    return gem, unanchored, ' + '.join(parts)

rows = []
tot_cost_usd = tot_gem = 0.0
n_unanchored = 0
for x in main:
    cost_usd = x.get('exp', 0) * SHOVEL_USD
    gem, un, detail = value_of(x['rid'])
    tot_cost_usd += cost_usd; tot_gem += gem
    if un: n_unanchored += 1
    roi = (gem / USD / cost_usd) if cost_usd > 0 else None
    rows.append(dict(lv=x['lv'], exp=x.get('exp', 0), cost=cost_usd, gem=gem,
                     rusd=gem / USD, roi=roi, un=un, detail=detail))

json.dump(rows, io.open('roi_rows.json', 'w', encoding='utf-8'), ensure_ascii=False)

o = io.open('roi_out.txt', 'w', encoding='utf-8')
o.write('口径：1 USD = 500 钻；能量铲 $0.20/个（纯包三档一致锚）\n')
o.write('主线 100 关合计：消费 $%.2f | 可估奖励 %s 钻 = $%.2f | 综合 ROI = %.2fx\n'
        % (tot_cost_usd, format(int(tot_gem), ','), tot_gem / USD, (tot_gem / USD) / tot_cost_usd))
o.write('其中 %d 关的奖励含无钻锚道具（价值未计入，ROI 偏保守）\n\n' % n_unanchored)
o.write('%-5s %-8s %-10s %-14s %-9s %s\n' % ('关', '期望铲', '消费$', '奖励钻值', 'ROI', '奖励明细'))
for r in rows:
    o.write('%-5s %-8s $%-9.2f %-14s %-9s %s\n' % (
        r['lv'], r['exp'], r['cost'], format(int(r['gem']), ',') if r['gem'] else '—',
        ('%.1fx' % r['roi']) if r['roi'] else '—', r['detail'][:60]))
# 里程碑累计
o.write('\n=== 累计 ROI 里程碑 ===\n')
cc = cg = 0.0
for r in rows:
    cc += r['cost']; cg += r['gem']
    if r['lv'] in (5, 10, 20, 30, 40, 50, 60, 70, 80, 85, 90, 100):
        o.write('到第%-4d关: 累计消费 $%-9.2f 累计可估奖励 $%-9.2f 累计ROI %.2fx\n'
                % (r['lv'], cc, cg / USD, (cg / USD) / cc if cc else 0))
o.close()
print(open('roi_out.txt', encoding='utf-8').read()[:600])
