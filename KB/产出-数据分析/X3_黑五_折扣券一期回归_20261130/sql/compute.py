"""raw/*.json -> ../gt.json（一个数只算一次；HTML 只读 gt.json）。"""
import json, os, collections
H = os.path.dirname(os.path.abspath(__file__))


def L(n):
    return json.load(open(os.path.join(H, 'raw', n + '.json'), encoding='utf-8'))['rows']


from q1_fetch import SKU, W0, W1, PRE0
W0s, W1s = W0[:16], W1[:16]
P = L('user_panel')
for r in P:
    for k in r:
        if k != 'user_id':
            r[k] = float(r[k])


def tier(ltv):
    return '超R' if ltv >= 1000 else '大R' if ltv >= 200 else '中R' if ltv >= 50 else '小R' if ltv >= 1 else '非R'


TIERS = ['超R', '大R', '中R', '小R', '非R']
for r in P:
    r['tier'] = tier(r['ltv'])
    r['used'] = r['use78'] + r['use79']

gt = {'meta': {
    'AO': '103745', 'window_bj': f'{W0} ~ {W1}（不含右端）', 'pre_window_bj': f'{PRE0} ~ {W0}',
    'rebate_cfg': 'CouponRebate=1,10（每人每实例两种券合计最多返 10 次）',
    'servers': L('srv_count')[0]['n'],
    'config_commit': 'origin/master 5eb3d0f2c07（11-26 02:35 北京，开场前最后一版；103745 的 CouponRebate/ItemRecycle 与 PackAllowance 自 11-18 44cbf8a6e5a 起未变）',
    'rlevel': '固定档（超R>=$1000/大R $200-999/中R $50-199/小R $1-49/非R 0），按开场前（<11-26 08:00）全游戏累计 pay_price（pay_status=1 且 actual_charge>0，含 TOKEN）；官方 dl_user_rlevel_all_info 当天 Access Denied，不可与往期官方 R 级直比',
    'sku': [dict(pack=p, list=lp, disc=dp, coupon=c) for p, lp, dp, c in SKU]}}

act = {r['wk']: r['dau_u'] for r in L('active')}
win = [r for r in P if r['win_pay'] > 0]
pre = [r for r in P if r['pre_pay'] > 0]
used = [r for r in P if r['used'] > 0]
claimed = [r for r in P if r['claimed'] > 0]

o = dict(active_win=act['win'], active_pre=act['pre'], payers_win=len(win), payers_pre=len(pre),
         rev_win=round(sum(r['win_pay'] for r in win), 2), rev_pre=round(sum(r['pre_pay'] for r in pre), 2),
         claimers=len(claimed), payers_win_claimed=sum(1 for r in win if r['claimed']))
o['claim_rate_active'] = round(o['claimers'] / o['active_win'], 4)
o['payrate_win'] = round(o['payers_win'] / o['active_win'], 4)
o['payrate_pre'] = round(o['payers_pre'] / o['active_pre'], 4)
o['arppu_win'] = round(o['rev_win'] / o['payers_win'], 2)
o['arppu_pre'] = round(o['rev_pre'] / o['payers_pre'], 2)
o['arpu_dau_win'] = round(o['rev_win'] / o['active_win'], 2)
o['arpu_dau_pre'] = round(o['rev_pre'] / o['active_pre'], 2)
gt['overall'] = o

f = dict(claim_each=int(sum(r['claimed'] for r in P)),
         use_users=len(used), use_1278=int(sum(r['use78'] for r in P)), use_1279=int(sum(r['use79'] for r in P)),
         disc_orders=int(sum(r['n_disc'] for r in P)), rebate=int(sum(r['rebate'] for r in P)),
         recycled_both=int(sum(r['recyc'] for r in P)),
         capped_users=sum(1 for r in P if r['rebate'] >= 10), rebate_users=sum(1 for r in P if r['rebate'] > 0),
         disc_rev=round(sum(r['rev_disc'] for r in P), 2), give=round(sum(r['give'] for r in P), 2),
         order_coupon_mismatch_users=sum(1 for r in P if r['n_disc'] != r['used']))
