# -*- coding: utf-8 -*-
"""读 data/*.json -> gt.json（报告里所有数字只在这里算一次）"""
import json, collections, datetime, io, os
D = os.path.dirname(os.path.abspath(__file__))
L = lambda n: json.load(io.open(os.path.join(D, 'data', n + '.json'), encoding='utf-8'))


def pct(a, q):
    if not a:
        return None
    a = sorted(a); i = (len(a) - 1) * q; lo = int(i); hi = min(lo + 1, len(a) - 1)
    return round(a[lo] + (a[hi] - a[lo]) * (i - lo), 1)


def dist(a):
    return dict(n=len(a), mean=round(sum(a) / len(a), 1) if a else None,
                p25=pct(a, .25), p50=pct(a, .5), p75=pct(a, .75), p90=pct(a, .9))


SNAP = datetime.date(2026, 10, 18)
gt = {}
# ---------------- 基础人群（近 30 天登录 = MAU；近 7 天 = WAU）
base = {}
for k in range(5):
    for r in L(f'u_base_{k}'):
        base[r['user_id']] = r
hold = {r['user_id']: r for r in L('u_hold')}
sopen = {r['server_id']: r['d0'] for r in L('t5')}


def age_seg(sid):
    d = sopen.get(sid)
    if not d:
        return '未知'
    a = (SNAP - datetime.date.fromisoformat(d)).days
    return '<30天' if a < 30 else '30-90天' if a < 90 else '90-180天' if a < 180 else '180-365天' if a < 365 else '>365天'


RL = {'chaoR': '超R', 'daR': '大R', 'zhongR': '中R', 'xiaoR': '小R', None: '非R(从未付费)'}


def act_seg(r):
    return ('近7天登录6-7天' if r['d7'] >= 6 else '近7天登录3-5天' if r['d7'] >= 3
            else '近7天登录1-2天' if r['d7'] >= 1 else '近7天没来')


for u, r in base.items():
    h = hold.get(u)
    r['has'] = h is not None
    r['n_cards'] = h['n_cards'] if h else 0
    r['n_comp'] = (h['n_comp'] or 0) if h else 0
    r['age'] = age_seg(r['sid']); r['R'] = RL.get(r['rlevel'], r['rlevel']); r['act'] = act_seg(r)
wau = [r for r in base.values() if r['d7'] >= 1]
core = [r for r in wau if r['d7'] >= 6]
stable = [r for r in base.values() if r['d30'] >= 25]
gt['pop'] = dict(mau=len(base), wau=len(wau), core=len(core), stable=len(stable), holders_all=len(hold),
                 holders_in_mau=sum(r['has'] for r in base.values()), holders_in_wau=sum(r['has'] for r in wau),
                 holders_in_core=sum(r['has'] for r in core), holders_in_stable=sum(r['has'] for r in stable))


def seg_table(rows, key, order):
    out = []
    g = collections.defaultdict(list)
    for r in rows:
        g[key(r)].append(r)
    for k in order:
        a = g.get(k, [])
        if not a:
            continue
        hs = [x for x in a if x['has']]
        out.append(dict(seg=k, n=len(a), holders=len(hs), rate=round(len(hs) / len(a) * 100, 1),
                        cards_p50_holder=pct([x['n_cards'] for x in hs], .5),
                        cards_p50_all=pct([x['n_cards'] for x in a], .5),
                        comp_p50_holder=pct([x['n_comp'] for x in hs], .5),
                        full=sum(1 for x in hs if x['n_comp'] == 16)))
    return out


