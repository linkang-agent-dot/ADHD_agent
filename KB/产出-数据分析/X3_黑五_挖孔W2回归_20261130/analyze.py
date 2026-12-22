# -*- coding: utf-8 -*-
"""只读 data/*.json -> gt.json（一个数只算一次，HTML 只读 gt.json）"""
import json, os, collections, statistics
from common import *
D = lambda n: json.load(open(os.path.join(HERE, 'data', n + '.json'), encoding='utf-8'))['rows']
f = lambda x: float(x or 0)
gt = {'window': f'北京 {W0} ~ {W1}（iGame UTC 11-23 00:00 ~ 11-29 23:59:59）', 'servers': len(SRV)}

den = D('c01_denom')[0]
P = int(den['payers']); gt['denom'] = {'payers': P, 'rev_all': f(den['rev']), 'avg_dau': f(den['avg_dau']), 'login_users': int(den['login_users'])}

# ---------- SKU / 家族 ----------
sku = {r['iap_id']: r for r in D('c02_sku')}
U = D('c05_user')
for r in U:
    for k in ['used','rec','score','maxlv','bplv','dig_spend','dig_orders','s_chain','s_ach','s_bp','s_mixed','bp_sup','bp_adv','win_spend','pre_spend']:
        r[k] = f(r[k])
def tri(rev, buyers, orders=None, mx=None, payers=P):
    return {'rev': round(rev, 2), 'buyers': buyers, 'payrate': round(buyers / payers, 4) if payers else None,
            'arpu': round(rev / payers, 3) if payers else None, 'arppu': round(rev / buyers, 2) if buyers else None,
            'orders': orders, 'rep': round(orders / buyers, 2) if (orders and buyers) else None, 'max': mx}
# 每人每族花费（族级买家去重从 c05 拿）
fam_user = {'直售连锁(ChainPack 859)': 's_chain', '成就礼包(AchievePack)': 's_ach', '通行证(102278/BP2263)': 's_bp'}
fams = []
for name, ids in list(FAM.items()) + list(MIXED.items()):
    rev = sum(f(sku[i]['rev']) for i in ids if i in sku); orders = sum(int(sku[i]['orders']) for i in ids if i in sku)
    if name in fam_user:
        col = fam_user[name]; b = sum(1 for r in U if r[col] > 0); mx = max(r[col] for r in U)
    else:
        b = max([int(sku[i]['buyers']) for i in ids if i in sku] or [0]); mx = None  # 族内去重不可得时报单包最大买家数（下限）
    t = tri(rev, b, orders, mx); t['name'] = name; t['exclusive'] = name not in MIXED
    t['buyers_note'] = '族内去重' if name in fam_user else '单包最大买家数（族内去重下限）'
    fams.append(t)
dig_buyers = [r for r in U if r['dig_spend'] - r['s_mixed'] > 0.001]
dig_rev = sum(f(sku[i]['rev']) for i in DIG_IAPS if i in sku)
dig_orders = sum(int(sku[i]['orders']) for i in DIG_IAPS if i in sku)
gt['total'] = tri(dig_rev, len(dig_buyers), dig_orders, max(r['dig_spend'] - r['s_mixed'] for r in U))
gt['total']['share_of_all'] = round(dig_rev / gt['denom']['rev_all'], 4)
gt['families'] = fams
gt['sku'] = [{'iap': i, 'name': sku[i]['name'], 'orders': int(sku[i]['orders']), 'buyers': int(sku[i]['buyers']), 'rev': f(sku[i]['rev']),
              'pmin': f(sku[i]['pmin']), 'pmax': f(sku[i]['pmax'])} for i in ALL_IAPS if i in sku]
gt['sku_zero'] = [i for i in ALL_IAPS if i not in sku]
gt['discount_skus'] = [x['iap'] for x in gt['sku'] if x['pmin'] < x['pmax']]
# 开放式扫描互验
t8 = {r['iap_id'] for r in D('c03_scan_t8')}
gt['scan'] = {'t8_shovel_packs': len(t8), 't8_not_in_family': sorted(t8 - set(ALL_IAPS)), 'family_not_in_t8': sorted(set(sku) - t8),
              'open_scan_rows': len(D('c04_scan_open'))}
