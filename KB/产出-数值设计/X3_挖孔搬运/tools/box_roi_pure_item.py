# -*- coding: utf-8 -*-
"""周年福箱（ActvCrafting 1518 凌霜 / 1519 柳柳）—— 纯道具 ROI（不计钻石）

结论前置：福箱**奖池和兑换店里一颗钻石都没有**，钻石全部来自礼包搭售。
所以「不算钻石」= 把礼包里搭售的钻石(1002)+VIP(2022)归零，产出侧原封不动。

口径：1 USD = 1000 钻（★与官方充值 500 钻/USD 不同，见 reference_x3_roi_valuation.md §一·五）
道具单价：reference_x3_roi_valuation §三(商店实价) + §十三(老店基线列)。
  ★为什么用老店基线而不是弹弹乐列：见输出的「兑换店口径自证」段。
用法：python box_roi_pure_item.py [1518|1519]
"""
import io
import csv
import sys
import collections

sys.stdout.reconfigure(encoding='utf-8')

GPU = 1000.0                 # 唯一换算常量
KEY_PER_USD = 4.0            # 钥匙配置锚：付费全档锁死 4.0 把/$
KEY_USD = 1.0 / KEY_PER_USD  # $0.25/把
BOX = sys.argv[1] if len(sys.argv) > 1 else '1518'

# 老店基线（周年集市 1346-51 就是这张表；深海/马戏/尼罗一字未改）
BASE = {'1002': 1, '11002': 40, '11003': 500, '11004': 400, '11005': 1200,
        '11015': 1200, '11025': 1200, '11035': 1200, '5003': 50,
        '19002': 250, '19003': 500, '55101': 600, '55100': 200, '55000': 5000,
        '52003': 5000, '166004': 17500, '166006': 1200, '154002': 24000,
        '1015': 0.024, '1008': 0.015, '1001': 0.04}
# 弹弹乐店口径（同道具另一套价，仅用于口径自证对照）
PINBALL = dict(BASE)
PINBALL.update({'19003': 1050, '55000': 10200, '166004': 36000,
                '55100': 300, '1015': 0.15, '11003': 2100, '52003': 5100})
NOANCHOR = {'5304302': '鎏金纪年-凌霜(外显)', '53014': '盛宴礼服-柳柳(外显)',
            '5304312': '鎏金纪年-头像框(外显)', '5301412': '盛宴礼服-头像框(外显)',
            '1230': '万能互动信物(全站无付费包-无锚)', '2022': '100VIP点数(不计价)'}


def load(p):
    return list(csv.reader(io.open('snap/' + p, encoding='utf-8'), delimiter='\t'))


def hdr(rows, key):
    for i, r in enumerate(rows[:12]):
        if key in r:
            return {n: j for j, n in enumerate(r) if n}, i + 1
    raise KeyError(key)


it = load('Item__Item.tsv')
hi, si = hdr(it, 'ID')
NAME = {r[0].strip(): r[hi['Name']].strip() for r in it[si:] if r and r[0].strip()}


def nm(i):
    return NAME.get(str(i).strip(), '?')


cf = load('ActvCrafting__ActvCrafting.tsv')
hc, sc = hdr(cf, 'Consume')
box = {r[0].strip(): r for r in cf[sc:] if r and r[0].strip().isdigit()}[BOX]


def g(k):
    return box[hc[k]].strip() if k in hc and len(box) > hc[k] else ''


CONSUME, ITEMNUM, PRODUCT = g('Consume'), int(g('ItemNum') or 1), g('Product')
POOL, OTHER = g('RewardGroup'), g('OtherRewardGroup')

rw = load('Reward__Reward.tsv')
hr, sr = hdr(rw, 'RewardID')
BY = collections.defaultdict(list)
for r in rw[sr:]:
    if len(r) > hr['RewardID'] and r[hr['RewardID']].strip().isdigit():
        BY[r[hr['RewardID']].strip()].append((r[hr['ItemID']].strip(), float(r[hr['MinNum']] or 0)))

# 兑换店：勋章 -> 道具。先用它反推「1 勋章 = 几钻」
ex = load('ActvExchange__ActvExchange.tsv')
he, se = hdr(ex, 'ContentID')
SHOP_CID = '1346' if BOX == '1518' else '1347'
SLOTS = []
for r in ex[se:]:
    if not r or not r[0].strip().isdigit():
        continue
    gg = {k: (r[v].strip() if len(r) > v else '') for k, v in he.items()}
    if gg.get('NeedItem') != PRODUCT or gg.get('ContentID') != SHOP_CID:
        continue
    SLOTS.append(dict(sid=r[0].strip(), item=gg.get('ChangeItem'),
                      num=float(gg.get('ChangeItemNum') or 0),
                      price=float(gg.get('NeedItemNum') or 0),
                      limit=int(gg.get('Limit') or 0)))