f['use_total'] = f['use_1278'] + f['use_1279']
f['use_rate_claimers'] = round(f['use_users'] / o['claimers'], 4)
f['use_rate_claimed_payers'] = round(f['use_users'] / o['payers_win_claimed'], 4)
f['coupon_use_rate'] = round(f['use_total'] / (2 * f['claim_each'] + f['rebate']), 4)
f['give_rate'] = round(f['give'] / (f['disc_rev'] + f['give']), 4)
f['rebate_hist'] = {str(k): v for k, v in sorted(collections.Counter(int(r['rebate']) for r in P if r['rebate'] > 0).items())}
f['uses_hist'] = {str(k): v for k, v in sorted(collections.Counter(int(r['used']) for r in used).items())}
gt['funnel'] = f

rt = []
for t in TIERS:
    T = [r for r in P if r['tier'] == t]
    Tw = [r for r in T if r['win_pay'] > 0]
    Tu = [r for r in T if r['used'] > 0]
    Tc = [r for r in T if r['claimed']]
    rt.append(dict(tier=t, claimers=len(Tc), payers_win=len(Tw), payers_pre=sum(1 for r in T if r['pre_pay'] > 0),
                   claimed_payers=sum(1 for r in Tw if r['claimed']), use_users=len(Tu),
                   use_rate_claimers=round(len(Tu) / len(Tc), 4) if Tc else None,
                   use_rate_payers=round(len(Tu) / sum(1 for r in Tw if r['claimed']), 4) if any(r['claimed'] for r in Tw) else None,
                   cov_buyers=sum(1 for r in T if r['win_cov'] > 0),
                   cov_payrate=round(sum(1 for r in T if r['win_cov'] > 0) / len(Tw), 4) if Tw else None,
                   cov_arppu=round(sum(r['win_cov'] for r in T) / max(1, sum(1 for r in T if r['win_cov'] > 0)), 2),
                   disc_orders=int(sum(r['n_disc'] for r in T)), rebate=int(sum(r['rebate'] for r in T)),
                   capped=sum(1 for r in T if r['rebate'] >= 10),
                   cov_rev=round(sum(r['win_cov'] for r in T), 2), cov_rev_pre=round(sum(r['pre_cov'] for r in T), 2),
                   give=round(sum(r['give'] for r in T), 2),
                   cov_arpu_payer=round(sum(r['win_cov'] for r in T) / len(Tw), 2) if Tw else None,
                   rev_win=round(sum(r['win_pay'] for r in Tw), 2)))
rt.append(dict(tier='合计', claimers=len(claimed), payers_win=len(win), payers_pre=len(pre), claimed_payers=o['payers_win_claimed'],
               use_users=len(used), use_rate_claimers=f['use_rate_claimers'], use_rate_payers=f['use_rate_claimed_payers'],
               cov_buyers=sum(1 for r in P if r['win_cov'] > 0), cov_payrate=round(sum(1 for r in P if r['win_cov'] > 0) / len(win), 4),
               cov_arppu=round(sum(r['win_cov'] for r in P) / sum(1 for r in P if r['win_cov'] > 0), 2),
               disc_orders=f['disc_orders'], rebate=f['rebate'], capped=f['capped_users'],
               cov_rev=round(sum(r['win_cov'] for r in P), 2), cov_rev_pre=round(sum(r['pre_cov'] for r in P), 2), give=f['give'],
               cov_arpu_payer=round(sum(r['win_cov'] for r in P) / len(win), 2), rev_win=o['rev_win']))
assert sum(x['payers_win'] for x in rt[:-1]) == len(win)
assert sum(x['use_users'] for x in rt[:-1]) == len(used)
assert sum(x['claimers'] for x in rt[:-1]) == len(claimed)
gt['by_r'] = rt

both = [r for r in P if r['win_pay'] > 0 and r['pre_pay'] > 0]


def grp(rows):
    n = len(rows)
    if not n:
        return dict(n=0)
    pre_, win_ = sum(r['pre_pay'] for r in rows), sum(r['win_pay'] for r in rows)
    pnc, wnc = sum(r['pre_pay'] - r['pre_cov'] for r in rows), sum(r['win_pay'] - r['win_cov'] for r in rows)
    return dict(n=n, pre=round(pre_, 2), win=round(win_, 2), pre_noncov=round(pnc, 2), win_noncov=round(wnc, 2),
                ratio=round(win_ / pre_, 3), ratio_noncov=round(wnc / pnc, 3) if pnc else None)