# ---------- R 层 ----------
def rt(p): return '超R' if p >= 1000 else '大R' if p >= 200 else '中R' if p >= 50 else '小R' if p > 0 else '非R'
rden = {r['r']: r for r in D('c06_rden')}
rows = []
for R in ['超R', '大R', '中R', '小R', '非R']:
    bs = [r for r in dig_buyers if rt(r['pre_spend']) == R]; rev = sum(r['dig_spend'] - r['s_mixed'] for r in bs)
    t = tri(rev, len(bs), None, None, int(rden[R]['payers'])); t['r'] = R; t['payers'] = int(rden[R]['payers']); t['rev_share'] = round(rev / dig_rev, 4)
    rows.append(t)
gt['by_r'] = rows; gt['by_r_check'] = {'sum_payers': sum(x['payers'] for x in rows), 'P': P}
# 花费分层
lay = [(0, 5), (5, 20), (20, 100), (100, 300), (300, 1e9)]
gt['spend_layers'] = []
for a, b in lay:
    bs = [r['dig_spend'] - r['s_mixed'] for r in dig_buyers if a <= r['dig_spend'] - r['s_mixed'] < b]
    gt['spend_layers'].append({'layer': f'${a:g}-{b:g}' if b < 1e9 else f'${a:g}+', 'buyers': len(bs), 'rev': round(sum(bs), 2), 'rev_share': round(sum(bs) / dig_rev, 4)})
# ---------- 参与 / 关卡 ----------
part = [r for r in U if r['used'] > 0]
gt['participants'] = {'dig_users': len(part), 'shovels_used': sum(r['used'] for r in part),
                      'paying_participants': sum(1 for r in part if r['win_spend'] > 0),
                      'dig_buyer_share_of_participants': round(len(dig_buyers) / len(part), 4)}
LV = [7, 11, 16, 21, 30, 40, 50, 61, 70, 80, 90, 100]
def funnel(us, key='maxlv'):
    n = len(us); return [{'lv': L, 'n': sum(1 for r in us if (9999 if r[key] == 9999 else r[key]) >= L), 'rate': round(sum(1 for r in us if r[key] >= L) / n, 4) if n else None} for L in LV]
# 9999=循环关（通关 100 关后）
gt['level_funnel'] = {'all': funnel(part), 'dig_buyers': funnel([r for r in part if r['dig_spend'] - r['s_mixed'] > 0]),
                      'nonpay_window': funnel([r for r in part if r['win_spend'] == 0])}
au = D('c15_anniv_user')
for r in au:
    r['maxlv'] = f(r['maxlv']); r['used'] = f(r['used']); r['dig_spend'] = f(r['dig_spend'])
au = [r for r in au if r['used'] > 0]
gt['level_funnel']['anniv_all'] = funnel(au)
gt['level_funnel']['anniv_dig_buyers'] = funnel([r for r in au if r['dig_spend'] > 0])
# ---------- 排行榜 106031 / Rank 2099 ----------
rk = sorted(part, key=lambda r: -r['used'])
fp = collections.defaultdict(dict)
for x in D('c07_rank_fp'):
    fp[x['user_id']][x['asset_id']] = int(x['change_count'])
band = {30: '1', 25: '2', 20: '3', 15: '4-5', 11: '6-10', 7: '11-20', 5: '21-50', 3: '51-100'}
def exp_band(i):
    return '1' if i == 1 else '2' if i == 2 else '3' if i == 3 else '4-5' if i <= 5 else '6-10' if i <= 10 else '11-20' if i <= 20 else '21-50' if i <= 50 else '51-100'
top = []
for i, r in enumerate(rk[:25], 1):
    got = fp.get(r['user_id'], {}); b = band.get(got.get('Item_11015'))
    top.append({'rank_by_used': i, 'uid': r['user_id'], 'sid': r['sid'], 'used': int(r['used']), 'score': int(r['score']), 'recycled': int(r['rec']),
                'maxlv': int(r['maxlv']), 'dig_spend': round(r['dig_spend'] - r['s_mixed'], 2), 'win_spend': r['win_spend'], 'pre_spend': r['pre_spend'],
                'R': rt(r['pre_spend']), 'qualified': r['used'] >= 2550, 'fp_band': b, 'skin54005': got.get('Item_54005', 0),
                'match': (b == exp_band(i)) if b else None})
