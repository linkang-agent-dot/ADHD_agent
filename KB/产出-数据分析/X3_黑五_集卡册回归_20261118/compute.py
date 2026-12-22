# 只读 data/*.json，计算全部指标落 gt.json（一个数只算一次；报告只抄 gt.json）
import json, statistics
from collections import defaultdict, Counter
from pathlib import Path
P = Path(__file__).resolve().parent
D = lambda n: json.load(open(P / 'data' / (n + '.json'), encoding='utf-8'))
cards = {('Card_' + c['Id']): c for c in json.load(open(P / 'cfg_cards.json', encoding='utf-8'))}
GROUPS = ['11071017', '11071018', '11071019', '11071020', '11071021', '11071022']
GNAME = {'11071017': '第1章 丰收晚宴', '11071018': '第2章 秋收集市', '11071019': '第3章 炉火团聚',
         '11071020': '第4章 黑金集市', '11071021': '第5章 黑金珍藏', '11071022': '第6章 黑金之夜'}
RS = ['1超R', '2大R', '3中R', '4小R', '5非R']
GEM_USD = 500  # 1 USD = 500 钻（充值口径，reference_x3_roi_valuation §一）
gt = {'meta': {
    'window_main_bj': '2026-11-16 08:00 ~ 2026-11-19 08:00（北京）',
    'window_main_utc': '2026-11-16 00:00 ~ 2026-11-19 00:00 UTC（72 小时，D0/D1/D2 三个 UTC 全天；11-19 用户要更新到 18 号全天）',
    'window_pre_bj': '2026-11-13 08:00 ~ 2026-11-16 08:00（北京）= 卡册随 106911 预购解锁、只有兑换箱',
    'watermark_bj': '2026-11-19 07:59:59（窗口截止；四表数仓水位已到 11-19 16:59 北京，18 号全天完整）',
    'watermark_utc': '2026-11-18 23:59:59 UTC',
    'r_level': '自定义 R 级 = dl_user_pay_info@2026-11-15 累计付费：超R≥$1000/大R $200-999/中R $50-199/小R $0.01-49/非R=0或无记录（官方 dl_user_rlevel_all_info 本次 Access Denied）',
    'gem_usd': GEM_USD}}

# ---------- 分母 ----------
pay = {r['r']: r for r in D('q_payers')}
den = {r: {'actives': pay[r]['actives'], 'payers': pay[r]['payers'], 'rev': round(pay[r]['rev'] or 0, 2)} for r in RS}
den['合计'] = {k: (round(sum(den[r][k] for r in RS), 2) if k == 'rev' else sum(den[r][k] for r in RS)) for k in ('actives', 'payers', 'rev')}
gt['denominator'] = den

# ---------- 渗透 ----------
dau = {r['d']: r['dau'] for r in D('q_dau')}
cov = {r['d']: r['u_any'] for r in D('q_ui_cov')}
ui = defaultdict(dict)
for r in D('q_ui_day'):
    ui[r['win']][r['d']] = r['u']
daily = []
for d in sorted(dau):
    row = {'d': d, 'dau': dau[d], 'ui_cov': cov.get(d), 'festival_ui': ui['UICardBookFestival'].get(d, 0),
           'handbook': ui['UICardBookHandbook'].get(d, 0), 'dailypack_ui': ui['UICardBookDailyPack'].get(d, 0),
           'packshop_ui': ui['UICardPackFestival'].get(d, 0), 'optional_ui': ui['UICardOptional'].get(d, 0),
           'old_entrance_ui': ui['UICardBookEntrance'].get(d, 0)}
    row['festival_ui_dau'] = round(row['festival_ui'] / row['dau'], 4)
    daily.append(row)
gt['daily'] = daily
op = {r['r']: r for r in D('q_open_r')}
pen = {}
for r in RS + ['合计']:
    src = op[r] if r != '合计' else {k: sum(op[x][k] for x in RS) for k in op['1超R'] if k != 'r'}
    pen[r] = {**{k: src[k] for k in src if k != 'r'},
              'open_rate_active': round(src['openers'] / src['actives'], 4),
              'open_rate_uicov': round(src['openers'] / src['ui_cov'], 4),
              'open_rate_payer': round(src['payer_openers'] / src['payers'], 4) if src['payers'] else None,
              'holder_rate_active': round(src['holders'] / src['actives'], 4),
              'holder_rate_payer': round(src['payer_holders'] / src['payers'], 4) if src['payers'] else None}