gt['did'] = dict(note='两段窗都付过费的人：用券人 vs 领了券但没用的人；比 本窗/前窗 全游戏花费倍数（ratio）与扣掉挂券 SKU 后的倍数（ratio_noncov）',
                 users=grp([r for r in both if r['used'] > 0]),
                 nonusers_claimed=grp([r for r in both if r['used'] == 0 and r['claimed']]),
                 users_by_r={t: grp([r for r in both if r['used'] > 0 and r['tier'] == t]) for t in TIERS},
                 nonusers_by_r={t: grp([r for r in both if r['used'] == 0 and r['claimed'] and r['tier'] == t]) for t in TIERS})
nonused_win = [r for r in win if r['used'] == 0]
gt['user_origin'] = dict(
    used_total=len(used), used_pre_payer=sum(1 for r in used if r['pre_pay'] > 0),
    used_pre_cov_buyer=sum(1 for r in used if r['pre_cov'] > 0), used_ltv0=sum(1 for r in used if r['ltv'] == 0),
    used_win_arppu=round(sum(r['win_pay'] for r in used) / len(used), 2),
    used_cov_share=round(sum(r['win_cov'] for r in used) / sum(r['win_pay'] for r in used), 4),
    nonused_payer_arppu=round(sum(r['win_pay'] for r in nonused_win) / len(nonused_win), 2))

DG, DT = L('daily_grp'), L('daily_total')
days = [d['gd'] for d in DT if '2026-11-16' <= d['gd'] <= '2026-11-29']
daily = []
for d in days:
    t = next(x for x in DT if x['gd'] == d)
    row = dict(gd=d, payers=t['payers'], rev=round(float(t['rev']), 2))
    for x in DG:
        if x['gd'] == d:
            row[x['grp']] = dict(rev=round(float(x['rev']), 2), u=x['u'])
    daily.append(row)
gt['daily'] = daily

C = L('cov_orders')
for c in C:
    c['pay_price'] = float(c['pay_price'])
    c['lp'] = float(c['lp'])
cw = [c for c in C if W0s <= c['created_at'][:16] < W1s]
cp = [c for c in C if PRE0[:16] <= c['created_at'][:16] < W0s]


def tierdist(rows):
    d = collections.Counter(c['lp'] for c in rows)
    return {f'{k:.2f}': d[k] for k in sorted(d)}


FAM = [('航海罗盘连锁 2071xx', '2071'), ('挖孔打捞铲连锁 2085xx', '2085'), ('航海珍宝罐 2800xx', '2800')]
cv = dict(win_orders=len(cw), win_disc=sum(c['disc'] for c in cw), win_full=sum(1 - c['disc'] for c in cw), pre_orders=len(cp),
          win_buyers=len({c['user_id'] for c in cw}), pre_buyers=len({c['user_id'] for c in cp}),
          win_rev=round(sum(c['pay_price'] for c in cw), 2), pre_rev=round(sum(c['pay_price'] for c in cp), 2),
          win_listval=round(sum(c['lp'] for c in cw), 2), pre_listval=round(sum(c['lp'] for c in cp), 2),
          tier_win=tierdist(cw), tier_pre=tierdist(cp),
          avg_list_win=round(sum(c['lp'] for c in cw) / len(cw), 2), avg_list_pre=round(sum(c['lp'] for c in cp) / len(cp), 2),
          orders_per_buyer_win=round(len(cw) / len({c['user_id'] for c in cw}), 2),
          orders_per_buyer_pre=round(len(cp) / len({c['user_id'] for c in cp}), 2),
          by_family={fam: dict(win=sum(1 for c in cw if c['iap_id'].startswith(pf)), pre=sum(1 for c in cp if c['iap_id'].startswith(pf)),
                               win_rev=round(sum(c['pay_price'] for c in cw if c['iap_id'].startswith(pf)), 2),
                               pre_rev=round(sum(c['pay_price'] for c in cp if c['iap_id'].startswith(pf)), 2)) for fam, pf in FAM})
gt['cov'] = cv