top20 = [x for x in top if x['rank_by_used'] <= 20]
gt['rank'] = {'rank_condition': 2550, 'slots': 100, 'groups': 1, 'qualified': sum(1 for r in part if r['used'] >= 2550),
              'top': top, 'fp_claimed': sum(1 for x in top if x['fp_band']), 'fp_match': sum(1 for x in top if x['match']),
              'fp_mismatch': [x['uid'] for x in top if x['match'] is False],
              'skin_claimed': sum(1 for v in fp.values() if v.get('Item_54005')),
              'top20_dig_rev': round(sum(x['dig_spend'] for x in top20), 2), 'top20_share': round(sum(x['dig_spend'] for x in top20) / dig_rev, 4),
              'top20_win_spend': round(sum(x['win_spend'] for x in top20), 2),
              'entry20_used': top20[-1]['used'], 'entry20_dig_spend': top20[-1]['dig_spend'],
              'top20_dig_spend_median': statistics.median(x['dig_spend'] for x in top20),
              'top20_R': dict(collections.Counter(x['R'] for x in top20))}
ark = sorted(au, key=lambda r: -r['used'])
gt['rank']['anniv'] = {'rank_condition': 2000, 'qualified': sum(1 for r in au if r['used'] >= 2000), 'entry20_used': int(ark[19]['used']),
                       'entry20_dig_spend': round(ark[19]['dig_spend'], 2), 'top20_dig_rev': round(sum(r['dig_spend'] for r in ark[:20]), 2),
                       'top1_used': int(ark[0]['used'])}
# ---------- 阶段奖 106031 ----------
stage = D('c08_stage'); sk = {(s['asset_id'], s['reason_id'], int(s['change_count'])): s for s in stage}
thr = [(100, '纪念卡×2'), (310, '纪念卡×4'), (680, '54008 七天体验+卡×4'), (1100, '卡×3'), (1350, '54007 普通版永久+卡×3'), (1950, '卡×3'), (2550, '卡×4')]
gt['stage'] = [{'aim': a, 'reward': n, 'reached': sum(1 for r in part if r['used'] >= a),
                'reached_dig_buyers': sum(1 for r in part if r['used'] >= a and r['dig_spend'] - r['s_mixed'] > 0)} for a, n in thr]
gt['stage_claim'] = {'54008': int(sk.get(('Item_54008', 'activity_reward', 1), {}).get('users', 0)),
                     '54007': int(sk.get(('Item_54007', 'activity_reward', 1), {}).get('users', 0)),
                     'card_unclaimed_mail_users': sum(int(s['users']) for s in stage if s['reason_id'] == 'item_op_activity_unclaimed_reward')}
# ---------- 440 白送分 ----------
rec_all = [r for r in D('s02_shovel_reasons') if r['reason_id'] == 'item_op_activity_close_item_recycle']
inend = [r for r in part if r['rec'] > 0 and r['rec_t'] and r['rec_t'] < '2026-11-30 08:00:00']
hyp = sorted(part, key=lambda r: -(r['used'] + r['rec']))
hyp_rank = {r['user_id']: i for i, r in enumerate(hyp, 1)}
real_rank = {r['user_id']: i for i, r in enumerate(rk, 1)}
changed_top20 = [u for u in list(real_rank)[:22] if (hyp_rank[u] <= 20) != (real_rank[u] <= 20)]
cross = {a: sum(1 for r in part if r['used'] < a <= r['used'] + r['rec']) for a, _ in thr}
gt['t440'] = {'recycle_users_total': sum(int(r['users']) for r in rec_all), 'recycle_qty_total': sum(int(r['qty']) for r in rec_all),
              'recycle_by_cfg': {r['sub']: {'users': int(r['users']), 'qty': int(r['qty'])} for r in rec_all},
              'participants_recycled': sum(1 for r in part if r['rec'] > 0), 'participants_recycled_qty': sum(r['rec'] for r in part),
              'recycled_in_end_second_users': len(inend), 'recycled_in_end_second_qty': sum(r['rec'] for r in inend),
              'score_gt_used_users': sum(1 for r in part if r['score'] > r['used']), 'score_eq_used_users': sum(1 for r in part if r['score'] == r['used']),
              'last_score_log': max(r['sc_t'] for r in part if r['sc_t']),
              'hypo_top20_changed': changed_top20, 'hypo_stage_cross': cross,
              'hypo_qualified': sum(1 for r in part if r['used'] + r['rec'] >= 2550)}