gt['penetration'] = pen

# ---------- 收集：每卡拥有、章节完成 ----------
cu = D('q_card_user')
holders = len(cu)
own = []
for r in D('q_card_own'):
    c = cards[r['asset_id']]
    own.append({'card': r['asset_id'][5:], 'name': c['Comment2'], 'star': r['star'], 'grp': str(r['grp']),
                'owners': r['owners'], 'own_rate': round(r['owners'] / holders, 4)})
gt['card_own'] = own
gcols = ['g1', 'g2', 'g3', 'g4', 'g5', 'g6']
ch = []
for i, g in enumerate(GROUPS):
    done = sum(1 for u in cu if u[gcols[i]] == 9)
    near = sum(1 for u in cu if u[gcols[i]] == 8)
    lows = sorted([o for o in own if o['grp'] == g], key=lambda o: o['owners'])
    ch.append({'grp': g, 'name': GNAME[g], 'stars': dict(Counter(o['star'] for o in own if o['grp'] == g)),
               'done': done, 'done_rate_holder': round(done / holders, 4),
               'done_rate_opener': round(done / pen['合计']['openers'], 4),
               'near8': near, 'min_card': lows[0]['name'], 'min_card_star': lows[0]['star'], 'min_owners': lows[0]['owners']})
gt['chapters'] = ch
dist = Counter()
for u in cu:
    n = u['n']
    b = '54（全齐）' if n == 54 else ('45-53' if n >= 45 else ('36-44' if n >= 36 else ('18-35' if n >= 18 else ('9-17' if n >= 9 else '1-8'))))
    dist[b] += 1
gt['collect'] = {'holders': holders, 'median_cards': statistics.median(u['n'] for u in cu),
                 'p75': sorted(u['n'] for u in cu)[int(0.75 * holders)], 'full54': sum(1 for u in cu if u['n'] == 54),
                 'any_chapter': sum(1 for u in cu if any(u[g] == 9 for g in gcols)),
                 'ch1to4_all': sum(1 for u in cu if all(u[g] == 9 for g in gcols[:4])),
                 'dist': dict(dist),
                 'stuck_only_6star': sum(1 for u in cu if u['n'] >= 51 and u['n'] < 54 and u['n'] - u['s6'] == 51),
                 'have_all_5star_not_all_6': sum(1 for u in cu if u['s5'] == 6 and u['s6'] < 3),
                 'all_5star': sum(1 for u in cu if u['s5'] == 6), 'all_6star': sum(1 for u in cu if u['s6'] == 3),
                 'by_r': {r: {'holders': sum(1 for u in cu if u['r'] == r),
                              'median': statistics.median([u['n'] for u in cu if u['r'] == r] or [0]),
                              'full54': sum(1 for u in cu if u['r'] == r and u['n'] == 54)} for r in RS}}

# 章节奖励领取（配置：826155-158 各给 1 个 230014；826160 给 52003；826169 册奖 82050+151110）
cat = {r['asset_id']: r for r in D('p_catreward')}
gt['chapter_reward_claims'] = {'230014_rows_ch1to4': cat['Item_230014']['n'], '230014_users': cat['Item_230014']['u'],
                               'ch6_52003_users': cat['Item_52003']['u'], 'book_82050_users': cat['Item_82050']['u'],
                               'expected_ch1to4_from_cards': sum(c['done'] for c in ch[:4]), 'expected_ch6_from_cards': ch[5]['done'],
                               'book_done_by_day': D('q_book_done_day')}

# ---------- 付费 ----------
cbo = D('q_cb_orders')
by_iap = defaultdict(lambda: {'orders': 0, 'buyers_sum': 0, 'rev': 0.0})
for r in cbo:
    x = by_iap[r['iap_id']]; x['orders'] += r['orders']; x['rev'] += r['rev']