WD, PD = ('2026-11-26', '2026-11-27', '2026-11-28'), ('2026-11-23', '2026-11-24', '2026-11-25')
other_w = sum(float(x['rev']) for x in DG if x['grp'] == 'other' and x['gd'] in WD)
other_p = sum(float(x['rev']) for x in DG if x['grp'] == 'other' and x['gd'] in PD)
x2_w = sum(float(x['rev']) for x in DG if x['grp'] == 'x2' and x['gd'] in WD)
x2_p = sum(float(x['rev']) for x in DG if x['grp'] == 'x2' and x['gd'] in PD)
bf_w = sum(float(x['rev']) for x in DG if x['grp'] == 'bf3735' and x['gd'] in WD)
up = other_w / other_p
roi = dict(give=f['give'], cov_rev_win=cv['win_rev'], cov_rev_pre=cv['pre_rev'], raw_lift=round(cv['win_rev'] - cv['pre_rev'], 2),
           other_rev_win=round(other_w, 2), other_rev_pre=round(other_p, 2), other_uplift=round(up, 4),
           x2_rev_win=round(x2_w, 2), x2_rev_pre=round(x2_p, 2), bf3735_rev_win=round(bf_w, 2),
           adj_expected=round(cv['pre_rev'] * up, 2), adj_lift=round(cv['win_rev'] - cv['pre_rev'] * up, 2),
           post_day_1129=next((dict(rev=round(float(x['rev']), 2), u=x['u']) for x in DG if x['grp'] == 'cov' and x['gd'] == '2026-11-29'), None),
           note='前窗 11-23 08:00~11-26 08:00 三条 SKU 族全在售（航海 P2->P3 在 11-25 换期、挖孔 W2 11-23 开）；双倍券两窗都在；3735 只在本窗；「其他」= 82 服除挂券 SKU/双倍券专区/3735 外全部付费')
roi['exp_orders'] = round(cv['pre_orders'] * up, 1)
roi['incr_orders'] = round(cv['win_orders'] - cv['pre_orders'] * up, 1)
roi['incr_share_of_coupon_orders'] = round(roi['incr_orders'] / f['disc_orders'], 4)
roi['a_method_lift'] = round((cv['win_rev'] / o['payers_win'] - cv['pre_rev'] / o['payers_pre']) * o['payers_win'], 2)
roi['cov_arpu_payer_win'] = round(cv['win_rev'] / o['payers_win'], 3)
roi['cov_arpu_payer_pre'] = round(cv['pre_rev'] / o['payers_pre'], 3)
roi['cov_payrate_win'] = round(cv['win_buyers'] / o['payers_win'], 4)
roi['cov_payrate_pre'] = round(cv['pre_buyers'] / o['payers_pre'], 4)
roi['max_give_user'] = max(r['give'] for r in P)
roi['give_per_user'] = round(f['give'] / f['use_users'], 2)
roi['cov_arppu_win'] = round(cv['win_rev'] / cv['win_buyers'], 2)
roi['cov_arppu_pre'] = round(cv['pre_rev'] / cv['pre_buyers'], 2)
roi['paid_ticket_win'] = round(cv['win_rev'] / cv['win_orders'], 2)
roi['paid_ticket_pre'] = round(cv['pre_rev'] / cv['pre_orders'], 2)
GW = L('grp_window')
gt['grp_window'] = {f"{x['wk']}_{x['grp']}": dict(u=x['u'], rev=round(float(x['rev']), 2),
    payrate=round(x['u'] / (o['payers_win'] if x['wk'] == 'win' else o['payers_pre']), 6),
    arpu=round(float(x['rev']) / (o['payers_win'] if x['wk'] == 'win' else o['payers_pre']), 6),
    arppu=round(float(x['rev']) / x['u'], 2)) for x in GW}
assert abs(gt['grp_window']['win_cov']['rev'] - cv['win_rev']) < 0.01 and gt['grp_window']['win_cov']['u'] == cv['win_buyers']
roi['lift_per_give_raw'] = round(roi['raw_lift'] / roi['give'], 2)
steps = {}
for fam, pf in FAM:
    lps = sorted({c['lp'] for c in C if c['iap_id'].startswith(pf)})
    steps[fam] = [dict(price=lp, win_buyers=len({c['user_id'] for c in cw if c['iap_id'].startswith(pf) and c['lp'] == lp}),
                       pre_buyers=len({c['user_id'] for c in cp if c['iap_id'].startswith(pf) and c['lp'] == lp}),
                       win_orders=sum(1 for c in cw if c['iap_id'].startswith(pf) and c['lp'] == lp),
                       pre_orders=sum(1 for c in cp if c['iap_id'].startswith(pf) and c['lp'] == lp)) for lp in lps]