AGE = ['<30天', '30-90天', '90-180天', '180-365天', '>365天', '未知']
RO = ['超R', '大R', '中R', '小R', '非R(从未付费)']
AO = ['近7天登录6-7天', '近7天登录3-5天', '近7天登录1-2天']
gt['seg_age'] = seg_table(wau, lambda r: r['age'], AGE)
gt['seg_R'] = seg_table(wau, lambda r: r['R'], RO)
gt['seg_act'] = seg_table(wau, lambda r: r['act'], AO)
gt['seg_age_core'] = seg_table(core, lambda r: r['age'], AGE)
gt['seg_R_core'] = seg_table(core, lambda r: r['R'], RO)
# ---------------- 收集度
H = list(hold.values())
gt['coll_holders'] = dist([h['n_cards'] for h in H])
gt['coll_wau_holders'] = dist([r['n_cards'] for r in wau if r['has']])
gt['coll_core'] = dist([r['n_cards'] for r in core])
gt['comp_holders'] = dist([h['n_comp'] or 0 for h in H])
gt['comp_core'] = dist([r['n_comp'] for r in core])
gt['full_book'] = dict(holders=sum(1 for h in H if (h['n_comp'] or 0) == 16),
                       wau=sum(1 for r in wau if r['n_comp'] == 16), core=sum(1 for r in core if r['n_comp'] == 16))
B = [(1, 9), (10, 27), (28, 45), (46, 63), (64, 81), (82, 99), (100, 117), (118, 135), (136, 143), (144, 144)]


def buckets(a):
    return [dict(b=f'{lo}-{hi}' if lo != hi else f'{lo}', n=sum(1 for x in a if lo <= x <= hi)) for lo, hi in [(0, 0)] + B]


gt['card_buckets_core'] = buckets([r['n_cards'] for r in core])
gt['card_buckets_holders'] = buckets([h['n_cards'] for h in H])
gc = collections.Counter(); core_gc = collections.Counter()
for h in H:
    for g in (h['comp_list'] or '').split(','):
        if g:
            gc[int(g)] += 1
for r in core:
    h = hold.get(r['user_id'])
    if h:
        for g in (h['comp_list'] or '').split(','):
            if g:
                core_gc[int(g)] += 1
cfg = L('cfg_cards')
gstar = collections.defaultdict(collections.Counter)
for c in cfg:
    gstar[c['group'] - 11071000][c['star']] += 1
gt['groups'] = [dict(g=g, s3=gstar[g][3], s4=gstar[g][4], s5=gstar[g][5], comp=gc[g],
                     rate_holders=round(gc[g] / len(H) * 100, 1), comp_core=core_gc[g],
                     rate_core=round(core_gc[g] / len(core) * 100, 1)) for g in range(1, 17)]
ch = L('card_holders')
st = collections.defaultdict(list)
for c in ch:
    st[c['star']].append(c['holders'])
gt['star_hold'] = [dict(star=s, cards=len(v), mean_holders=round(sum(v) / len(v)),
                        rate=round(sum(v) / len(v) / len(H) * 100, 1),
                        min_rate=round(min(v) / len(H) * 100, 1), max_rate=round(max(v) / len(H) * 100, 1))
                   for s, v in sorted(st.items())]
gt['star_cfg'] = {s: sum(1 for c in cfg if c['star'] == s) for s in (3, 4, 5)}
# ---------------- 卡包来源（09-21 ~ 10-18 四整周）
src = collections.defaultdict(lambda: [0, 0, 0, 0, 0]); su = collections.defaultdict(lambda: [0, 0, 0, 0])
for w in range(1, 5):
    for r in L(f'pk_src_w{w}'):
        k = (r['asset_id'][5:], r['change_type'], r['reason_id'], r['sub'])
        src[k][w] = r['qty']; src[k][0] += r['qty']; su[k][w - 1] = r['u']
gt['pk_src'] = [dict(asset=k[0], ct=k[1], reason=k[2], sub=k[3], qty4w=v[0], wk=v[1:], users_wk=su[k])
                for k, v in sorted(src.items(), key=lambda x: -x[1][0])]
ar = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for r in L('actres_pack'):
    k = (r['cfg'], r['item'][2:]); ar[k][r['wk']] = r['u']; ar[k][0] += r['qty']
gt['actres'] = [dict(cfg=k[0], asset=k[1], qty4w=v[0], users_wk=v[1:]) for k, v in sorted(ar.items(), key=lambda x: -x[1][0])]
gt['card_flow'] = L('card_flow'); gt['evt'] = L('evt'); gt['rew_claim'] = L('rew_claim')
# ---------------- 每人每周（4 周平均）
pu = collections.defaultdict(collections.Counter)
for w in range(1, 5):
    for r in L(f'pk_user_w{w}'):
        c = pu[r['user_id']]
        for f in ('got_free', 'got_shop', 'got_gift', 'opened', 'coin_in', 'coin_out'):
            c[f] += r[f] or 0