users = D('q_cb_users')
NAMES = {'2081001': '每日礼包 $0.99', '2081002': '每日礼包 $2.99', '2081003': '每日礼包 $4.99', '2081004': '一键全买 $4.99（普通价）',
         '2081005': '一键全买 $2.99（鉴赏家价）', '2081006': '黑金鉴赏证 $19.99', '2081007': '黑金至尊皮肤礼包 $49.99（含 5 橙箱+1 自选）'}
iap_rows = []
for iap in NAMES:
    rr = [r for r in cbo if r['iap_id'] == iap]
    buyers = len({u['user_id'] for u in users}) if False else None
    iap_rows.append({'iap': iap, 'name': NAMES[iap], 'orders': sum(r['orders'] for r in rr),
                     'buyers': sum(r['buyers'] for r in rr), 'rev': round(sum(r['rev'] for r in rr), 2),
                     'first_at': min([r['first_at'] for r in rr] or [None]) if rr else None})
gt['iap'] = iap_rows

def tier(scope_key, flag=None):
    out = {}
    for r in RS + ['合计']:
        us = [u for u in users if (r == '合计' or u['r'] == r) and (flag is None or u[flag] == 1) and u[scope_key] > 0]
        rev = sum(u[scope_key] for u in us)
        P_ = den[r]['payers']
        out[r] = {'buyers': len(us), 'rev': round(rev, 2), 'payers': P_,
                  'pay_rate': round(len(us) / P_, 4) if P_ else None,
                  'arpu_payer': round(rev / P_, 2) if P_ else None,
                  'arppu': round(rev / len(us), 2) if us else None,
                  'max': round(max([u[scope_key] for u in us] or [0]), 2),
                  'share_of_window_rev': round(rev / den[r]['rev'], 4) if den[r]['rev'] else None}
    return out
gt['pay_cardbook_cash'] = tier('rev_cb')          # 2081001-2081006
gt['pay_incl_skin'] = tier('rev_all')            # + 2081007
for r in RS + ['合计']:
    us = [u for u in users if (r == '合计' or u['r'] == r) and u['daily'] == 1]
    gt['pay_cardbook_cash'][r]['daily_buyers'] = len(us)
    gt['pay_cardbook_cash'][r]['daily_repeat_2days'] = sum(1 for u in us if u['daily_days'] >= 2)
    gt['pay_cardbook_cash'][r]['pass_buyers'] = sum(1 for u in users if (r == '合计' or u['r'] == r) and u['pass'] == 1)
    gt['pay_incl_skin'][r]['skin_buyers'] = sum(1 for u in users if (r == '合计' or u['r'] == r) and u['skin'] == 1)

dia = D('q_diamond')
gd = {}
for r in RS + ['合计']:
    rows = [x for x in dia if r == '合计' or x['r'] == r]
    gems = sum(x['gems'] for x in rows)
    gd[r] = {'gems': gems, 'usd_eq': round(gems / GEM_USD, 0), 'gems_1603': sum(x['gems'] for x in rows if x['shop'] == '1603'),
             'gems_1602': sum(x['gems'] for x in rows if x['shop'] == '1602'),
             'users_1603': sum(x['u'] for x in rows if x['shop'] == '1603')}
du = D('q_diamond_u')[0]
gd['合计']['users_distinct'] = du['u']
gt['diamond'] = gd
# 11-19 用户要：各 R 级卡册钻石占该档全部钻石消耗的比例（同窗口，Item_1002 change_type=2 任意 reason）
gt['diamond_share_r'] = {}
for r in RS + ['合计']:
    rows = [x for x in D('q_diamond_r') if r == '合计' or x['r'] == r]
    a_, c_ = sum(x['gems_all'] for x in rows), sum(x['gems_cb'] for x in rows)
    gt['diamond_share_r'][r] = {'gems_all': a_, 'gems_cb': c_, 'share': round(c_ / a_, 4) if a_ else 0,
                                'u_all': sum(x['u_all'] for x in rows), 'u_cb': sum(x['u_cb'] for x in rows)}
    assert c_ == gd[r]['gems'], (r, c_, gd[r]['gems'])   # 与 q_diamond 同口径对账