gt['chain_steps'] = steps
roi['lift_per_give_adj'] = round(roi['adj_lift'] / roi['give'], 2)
gt['roi'] = roi

F = L('coupon_flow_buyers')
ev = collections.defaultdict(list)
for x in F:
    ev[(x['user_id'], x['asset_id'])].append((x['created_at'], (1 if x['change_type'] == '1' else -1) * int(x['c'])))
IOS = {x['user_id'] for x in L('user_platform') if x['platform'] == 'IOS'}
cmap = {p: c for p, lp, dp, c in SKU}
Pd = {r['user_id']: r for r in P}
full = []
for c in sorted([c for c in cw if not c['disc']], key=lambda c: c['created_at']):
    k = (c['user_id'], f"Item_{cmap[c['iap_id']]}")
    bal = sum(v for t, v in ev.get(k, []) if t < c['created_at'])
    held = bal > 0
    if not held and Pd.get(c['user_id'], {}).get('rebate', 0) >= 10:
        reason = '返券触顶后手里已无券'
    elif not held:
        reason = '下单时手里没有对应券'
    elif c['lp'] in (49.99, 99.99) and c['user_id'] in IOS:
        reason = '持券原价：iOS 上 $49.99/$99.99 折后价位未上架，设计上不挂券'
    else:
        reason = '持券原价：没用券（取消勾选或金砖不足弹窗走原价，分不出，未验证）'
    full.append(dict(t=c['created_at'][:16], user=c['user_id'], pack=c['iap_id'], price=c['pay_price'], cur=c['cur'],
                     ios=c['user_id'] in IOS, held=held, reason=reason))
gt['full_price_orders'] = dict(rows=full, by_reason=dict(collections.Counter(x['reason'] for x in full)))
gt['p1_traces'] = dict(
    coupon_missing=dict(verdict='数据里没有留下痕迹',
                        evidence=f"折后价订单 {f['disc_orders']} 笔 = 券扣除 {f['use_total']} 张，逐人一致（不一致 {f['order_coupon_mismatch_users']} 人）；返券 {f['rebate']} = 用券 {f['use_total']} - 触顶后不返 {f['use_total'] - f['rebate']}"),
    groupbuy_retry=dict(verdict='未核', evidence='团购计分 5 秒重试只在服务端日志，数仓无打点；本窗没有缺券单，按代码路径不会进重试分支'),
    toggle_price=dict(verdict='未核（只有疑似痕迹）', evidence='持券却按原价成交的单见原价单表；数仓分不出是玩家取消勾选还是金砖不足弹窗走了原价'),
    page_empty_bug=dict(verdict='未核', evidence='11-26 查实领券页「无可用礼包」客户端 BUG（修复 !6237/!6238/!6239），数仓没有界面曝光打点，影响人数量化不了'))
# ---------- 万圣同周期对照（q6/q7）----------
HC = {(x['wk'], x['ss']): x for x in L('hw_compare')}
L8 = {(x['wk'], x['ss']): x for x in L('hw_like8')}
PX = {(x['wk'], x['ss']): x for x in L('hw_proxy_dig')}
SS = json.load(open(os.path.join(H, 'raw', 'server_sets.json')))


def cell(wk, ss):
    t, s8 = HC[(wk, ss)], L8[(wk, ss)]
    pay, rev8 = t['payers'], float(s8['rev'] or 0)
    return dict(payers=pay, active=t['active'], rev_total=round(float(t['rev']), 2), buyers=s8['buyers'], orders=s8['orders'], rev=round(rev8, 2),
                give=round(float(s8['give'] or 0), 2), payrate=round(s8['buyers'] / pay, 6), arpu=round(rev8 / pay, 6),
                arppu=round(rev8 / s8['buyers'], 4) if s8['buyers'] else None, share=round(rev8 / float(t['rev']), 6),
                total_payrate_active=round(pay / t['active'], 6))