def rates(P):
    ok = []
    for x in SLOTS:
        if x['item'] in NOANCHOR or not x['price']:
            continue
        v = P.get(x['item'], 0) * x['num'] / x['price']
        if v:
            ok.append((v, x))
    ok.sort(key=lambda t: -t[0])
    marg = max([v for v, x in ok if x['limit'] >= 9999] or [0])
    return ok, marg


def spend(medals, P):
    ok, _ = rates(P)
    got, det, left = 0.0, [], medals
    for rate, x in ok:
        cap = x['limit'] if x['limit'] > 0 else 10 ** 9
        k = min(cap, int(left // x['price']))
        if k <= 0:
            continue
        left -= k * x['price']
        got += k * P.get(x['item'], 0) * x['num']
        det.append((x, k, k * P.get(x['item'], 0) * x['num'], rate))
    return got, det, left


# 开箱奖池
cr = load('ActvCrafting__ActvCraftingReward.tsv')
hcr, scr = hdr(cr, 'Group')
POOLROWS = [r for r in cr[scr:] if r and len(r) > hcr['Group'] and r[hcr['Group']].strip() == POOL]
TW = sum(int(r[hcr['Weight']] or 0) for r in POOLROWS)


def pool_ev(P, medal_gem):
    """单次开箱期望钻值。勋章按 medal_gem 折算；外显与无锚项计 0 并单列概率。"""
    ev, medals, cos = 0.0, 0.0, 0.0
    for r in POOLROWS:
        i, n = r[hcr['ItemID']].strip(), float(r[hcr['ItemNum']] or 0)
        p = int(r[hcr['Weight']] or 0) / TW
        if i == PRODUCT:
            medals += n * p
            ev += n * medal_gem * p
        elif i in NOANCHOR:
            cos += p
        else:
            ev += P.get(i, 0) * n * p
    return ev, medals, cos


# 阶段奖
orw = load('ActvCrafting__ActvCraftingOtherReward.tsv')
ho, so = hdr(orw, 'NeedTime')
TIERS = sorted([(int(r[ho['NeedTime']] or 0), r[ho['RewardID']].strip())
                for r in orw[so:] if r and len(r) > ho['Group'] and r[ho['Group']].strip() == OTHER])


def tiers_upto(n, P, medal_gem):
    val, medals = 0.0, 0.0
    for th, rid in TIERS:
        if th > n:
            continue
        for i, num in BY.get(rid, []):
            if i == PRODUCT:
                medals += num
                val += num * medal_gem
            elif i not in NOANCHOR:
                val += P.get(i, 0) * num
    return val, medals


if __name__ == '__main__':
    P = BASE
    ok, MEDAL = rates(P)
    print('=' * 104)
    print('周年福箱 ActvCrafting %s — 消耗 %s(%s)x%d/次 -> 产出 %s(%s) | 奖池组 %s | 阶段组 %s | 兑换店 CID %s'
          % (BOX, CONSUME, nm(CONSUME), ITEMNUM, PRODUCT, nm(PRODUCT), POOL, OTHER, SHOP_CID))
    print('钥匙成本锚 %.1f 把/$ = $%.4f/把（付费全档锁死，无套利空间） | 1 USD = %d 钻'
          % (KEY_PER_USD, KEY_USD, GPU))
    print('=' * 104)

    print()
    print('【★关键前提】奖池 %d 项、兑换店 %d 档，**没有任何一项是钻石(1002)**。'
          % (len(POOLROWS), len(SLOTS)))
    print('  => 福箱的钻石**全部来自礼包搭售**（130063-67 / 211110-120 / 800015-34 每档都带钻+VIP）。')
    print('  => 「不算钻石」= 礼包搭售钻归零，产出侧原封不动（本来就没钻）。')

    print()
    print('【兑换店口径自证】%s 各档折算「钻值/勋章」：' % SHOP_CID)
    print('%-8s %-9s %-26s %-8s %-9s %-8s %-11s %s'
          % ('档ID', '道具', '名称', '数量', '单价勋章', 'Limit', '老店基线', '弹弹乐口径'))
    for x in sorted(SLOTS, key=lambda x: x['price']):
        b = BASE.get(x['item'], 0) * x['num'] / x['price'] if x['price'] else 0
        q = PINBALL.get(x['item'], 0) * x['num'] / x['price'] if x['price'] else 0
        tag = NOANCHOR.get(x['item'], '')
        print('%-8s %-9s %-26s %-8g %-9g %-8s %-11s %s'
              % (x['sid'], x['item'], (tag or nm(x['item']))[:26], x['num'], x['price'],
                 x['limit'], '%.2f' % b if b else '无锚', ('%.2f' % q) if q else '无锚'))
    bs = [BASE.get(x['item'], 0) * x['num'] / x['price'] for x in SLOTS
          if x['item'] not in NOANCHOR and x['price'] and BASE.get(x['item'], 0)]
    qs = [PINBALL.get(x['item'], 0) * x['num'] / x['price'] for x in SLOTS
          if x['item'] not in NOANCHOR and x['price'] and PINBALL.get(x['item'], 0)]
    print('  老店基线：%d 档落在 %.2f~%.2f 钻/勋章（离散 %.2fx）'
          % (len(bs), min(bs), max(bs), max(bs) / min(bs)))
    print('  弹弹乐口径：%.2f~%.2f 钻/勋章（离散 %.2fx）'
          % (min(qs), max(qs), max(qs) / min(qs)))
    print('  边际勋章价（Limit>=9999 的无限档）= **%.3f 钻/枚 = $%.6f**' % (MEDAL, MEDAL / GPU))
    print('  最优档（受限购，性价比降序前 5）：')
    for rate, x in ok[:5]:
        print('    %-8s %-24s %.3f 钻/勋章  Limit=%s（吃满需 %s 枚）'
              % (x['sid'], nm(x['item'])[:24], rate, x['limit'],
                 '{:,}'.format(int(x['price'] * x['limit'])) if x['limit'] > 0 else '不限'))

    ev, med_per, cos_p = pool_ev(P, MEDAL)
    print()
    print('【开箱奖池 %s】总权重 %d | 单次期望 %.2f 钻 = $%.4f' % (POOL, TW, ev, ev / GPU))
    print('%-9s %-24s %-8s %-9s %-10s %-12s %s'
          % ('道具', '名称', '数量', '权重', '概率', '单价钻', '贡献钻/次'))
    for r in sorted(POOLROWS, key=lambda r: -int(r[hcr['Weight']] or 0)):
        i, n = r[hcr['ItemID']].strip(), float(r[hcr['ItemNum']] or 0)
        w = int(r[hcr['Weight']] or 0)
        u = MEDAL if i == PRODUCT else (0 if i in NOANCHOR else P.get(i, 0))
        print('%-9s %-24s %-8g %-9d %-10s %-12s %s'
              % (i, (NOANCHOR.get(i) or nm(i))[:24], n, w, '%.4f%%' % (w / TW * 100),
                 ('%.2f' % u) if u else '外显无锚', '%.2f' % (u * n * w / TW)))
    print('-' * 104)
    print('单次开箱：成本 $%.4f | 期望产出 $%.4f => **开箱段 ROI %.2fx**'
          % (KEY_USD, ev / GPU, (ev / GPU) / KEY_USD))
    print('  另有 %.4f%% 概率出核心大奖外显（外显无钻锚，按口径单列不并入）' % (cos_p * 100))
    print('  其中勋章贡献：%.2f 枚/次 x %.3f 钻 = %.2f 钻/次（占 %.1f%%）'
          % (med_per, MEDAL, med_per * MEDAL, med_per * MEDAL / ev * 100))

    print()
    print('【阶段奖 %s】%d 档（NeedTime = 累计开箱次数）' % (OTHER, len(TIERS)))
    print('%-9s %-50s %-12s %s' % ('开箱数', '内容', '钻值', '折$'))
    for th, rid in TIERS:
        v = 0.0
        desc = []
        for i, num in BY.get(rid, []):
            u = MEDAL if i == PRODUCT else (0 if i in NOANCHOR else P.get(i, 0))
            v += u * num
            desc.append('%sx%g%s' % ((NOANCHOR.get(i) or nm(i))[:16], num, '' if u else '(无锚)'))
        print('%-9d %-50s %-12s %s' % (th, ' + '.join(desc)[:50], '{:,.0f}'.format(v), '$%.2f' % (v / GPU)))

    print()
    print('=' * 104)
    print('【纯道具 ROI 总账】钥匙 $%.4f/把，逐个开箱数结算（含阶段奖；礼包搭售钻已归零）' % KEY_USD)
    print('=' * 104)
    print('%-9s %-11s %-12s %-12s %-13s %-12s %s'
          % ('开箱数', '成本$', '奖池$', '阶段奖$', '合计产出$', '纯道具ROI', '含钻ROI'))
    for n in (50, 100, 200, 400, 500, 800, 1000, 1500, 2400, 5000):
        cost = n * ITEMNUM * KEY_USD
        pv = ev * n / GPU
        tv, _ = tiers_upto(n, P, MEDAL)
        tv /= GPU
        tot = pv + tv
        gem = cost * 0.5     # 130063-67 族：每 4 把钥匙($1) 附带 500 钻($0.50)
        print('%-9d %-11s %-12s %-12s %-13s %-12s %s'
              % (n, '%.2f' % cost, '%.2f' % pv, '%.2f' % tv, '%.2f' % tot,
                 '**%.2fx**' % (tot / cost), '%.2fx' % ((tot + gem) / cost)))