# 完成者与付费路径交叉
done_users = {u['user_id'] for u in cu if u['n'] == 54}
pass_u = {u['user_id'] for u in users if u['pass'] == 1}
skin_u = {u['user_id'] for u in users if u['skin'] == 1}
daily_u = {u['user_id'] for u in users if u['daily'] == 1}
any_u = {u['user_id'] for u in users}
gt['done_vs_path'] = {'done': len(done_users), 'done_with_pass': len(done_users & pass_u), 'pass_buyers': len(pass_u),
                      'done_with_skin': len(done_users & skin_u), 'skin_buyers': len(skin_u),
                      'done_with_any_cb_buy': len(done_users & any_u), 'done_no_cash_buy': len(done_users - any_u),
                      'done_rate_pass': round(len(done_users & pass_u) / len(pass_u), 4)}

# ---------- 卡箱来源 ----------
bs = D('q_box_src')
def chan(reason, sub):
    if reason == 'activity_exchange':
        return {'101357': '福箱勋章→黑五珍宝集市101357', '101358': '大富翁航海币→巡游集市101358'}.get(sub.split('_')[0], '兑换' + sub)
    if reason == 'buy_gift':
        return {'2081007': '皮肤礼包2081007'}.get(sub, '每日礼包920(' + sub + ')')
    if reason == 'shopitem_buy_item':
        return {'1603_1603005': '普通钻石货架1603', '1603_1603006': '普通钻石货架1603', '1603_1603007': '普通钻石货架1603',
                '1602_1602001': '鉴赏家钻石货架1602(5折)', '1602_1602002': '鉴赏家钻石货架1602(5折)', '1602_1602003': '鉴赏家钻石货架1602(5折)', '1602_1602004': '鉴赏家钻石货架1602(5折)'}.get(sub, '鉴赏星商品(Shop1603·星币)')
    return {'card_gallary_category_reward': '章节奖励', 'card_gallary_bp_item_reward': '黑金手册首得轨', 'igame': 'iGame补发'}.get(reason, reason)
BOXN = {'Item_230012': '蓝', 'Item_230013': '紫', 'Item_230016': '橙', 'Item_230017': '红', 'Item_230014': '自选'}
src = defaultdict(lambda: defaultdict(int)); opened = defaultdict(lambda: defaultdict(int))
for r in bs:
    if r['asset_id'] not in BOXN: continue
    b = BOXN[r['asset_id']]
    if r['change_type'] == '1':
        src[chan(r['reason_id'], r['reason_sub_id']) + '|' + r['ph']][b] += r['c']
    elif r['reason_id'] in ('use_item_reward_box', 'use_item'):
        opened[b][r['ph']] += r['c']
gt['box_sources'] = {k: dict(v) for k, v in src.items()}
# 主窗卡箱（不含自选）按付费方式分：现金礼包 / 钻石货架 / 免费（兑换、鉴赏星、手册首得轨）
mb = {k: sum(x for b, x in v.items() if b != '自选') for k, v in src.items() if k.endswith('|main')}
cash = sum(v for k, v in mb.items() if k.startswith('每日礼包') or k.startswith('皮肤礼包'))
gemb = sum(v for k, v in mb.items() if '钻石货架' in k)
allb = sum(mb.values())
gt['box_share_main'] = {'total': allb, 'cash_pack': cash, 'gem_shop': gemb, 'other_free': allb - cash - gemb,
                        'cash_share': round(cash / allb, 4), 'gem_share': round(gemb / allb, 4)}
gt['box_opened'] = {k: dict(v) for k, v in opened.items()}
gt['box_balance_1118'] = D('q_bal')   # 余额快照 dl_active_user_asset_balance_d@11-18（原 @11-17）

# ---------- 自选 ----------
ops = D('q_opt')
got = sum(u['got'] for u in ops); used = sum(u['used'] for u in ops)
unused_users = [u for u in ops if u['got'] > u['used']]
gt['optional'] = {'got': got, 'got_users': len(ops), 'cards_picked': used,
                  'unused_total': got - used, 'unused_users': len(unused_users),
                  'unused_ge2_users': sum(1 for u in unused_users if u['got'] - u['used'] >= 2),
                  'unused_from_early_1113': sum(min(u['got_early'], u['got'] - u['used']) for u in unused_users),
                  'unused_recent_24h': sum(1 for u in unused_users if u['last_got'] >= '2026-11-18 08:00'),
                  'pick_by_star': {str(r['star']): r['n'] for r in D('q_opt_pick')},
                  'ui_users_window': sum(row['optional_ui'] for row in daily if row['d'] >= '2026-11-16')}