hw = dict(
    has_coupon=False,
    coupon_check=dict(coupon_item_rows=len(L('hw_coupon_assets')),
                      sku_below_list=[x for x in L('hw_sku_prices') if float(x['pay_price']) < dict((p, lp) for p, lp, dp, c in SKU)[x['iap_id']] - 0.01],
                      sku_prices=L('hw_sku_prices'), pack30001_prices=L('hw_30001_prices'), exchange_coupon_actv=L('hw_coupon_actv'),
                      allowance_at_hw='master 2aec2d2c689（10-29 08:00 前最后一版）：PackAllowance 只有 100（月卡 30001 ↔ 月卡券 999998），13 个挂券 SKU Allowance 全空',
                      note='万圣节日窗 10-16~11-07：券道具 1277/1278/1279/999998/3740000 流水 0 行；13 个挂券 SKU 与 30001 全部按原价成交。101024「返场商店-折扣券大转盘」是兑换商店的折扣券（ActvExchange.DiscountCoupon），不作用于礼包，不算礼包券。'),
    align=dict(rule='按节日相对天数对齐，节日 D0 = 首日北京 08:00（黑五 11-13、万圣 10-16）',
               bf_win='黑五 D13~D15 = 11-26~28（周四~周六）', hw_win='万圣 D13~D15 = 10-29~31（周四~周六）',
               bf_pre='黑五 D10~D12 = 11-23~25（周一~周三）', hw_pre='万圣 D10~D12 = 10-26~28（周一~周三）',
               phase_note='星期完全对上。玩法相位：黑五窗口 = 航海 P3 第 2~4 天（P3 11-25 开）、挖孔 W2 第 4~6 天；万圣窗口 = 大富翁 P3 第 1~3 天（P3 10-29 开），弹弹乐 10-31 08:22 才开卖。',
               servers=dict(bf=len(SS['bf82']), hw=len(SS['hw102']), common=len(SS['common']))),
    sku_map=[dict(bf=p, price=lp, hw='同 ID 在售' if p[:4] in ('2071', '2800') else '不在售（挖孔万圣同周期没开）',
                  hw_proxy=('' if p[:4] in ('2071', '2800') else dict(zip(['208503', '208504', '208505', '208506', '208507'], ['212102', '212104', '212106', '212108', '212110']))[p] + ' 万圣弹弹乐同价连锁（只在 D15 开卖，不进主口径）'),
                  same_price=True) for p, lp, dp, c in SKU],
    like8={f'{w}|{s}': cell(w, s) for w, s in HC},
    proxy_dig={f'{w}|{s}': dict(buyers=x['buyers'], orders=x['orders'], rev=round(float(x['rev'] or 0), 2)) for (w, s), x in PX.items()},
)


def new_lift(ss_bf, ss_hw):
    bw, bp, hwn, hp = cell('bf_win', ss_bf), cell('bf_pre', ss_bf), cell('hw_win', ss_hw), cell('hw_pre', ss_hw)
    k = hwn['arpu'] / hp['arpu']
    exp = bp['arpu'] * k * bw['payers']
    lift = bw['rev'] - exp
    return dict(hw_trend=round(k, 4), bf_trend=round(bw['arpu'] / bp['arpu'], 4), expected=round(exp, 2), actual=bw['rev'], lift=round(lift, 2),
                give=bw['give'], per_give=round(lift / bw['give'], 2),
                old_method_expected=round(bp['rev'] * up, 2), old_method_lift=round(bw['rev'] - bp['rev'] * up, 2),
                old_method_per_give=round((bw['rev'] - bp['rev'] * up) / bw['give'], 2))


hw['lift_like8_full'] = new_lift('bf82', 'hw102')
hw['lift_like8_common'] = new_lift('common', 'common')
dig_rev_w = cv['by_family']['挖孔打捞铲连锁 2085xx']['win_rev']; dig_rev_p = cv['by_family']['挖孔打捞铲连锁 2085xx']['pre_rev']
dig_give = round(f['give'] - hw['lift_like8_full']['give'], 2)
dig_lift_old = round(dig_rev_w - dig_rev_p * up, 2)
tot = hw['lift_like8_full']['lift'] + dig_lift_old
hw['lift_total_new'] = dict(like8_lift=hw['lift_like8_full']['lift'], dig_lift_x125=dig_lift_old, dig_give=dig_give, total_lift=round(tot, 2),
                            give=f['give'], per_give=round(tot / f['give'], 2),
                            note='挖孔 5 包万圣同周期无在售基线，沿用开场前 3 天 ×1.25；8 个同 ID 包用万圣同周期走势作无券基线')
# 复检补充：敏感性（万圣 ×1.0 不下滑 / 相位对齐后移 1 天）+ 换期核查 + 102 服存活核查
PH = {x['wk']: x for x in L('hw_like8_phase')}
b_w, b_p = cell('bf_win', 'bf82'), cell('bf_pre', 'bf82')