# ---------- BP ----------
bpp = [r for r in part if r['bplv'] > 0]
sup = [r for r in U if r['bp_sup'] > 0]; adv = [r for r in U if r['bp_adv'] > 0]; anyb = [r for r in U if r['bp_sup'] > 0 or r['bp_adv'] > 0]
paying_part = [r for r in part if r['win_spend'] > 0]
gt['bp'] = {'bp_participants': len(bpp), 'sup_buyers': len(sup), 'adv_buyers': len(adv), 'any_buyers': len(anyb),
            'both': sum(1 for r in U if r['bp_sup'] > 0 and r['bp_adv'] > 0),
            'buy_rate_paying_participants': round(len(anyb) / len(paying_part), 4), 'buy_rate_payers': round(len(anyb) / P, 4),
            'full_rate_buyers': round(sum(1 for r in anyb if r['bplv'] >= 20) / len(anyb), 4),
            'full_rate_nonbuyers': round(sum(1 for r in bpp if r['bplv'] >= 20 and not (r['bp_sup'] or r['bp_adv'])) / max(1, sum(1 for r in bpp if not (r['bp_sup'] or r['bp_adv']))), 4),
            'free_full_paying_nonbuyers': sum(1 for r in bpp if r['bplv'] >= 20 and not (r['bp_sup'] or r['bp_adv']) and r['win_spend'] > 0),
            'free_full_nonbuyers': sum(1 for r in bpp if r['bplv'] >= 20 and not (r['bp_sup'] or r['bp_adv'])),
            'lv_dist_buyers': dict(collections.Counter(int(r['bplv']) // 5 * 5 for r in anyb)),
            'paying_participants': len(paying_part)}
# ---------- 拼图 / 累充 / 每日豪礼 ----------
pz = {int(r['n']): int(r['users']) for r in D('c11_puzzle')}; pzn = sum(pz.values())
gt['puzzle'] = {'users': pzn, 'full36': pz.get(36, 0), 'full_rate': round(pz.get(36, 0) / pzn, 4), 'ge25': sum(v for k, v in pz.items() if k >= 25),
                'le5': sum(v for k, v in pz.items() if k <= 5), 'dist': pz}
rc = D('c12_recharge')[0]
tiers = [(5, 15), (15, 30), (50, 75), (100, 115), (200, 225), (500, 670), (1000, 1110), (1500, 1110), (2000, 1110)]
gt['recharge'] = {'whitelist_buyers': int(rc['any_buyer']), 'claim_users': next(int(r['users']) for r in D('c10_result') if r['cfg'] == '101048'),
                  'tiers': [{'usd': u, 'shovels': s, 'reached': int(rc[f't{i+1}']), 'rate_of_wl_buyers': round(int(rc[f't{i+1}']) / int(rc['any_buyer']), 4),
                             'cond_from_prev': (round(int(rc[f't{i+1}']) / int(rc[f't{i}']), 4) if i > 0 and int(rc[f't{i}']) else None)} for i, (u, s) in enumerate(tiers)]}
dt = D('c13_daily_task'); res = {r['cfg']: r for r in D('c10_result')}
gt['daily_task'] = {'qual_payer_days': sum(int(r['q499']) for r in dt), 'claims': int(res['103913']['n']), 'claim_users': int(res['103913']['users']),
                    'claim_rate': round(int(res['103913']['n']) / sum(int(r['q499']) for r in dt), 4)}
gt['daily'] = D('c09_daily')
# ---------- vs 周年 W4（108501）----------
an = {r['seg']: r for r in D('c14_anniv')}; bf = {r['seg']: r for r in D('c16_bf_common')}
def met(rev, b, p): return {'rev': round(rev, 2), 'buyers': b, 'payers': p, 'payrate': round(b / p, 4), 'arpu': round(rev / p, 3), 'arppu': round(rev / b, 2)}
a_all = met(sum(f(r['dig_rev']) for r in an.values()), sum(int(r['dig_buyers']) for r in an.values()), sum(int(r['payers']) for r in an.values()))
a_all['servers'] = sum(int(r['servers']) for r in an.values())
a_all.update({k: round(sum(f(r[k]) for r in an.values()), 2) for k in ['chain', 'ach', 'bp']}); a_all['bp_buyers'] = sum(int(r['bp_buyers']) for r in an.values())
b_all = met(dig_rev, len(dig_buyers), P); b_all['servers'] = len(SRV)
b_all.update({'chain': fams[0]['rev'], 'ach': fams[1]['rev'], 'bp': fams[2]['rev'], 'bp_buyers': fams[2]['buyers']})
gt['vs_anniv'] = {'anniv_all': a_all, 'bf_all': b_all,
                  'anniv_common': met(f(an['common82']['dig_rev']), int(an['common82']['dig_buyers']), int(an['common82']['payers'])) | {'servers': int(an['common82']['servers'])},
                  'bf_common': met(f(bf['common']['dig_rev']), int(bf['common']['dig_buyers']), int(bf['common']['payers'])) | {'servers': int(bf['common']['servers'])},
                  'anniv_participants': len(au), 'anniv_shovels': sum(r['used'] for r in au)}
# ---------- 成就礼包逐档（分母=已通关到解锁关 ∩ 窗口全游戏付费）/ 连锁档间留存 ----------
au_ = collections.defaultdict(set); chain_b = collections.defaultdict(set)
for r in D('c19_ach_user'):
    (au_ if r['iap_id'] in FAM['成就礼包(AchievePack)'] else chain_b)[r['iap_id']].add(r['user_id'])
ACH = list(zip(['208516','208511','208512','208513','208514','208515','208517','208518','208519','208520','208521','208522','208523','208524','208525'],
               [1,5,10,15,20,25,30,35,40,45,50,60,70,80,85]))
ANNIV_ACH = {1: 0.006, 5: 0.064, 10: 0.047, 15: 0.038, 20: 0.088, 25: 0.042, 30: 0.020, 35: 0.026}  # 周年 README「分母改为付费玩家」段
CARD = {'208516': 15, '208514': 3, '208515': 6, '208518': 14}
pay_part = {r['user_id']: r for r in part if r['win_spend'] > 0}
gt['ach'] = []
for iap, L in ACH:
    elig = [u for u, r in pay_part.items() if r['maxlv'] > L]
    b = au_.get(iap, set()); be = len(b & set(elig))
    gt['ach'].append({'iap': iap, 'unlock': L, 'price': f(sku[iap]['pmax']) if iap in sku else None, 'card': CARD.get(iap, 0),
                      'eligible_payers': len(elig), 'buyers': len(b), 'buyers_in_elig': be,
                      'conv': round(be / len(elig), 4) if elig else None, 'anniv_conv': ANNIV_ACH.get(L)})
gt['chain'] = [{'iap': i, 'price': f(sku[i]['pmax']) if i in sku else None, 'buyers': len(chain_b.get(i, set())),
                'ret_from_prev': (round(len(chain_b.get(i, set())) / len(chain_b.get(FAM['直售连锁(ChainPack 859)'][k-1], set())), 4)
                                  if k and chain_b.get(FAM['直售连锁(ChainPack 859)'][k-1]) else None)}
               for k, i in enumerate(FAM['直售连锁(ChainPack 859)'])]
LIST = {'208503': 4.99, '208504': 9.99, '208505': 19.99, '208506': 49.99}
dc = [r for r in D('c20_discount') if r['iap_id'] in LIST and f(r['pay_price']) < LIST[r['iap_id']]]
gt['discount'] = {'orders': sum(int(r['n']) for r in dc), 'rev': round(sum(f(r['pay_price']) * int(r['n']) for r in dc), 2),
                  'forgone': round(sum((LIST[r['iap_id']] - f(r['pay_price'])) * int(r['n']) for r in dc), 2),
                  'first': min(r['t0'] for r in dc), 'last': max(r['t1'] for r in dc)}
for s in gt['stage']:
    sp = sorted(r['dig_spend'] - r['s_mixed'] for r in part if r['used'] >= s['aim'])
    s['dig_spend_median'] = round(statistics.median(sp), 2) if sp else None
    s['dig_spend_p25'] = round(sp[len(sp) // 4], 2) if sp else None
json.dump(gt, open(os.path.join(HERE, 'gt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: gt[k] for k in ['denom', 'total', 'by_r_check', 'participants', 'scan', 'discount_skus', 'sku_zero']}, ensure_ascii=False, indent=0))