# ---------- 互赠 / 回收 ----------
so = D('q_social')
soc = defaultdict(lambda: defaultdict(int))
for r in so:
    if r['reason_id'] in ('card_gallary_donate', 'card_gallary_recycle') and r['change_type'] == '2':
        soc[r['reason_id']][str(r['star'])] += r['c']
su = {(r['reason_id'], r['change_type']): r['u'] for r in D('q_social_u')}
st = D('q_starshop')
gt['social'] = {'donate_cards_by_star': dict(soc['card_gallary_donate']), 'donate_total': sum(soc['card_gallary_donate'].values()),
                'donate_givers': su[('card_gallary_donate', '2')], 'donate_receivers': su[('card_gallary_donate', '1')],
                'recycle_cards_by_star': dict(soc['card_gallary_recycle']), 'recycle_total': sum(soc['card_gallary_recycle'].values()),
                'recycle_users': su[('card_gallary_recycle', '2')],
                'stars_earned': sum(r['c'] for r in st if r['change_type'] == '1'),
                'stars_spent': sum(r['c'] for r in st if r['change_type'] == '2'),
                'star_shop': {r['reason_sub_id']: {'n': r['n'], 'u': r['u'], 'stars': r['c']} for r in st if r['change_type'] == '2'},
                'random_cards_total': sum(r['c'] for r in so if r['reason_id'] == 'use_item_reward_box')}
gt['daily_new_card_users'] = D('q_daily_curve')
# 按 UTC 日的趋势（D0=11-16，D1=11-17，D2=11-18，三天都是全天）
cbd = D('q_cb_day'); dd = {r['d_utc']: r for r in D('q_diamond_day')}; pdd = {r['d_utc']: r for r in D('q_payers_day')}
trend = []
for d in sorted({r['d_utc'] for r in cbd}):
    rows = [r for r in cbd if r['d_utc'] == d]
    cash = round(sum(r['rev'] for r in rows if r['iap_id'] != '2081007'), 2)
    trend.append({'d_utc': d, 'cash_cb': cash, 'skin': round(sum(r['rev'] for r in rows if r['iap_id'] == '2081007'), 2),
                  'pass_orders': sum(r['orders'] for r in rows if r['iap_id'] == '2081006'),
                  'daily_orders': sum(r['orders'] for r in rows if r['iap_id'] in ('2081001', '2081002', '2081003', '2081005')),
                  'gems': dd[d]['gems'], 'gem_users': dd[d]['u'], 'all_payers': pdd[d]['payers'], 'all_rev': round(pdd[d]['rev'], 2),
                  'cash_share': round(cash / pdd[d]['rev'], 4)})
du_ = {r['d_utc']: r for r in D('q_cb_day_u')}
for t in trend:
    b = du_[t['d_utc']]['buyers']
    t.update({'cash_buyers': b, 'pay_rate': round(b / t['all_payers'], 4), 'arpu_payer': round(t['cash_cb'] / t['all_payers'], 2),
              'arppu': round(t['cash_cb'] / b, 2)})
gt['trend_utc'] = trend
# 6★ 获得来源（含重复张）：随机箱 vs 自选 vs 互赠
s6 = {'random_box': sum(r['c'] for r in so if r['reason_id'] == 'use_item_reward_box' and r['star'] == 6),
      'optional': sum(r['c'] for r in so if r['reason_id'] == 'card_gallary_limit_time_use' and r['star'] == 6),
      'donate_in': sum(r['c'] for r in so if r['reason_id'] == 'card_gallary_donate' and r['change_type'] == '1' and r['star'] == 6)}
gt['six_star_sources'] = s6
json.dump(gt, open(P / 'gt.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: gt[k] for k in ['denominator', 'penetration', 'chapters', 'collect', 'chapter_reward_claims', 'iap', 'pay_cardbook_cash', 'pay_incl_skin', 'diamond', 'done_vs_path', 'box_sources', 'box_opened', 'optional', 'social']}, ensure_ascii=False, indent=0))