def sens(k, label):
    exp = b_p['arpu'] * k * b_w['payers']; l8 = b_w['rev'] - exp; t = l8 + dig_lift_old
    return dict(label=label, hw_trend=round(k, 4), expected=round(exp, 2), like8_lift=round(l8, 2), like8_per_give=round(l8 / b_w['give'], 2),
                total_lift=round(t, 2), total_per_give=round(t / f['give'], 2))


k_ph = (float(PH['hw_win_ph']['rev']) / PH['hw_win_ph']['payers']) / (float(PH['hw_pre_ph']['rev']) / PH['hw_pre_ph']['payers'])
hw['phase_aligned'] = dict(pre=dict(win='10-27 08:00~10-30 08:00', payers=PH['hw_pre_ph']['payers'], buyers=PH['hw_pre_ph']['buyers'], rev=float(PH['hw_pre_ph']['rev'])),
                           win=dict(win='10-30 08:00~11-02 08:00', payers=PH['hw_win_ph']['payers'], buyers=PH['hw_win_ph']['buyers'], rev=float(PH['hw_win_ph']['rev'])))
hw['sensitivity'] = [sens(cell('hw_win', 'hw102')['arpu'] / cell('hw_pre', 'hw102')['arpu'], '主口径：万圣同周期 D13~15 ÷ D10~12')] + \
    [sens(k_ph, '相位对齐：万圣后移 1 天（大富翁 P3 首日落在窗前末日，同黑五）'), sens(1.0, '万圣不下滑（×1.0）')]
hw['verdict_range'] = dict(low=min(x['total_per_give'] for x in hw['sensitivity']), high=max(x['total_per_give'] for x in hw['sensitivity']), conservative=roi['lift_per_give_adj'])
hw['eight_pack_relation'] = '8 个包全是大富翁（航海）线：207104~112 = 航海罗盘连锁 463（送罗盘 Item_1057/1058，大富翁骰子），280002/4/5 = 航海珍宝罐（大富翁存钱罐，P1~P4 共用）'
hw['phase_timeline'] = [
    dict(fest='万圣', days='D10~12（10-26~28）', items='大富翁 P2（102812）第 3~5 天、10-29 07:59 收（数仓参与末时刻）；猜酒杯段 2 在开；弹弹乐实例 10-27 13:50 下发、礼包未开卖'),
    dict(fest='万圣', days='D13~15（10-29~31）', items='大富翁 P3 10-29 开 = 第 1~3 天（万圣回归口径 P3 10-29~11-02）；猜酒杯段 2 10-31 07:59 收；弹珠跨服榜 2033 10-31 08:00 开、弹弹乐连锁 10-31 08:22 开卖'),
    dict(fest='黑五', days='D10~12（11-23~25）', items='航海 P2（102816）第 3~4 天、11-25 07:59 收；航海 P3 11-25 开 = 第 1 天；挖孔 W2 11-23 开'),
    dict(fest='黑五', days='D13~15（11-26~28）', items='航海 P3 第 2~4 天；挖孔 W2 第 4~6 天；3735 海妖 11-26 开；折扣券 103745'),
]
AL = L('hw102_alive'); alive = {x['server_id'] for x in AL}
hw['server_check'] = dict(listed=len(SS['hw102']), alive=len(alive), no_login=sorted(set(SS['hw102']) - alive),
                          verdict='102 服清单里 20 服在 D10~D15 无任何登录 = 10-19 已合服的源服（万圣回归口径统一 §1），活着的 82 服全程有登录、无提前停服；这 20 服无登录无订单，剔与不剔数字完全相同，服段不变。万圣付费 1,331 < 黑五 1,559 是两批服本身不同（共同 61 服），只比率。')
hw_tot = HC[('hw_win', 'hw102')]; hw_tot_p = HC[('hw_pre', 'hw102')]
hw['festival_uplift_hw'] = round(float(hw_tot['rev']) / float(hw_tot_p['rev']), 4)
gt['halloween'] = hw
json.dump(gt, open(os.path.join(H, '..', 'gt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    print(json.dumps({k: gt[k] for k in ['overall', 'funnel', 'roi', 'cov', 'user_origin', 'did']}, ensure_ascii=False, indent=1))
    for x in rt:
        print(x)
    print(gt['full_price_orders']['by_reason'])
