# -*- coding: utf-8 -*-
"""福箱纯道具 ROI —— 口径敏感度 + 勋章按「最优兑换受限购」结算（§一·六 裁定口径）

box_roi_pure_item.py 用的是边际勋章价(24钻)，本脚本改用「按性价比降序吃满限购」，
并对 52003 万能传奇信物 做双口径敏感度（兑换店 5000钻 vs 货架众数 2000钻）。
用法：python box_roi_sensitivity.py [1518|1519]
"""
import sys
import importlib

sys.stdout.reconfigure(encoding='utf-8')
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '1518']
M = importlib.import_module('box_roi_pure_item')

BOX = M.BOX
KEY_USD, GPU = M.KEY_USD, M.GPU
POOL_N = 3.25          # 勋章/次（10x9.9998% + 500x0.45%）


def build(shen):
    """shen = 52003 单价（钻）"""
    P = dict(M.BASE)
    P['52003'] = shen
    ok, marg = M.rates(P)
    return P, ok, marg


def medals_at(n, P, medal_gem):
    """累计 n 次开箱拿到的勋章总数（奖池 + 阶段奖）"""
    pool_m = 0.0
    for r in M.POOLROWS:
        i = r[M.hcr['ItemID']].strip()
        if i == M.PRODUCT:
            pool_m += float(r[M.hcr['ItemNum']] or 0) * int(r[M.hcr['Weight']] or 0) / M.TW
    pool_m *= n
    tier_m = 0.0
    for th, rid in M.TIERS:
        if th <= n:
            tier_m += sum(num for i, num in M.BY.get(rid, []) if i == M.PRODUCT)
    return pool_m, tier_m


def nonmedal(n, P):
    """非勋章产出钻值（奖池 + 阶段奖），外显不计"""
    ev = 0.0
    for r in M.POOLROWS:
        i, num = r[M.hcr['ItemID']].strip(), float(r[M.hcr['ItemNum']] or 0)
        if i == M.PRODUCT or i in M.NOANCHOR:
            continue
        ev += P.get(i, 0) * num * int(r[M.hcr['Weight']] or 0) / M.TW
    ev *= n
    for th, rid in M.TIERS:
        if th > n:
            continue
        for i, num in M.BY.get(rid, []):
            if i != M.PRODUCT and i not in M.NOANCHOR:
                ev += P.get(i, 0) * num
    return ev


print('=' * 104)
print('福箱 %s 纯道具 ROI —— 勋章按「最优兑换·吃满限购」结算 + 52003 双口径敏感度' % BOX)
print('=' * 104)
print('钥匙 $%.4f/把（4.0把/$ 配置锚）| 1 USD = %d 钻 | 钻石全在礼包搭售，产出侧本来无钻' % (KEY_USD, GPU))

for shen, tag in ((5000, '兑换店口径 52003=5000钻($5.00/个)'),
                  (2000, '货架众数口径 52003=2000钻($2.00/个) ★§十五实测')):
    P, ok, marg = build(shen)
    print()
    print('#' * 104)
    print('# %s' % tag)
    print('#' * 104)
    print('勋章最优兑换序（性价比降序，Limit 约束）：')
    for rate, x in ok[:6]:
        print('  %-8s %-22s %7.2f 钻/勋章  Limit=%-6s 吃满耗 %s 枚'
              % (x['sid'], M.nm(x['item'])[:22], rate, x['limit'],
                 '{:,}'.format(int(x['price'] * x['limit'])) if x['limit'] > 0 else '不限'))
    print('  边际价（无限档）= %.2f 钻/勋章' % marg)
    print()
    print('%-8s %-10s %-11s %-11s %-11s %-12s %-11s %-11s %s'
          % ('开箱数', '成本$', '勋章数', '非勋章$', '勋章兑得$', '合计产出$', '纯道具ROI', '含钻ROI', '未花勋章'))
    for n in (50, 100, 200, 400, 500, 800, 1000, 1500, 2400, 5000):
        cost = n * M.ITEMNUM * KEY_USD
        pm, tm = medals_at(n, P, marg)
        med = pm + tm
        got, det, left = M.spend(med, P)
        nm_ = nonmedal(n, P)
        tot = (nm_ + got) / GPU
        gem = cost * 0.5
        print('%-8d %-10s %-11s %-11s %-11s %-12s %-11s %-11s %s'
              % (n, '%.2f' % cost, '{:,.0f}'.format(med), '%.2f' % (nm_ / GPU),
                 '%.2f' % (got / GPU), '%.2f' % tot,
                 '**%.2fx**' % (tot / cost), '%.2fx' % (tot + gem) if False else '%.2fx' % ((tot + gem) / cost),
                 '{:,.0f}'.format(left)))
    # 1000 次的兑换明细
    P, ok, marg = build(shen)
    pm, tm = medals_at(1000, P, marg)
    got, det, left = M.spend(pm + tm, P)
    print()
    print('  【开箱 1000 次的勋章去向】共 %s 枚（奖池 %s + 阶段奖 %s）'
          % ('{:,.0f}'.format(pm + tm), '{:,.0f}'.format(pm), '{:,.0f}'.format(tm)))
    for x, k, v, rate in det:
        print('    %-8s %-22s x%-6d 耗 %-8s 枚  得 %s 钻 ($%.2f)'
              % (x['sid'], M.nm(x['item'])[:22], k, '{:,}'.format(int(k * x['price'])),
                 '{:,.0f}'.format(v), v / GPU))
    print('    剩余未花 %s 枚（可留到下期，按 §福箱结算 24.8%% 未花是常态）' % '{:,.0f}'.format(left))