cu = {r['user_id']: r for r in L('card_user')}


def wk(rows, fn):
    return [fn(pu[r['user_id']], cu.get(r['user_id'], {})) / 4 for r in rows]


gt['pack_week'] = {}
for name, rows in (('近7天登录6-7天', core), ('近30天登录≥25天', stable), ('WAU全体', wau)):
    gt['pack_week'][name] = dict(
        free_packs=dist(wk(rows, lambda p, c: p['got_free'] - p['got_gift'])),
        shop_packs=dist(wk(rows, lambda p, c: p['got_shop'])),
        gift_packs=dist(wk(rows, lambda p, c: p['got_gift'])),
        all_packs=dist(wk(rows, lambda p, c: p['got_free'] + p['got_shop'])),
        opened=dist(wk(rows, lambda p, c: p['opened'])),
        cards_gain=dist(wk(rows, lambda p, c: c.get('gain') or 0)),
        recv=dist(wk(rows, lambda p, c: c.get('recv') or 0)),
        coin_in=dist(wk(rows, lambda p, c: p['coin_in'])))
# ---------------- R 级 / 付费（稳定活跃人群里比，排除活跃差异）
gt['R_stable'] = []
for k in RO:
    a = [r for r in stable if r['R'] == k]
    if not a:
        continue
    gt['R_stable'].append(dict(R=k, n=len(a), has=round(sum(r['has'] for r in a) / len(a) * 100, 1),
                               cards=dist([r['n_cards'] for r in a]), comp_p50=pct([r['n_comp'] for r in a], .5),
                               full=sum(1 for r in a if r['n_comp'] == 16),
                               full_rate=round(sum(1 for r in a if r['n_comp'] == 16) / len(a) * 100, 1),
                               opened_wk_p50=pct(wk(a, lambda p, c: p['opened']), .5),
                               gift_wk_mean=round(sum(wk(a, lambda p, c: p['got_gift'])) / len(a), 2),
                               gift_users=sum(1 for r in a if pu[r['user_id']]['got_gift'] > 0)))
gt['pay_vs_free'] = []
for name, f in (('近30天付过费', lambda r: r['pay30'] > 0), ('近30天没付费', lambda r: r['pay30'] == 0)):
    a = [r for r in stable if f(r)]
    gt['pay_vs_free'].append(dict(seg=name, n=len(a), cards=dist([r['n_cards'] for r in a]),
                                  comp_p50=pct([r['n_comp'] for r in a], .5),
                                  full_rate=round(sum(1 for r in a if r['n_comp'] == 16) / len(a) * 100, 1),
                                  opened_wk=dist(wk(a, lambda p, c: p['opened']))))
gt['payers_stable'] = sum(1 for r in stable if r['pay30'] > 0)
gt['gift_buyers_stable'] = sum(1 for r in stable if pu[r['user_id']]['got_gift'] > 0)
# ---------------- 赠卡 / 心愿（4 周）
eu = {r['user_id']: r for r in L('evt_user')}
wh = [r for r in wau if r['has']]
def cnt(rows, fn): return sum(1 for r in rows if fn(r['user_id']))
W = lambda u: (eu.get(u, {}).get('wish') or 0) > 0
DN = lambda u: (eu.get(u, {}).get('donate') or 0) > 0
RV = lambda u: (cu.get(u, {}).get('recv') or 0) > 0
gt['social'] = dict(wau_holders=len(wh), wish=cnt(wh, W), donate=cnt(wh, DN), recv=cnt(wh, RV),
                    core=len(core), core_wish=cnt(core, W), core_donate=cnt(core, DN), core_recv=cnt(core, RV))
# ---------------- 趋势
tw = {r['wk']: r for r in L('trend_week')}
gt['trend'] = [dict(wk=r['wk'], wau=r['wau'], openers=tw.get(r['wk'], {}).get('openers'),
                    opened=tw.get(r['wk'], {}).get('opened'),
                    rate=round(tw[r['wk']]['openers'] / r['wau'] * 100, 1) if r['wk'] in tw else None)
               for r in L('wau_week')]
