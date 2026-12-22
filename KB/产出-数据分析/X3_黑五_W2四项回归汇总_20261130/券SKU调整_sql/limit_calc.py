"""限购放开：两券在售挂券包的限购、触顶、触顶后又买原价、持券余量、放开后的让利敞口（只读，复用已拉数据）。
双倍券：stage_user（每人领券/用券）+ raw/dbl_pair_user（每人每对 单数/双倍包单数）。
折扣券：折扣券一期 cov_orders（逐单，带 disc）+ user_panel（每人用券/返券/期末回收余券）。
输出 raw/limit_calc.json，由 build_add.py 合进 gt.limit。"""
import json, collections
DB = r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_双倍券回归_20261130"
DS = r"C:\ADHD_agent\KB\产出-数据分析\X3_黑五_折扣券一期回归_20261130\sql\raw"
dcalc = json.load(open('raw/dbl_calc.json', encoding='utf-8'))
keep = [r for r in dcalc['rows'] if r['coupon_pack'] not in ('3740017', '3740018', '3740019')]
su = {x['user_id']: x for x in json.load(open(DB + r"\data\stage_user.json", encoding='utf-8'))['data']}
pu = json.load(open('raw/dbl_pair_user.json', encoding='utf-8'))['rows']
by = collections.defaultdict(list)
for x in pu:
    by[x['orig']].append(x)
out = {'dbl': [], 'dis': []}
# 全体双倍券买家的余券
cbuyers = [u for u in su.values() if (u['cp_n'] or 0) > 0]
left_all = sum(1 for u in cbuyers if (u['got'] or 0) - (u['used'] or 0) >= 1)
out['dbl_buyers_total'] = len(cbuyers)
out['dbl_buyers_with_left_coupon'] = left_all
out['dbl_buyers_used_all6'] = sum(1 for u in cbuyers if (u['used'] or 0) >= 6)
out['dbl_buyers_got_eq_used'] = sum(1 for u in cbuyers if (u['got'] or 0) - (u['used'] or 0) <= 0)
for r in keep:
    us = [x for x in by[r['orig_pack']] if x['n_cpn'] >= 1]
    n = len(us)
    left = [x for x in us if (su.get(x['user_id'], {}).get('got') or 0) - (su.get(x['user_id'], {}).get('used') or 0) >= 1]
    both = [x for x in us if x['n'] - x['n_cpn'] >= 1]
    both_left = [x for x in both if x in left]
    out['dbl'].append(dict(coupon_pack=r['coupon_pack'], orig_pack=r['orig_pack'], name=r['name'], price=r['price'],
        limit_now='每期 1（服务端 couponPackInstances.purchased 布尔，写死，不读 BuyCount）', cpn_buyers=n,
        touch_rate_pct=100.0 if n else None,
        touch_and_orig_fullprice=len(both), touch_and_orig_pct=round(len(both) / n * 100, 1) if n else None,
        touch_with_left_coupon=len(left), touch_with_left_coupon_pct=round(len(left) / n * 100, 1) if n else None,
        touch_orig_and_left=len(both_left),
        orig_fullprice_orders_by_touch=sum(x['n'] - x['n_cpn'] for x in both)))

# 折扣券
cov = json.load(open(DS + r"\cov_orders.json", encoding='utf-8'))['rows']
panel = {x['user_id']: x for x in json.load(open(DS + r"\user_panel.json", encoding='utf-8'))['rows']}
W0, W1 = '2026-11-26 08:00:00', '2026-11-29 08:00:00'
import datetime
def gday(t):
    d = datetime.datetime.strptime(t[:19], '%Y-%m-%d %H:%M:%S') - datetime.timedelta(hours=8)
    return d.date().isoformat()
LIM = {'207104': 1, '207106': 1, '207108': 1, '207110': 1, '207112': 5, '280002': 1, '280004': 1, '280005': 1}
LIMSRC = {'2071': 'Pack.BuyCount（207112=5，其余=1）× ActvOnline 102818.PackDailyRefresh=1 ⇒ 每天', '2800': 'Pack.BuyCount 空；存钱罐按 piggyBankLastBuyTime 每日一次（memory reference_x3_pack_allowance_discount，发货时写、下单不校验），数据侧看单人单日最多几单'}
DISC = {'207104': 1.0, '207106': 2.0, '207108': 5.0, '207110': 15.0, '207112': 25.0, '280002': 5.0, '280004': 15.0, '280005': 25.0}
ud = collections.defaultdict(lambda: collections.Counter())
uall = collections.defaultdict(lambda: collections.Counter())
for x in cov:
    t = x['created_at'][:19]
    if not (W0 <= t < W1) or x['iap_id'] not in LIM:
        continue
    ud[x['iap_id']][(x['user_id'], gday(t))] += 1
    uall[x['iap_id']][(x['user_id'], 'disc' if x['disc'] else 'full')] += 1
out['dis_users_used'] = sum(1 for u in panel.values() if (u['use78'] or 0) + (u['use79'] or 0) > 0)
out['dis_users_rebate10'] = sum(1 for u in panel.values() if (u['rebate'] or 0) >= 10)
used_users = [u for u in panel.values() if (u['use78'] or 0) + (u['use79'] or 0) > 0]
out['dis_users_used_with_left'] = sum(1 for u in used_users if (u['recyc'] or 0) >= 1)
for p, lim in LIM.items():
    days = collections.defaultdict(set); maxday = 0
    for (u, d), c in ud[p].items():
        days[u].add(d); maxday = max(maxday, c)
    buyers = list(days)
    full_days = [u for u in buyers if sum(1 for d in days[u] if ud[p][(u, d)] >= lim) == 3]   # 3 天天天买满
    any_full = [u for u in buyers if any(ud[p][(u, d)] >= lim for d in days[u])]
    disc_and_full = [u for u in buyers if uall[p][(u, 'disc')] and uall[p][(u, 'full')]]
    left = [u for u in full_days if (panel.get(u, {}).get('recyc') or 0) >= 1]
    out['dis'].append(dict(pack=p, limit_now=f"每天 {lim}", limit_src=LIMSRC[p[:4]], buyers=len(buyers), max_orders_user_day=maxday,
        touch_anyday=len(any_full), touch_anyday_pct=round(len(any_full) / len(buyers) * 100, 1) if buyers else None,
        touch_3of3=len(full_days), touch_3of3_pct=round(len(full_days) / len(buyers) * 100, 1) if buyers else None,
        disc_and_fullprice=len(disc_and_full),
        touch3_with_left_coupon=len(left), give_per_use=DISC[p], buyer_days=len(ud[p]),
        exposure_if_n2_upper=round(len(ud[p]) * DISC[p], 2), exposure_if_n2_touch3=round(len(full_days) * 3 * DISC[p], 2)))
json.dump(out, open('raw/limit_calc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print({k: v for k, v in out.items() if not isinstance(v, list)})
for r in out['dbl']: print(r['coupon_pack'], r['name'], r['cpn_buyers'], r['touch_and_orig_fullprice'], r['touch_and_orig_pct'], r['touch_with_left_coupon_pct'], r['touch_orig_and_left'])
for r in out['dis']: print(r['pack'], r['limit_now'], r['buyers'], r['max_orders_user_day'], r['touch_anyday_pct'], r['touch_3of3'], r['touch_3of3_pct'], r['disc_and_fullprice'], r['touch3_with_left_coupon'])