gt['trend_month'] = [L(f'trend_m{m}')[0] for m in ('06', '07', '08', '09', '10')]
# ---------------- 付费：每日特惠（含 230005 臻选宝箱）4 周营收 vs 全游戏
dp = L('dailypack_rev'); rt = L('rev_total')[0]
gt['dailypack'] = dict(rows=dp, rev=round(sum(r['rev'] for r in dp), 0), orders=sum(r['orders'] for r in dp),
                       total_rev=round(rt['rev'], 0), total_payers=rt['payers'],
                       share=round(sum(r['rev'] for r in dp) / rt['rev'] * 100, 1))
db = L('dailypack_buyers')[0]
gt['dailypack'].update(buyers=db['buyers'], payrate_in_payers=round(db['buyers'] / rt['payers'] * 100, 1),
                       arppu=round(db['rev'] / db['buyers'], 1), arpu_payers=round(db['rev'] / rt['payers'], 2))
gt['servers'] = L('server_cnt')[0]
# ---------------- 卡包供给结构（4 周合计，不含回收币商店 1601 = 重复卡循环）
def q(asset_ct_reason_sub):
    return sum(r['qty4w'] for r in gt['pk_src'] if (r['asset'], r['ct'], r['reason'], r['sub']) == asset_ct_reason_sub)
packs = ('230000', '230001', '230002', '230003', '230004', '230005', '230006')
inflow = [r for r in gt['pk_src'] if r['ct'] == '1' and r['asset'] in packs]
def chan(r):
    if r['reason'] == 'activity_reward': return 'act'
    if r['reason'] == 'daily_task_box_reward': return '每日任务活跃宝箱'
    if r['reason'] == 'item_op_activity_unclaimed_reward': return '活动未领奖补发邮件(模板101109)'
    if r['reason'] == 'shopitem_buy_item' and r['sub'].startswith('1601_'): return '集卡商店(回收币)'
    if r['reason'] == 'shopitem_buy_item' and r['sub'].startswith(('1021_', '1022_')): return '公会商店(公会贡献)'
    if r['reason'] == 'shopitem_buy_item' and r['sub'].startswith('1204_'): return '奇观商店(女神之辉)'
    if r['reason'] == 'buy_gift': return '每日特惠礼包(付费)'
    if r['reason'] == 'item_op_intelligence_task_reward': return '情报任务'
    if r['reason'] == 'wonder_goddess_gallery_reward': return '奇观女神祭祀'
    return r['reason']
ch = collections.Counter()
for r in inflow:
    ch[chan(r)] += r['qty4w']
ACTN = {'104801': '远航战备(日常小榜)', '100701': '最佳酒馆', '100702': '酒馆争霸(跨服)'}
for r in gt['actres']:
    nm = ACTN.get(r['cfg']) or ('宝山龟挑战赛(个人)' if r['cfg'].startswith('1006') else '宝山龟公会榜' if r['cfg'].startswith('1012') else r['cfg'])
    ch[nm] += r['qty4w']
act_total = ch.pop('act')
act_matched = sum(r['qty4w'] for r in gt['actres'])
tot = sum(ch.values())
gt['channels'] = dict(rows=[dict(ch=k, qty4w=v, per_week=round(v / 4), share=round(v / tot * 100, 1)) for k, v in ch.most_common()],
                      total4w=tot, act_reason_total=act_total, act_matched=act_matched)
coin_in = q(('230007', '1', 'card_gallary_recycle', ''))
coin_out = sum(r['qty4w'] for r in gt['pk_src'] if r['asset'] == '230007' and r['ct'] == '2')
gt['coin'] = dict(in4w=coin_in, out4w=coin_out, spend_rate=round(coin_out / coin_in * 100, 1),
                  shop=[dict(sub=r['sub'], coins=r['qty4w'], users_wk=r['users_wk']) for r in gt['pk_src'] if r['asset'] == '230007' and r['ct'] == '2'])
json.dump(gt, io.open(os.path.join(D, 'gt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
