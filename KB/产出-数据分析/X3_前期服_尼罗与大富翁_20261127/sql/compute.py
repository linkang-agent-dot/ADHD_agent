# 汇总：读 n3/n4/n4b/n5/n6/n7/n8 + windows.json + dim_iap.json + pack_config.json，输出 ground_truth.json（README 的数字只从这里取）
import json, io, os, collections
H = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(io.open(os.path.join(H, f), encoding='utf-8'))
W = {w['server_id']: w for w in L('windows.json')}
iap = {r['iap_id']: r for r in L('dim_iap.json')}

def grp_month(s):
    s = int(s)
    if s <= 2630: return '7月开服(2600-2630)'
    if s <= 2790: return '8月开服(2640-2790)'
    if s <= 2900: return '9月开服(2800-2900)'
    if s <= 3050: return '10月开服(2910-3050)'
    return '目前·11月开服(3060-3090,窗口未走完)'
GROUPS = ['7月开服(2600-2630)', '8月开服(2640-2790)', '9月开服(2800-2900)', '10月开服(2910-3050)', '目前·11月开服(3060-3090,窗口未走完)']
def sched(s): return '老排期:航行D19起10天(102808,iGame)' if W[s]['voy_cfg'] == '102808' else ('新排期:航行D22起7天(102810,TC2708)' if W[s]['voy_cfg'] == '102810' else '航行未开')
COMPLETE = lambda s: int(s) <= 3050

base = collections.defaultdict(dict)
for r in L('n4_srv_base.json'): base[r['server_id']][r['k'] + '_act'] = r
for r in L('n4b_srv_pay.json'): base[r['server_id']][r['k'] + '_pay'] = r
fam = collections.defaultdict(dict)
for r in L('n7_family_buyers.json'): fam[r['server_id']][r['fam']] = r
part = collections.defaultdict(dict)
for r in L('n5_participation.json'): part[r['server_id']][r['k']] = r
bp = collections.defaultdict(dict)
for r in L('n6_bp_level.json'): bp[r['server_id']][r['cfg']] = r
servers = sorted(base, key=int)

def agg(sv):
    o = {'servers': len(sv)}
    for k in ('nile', 'voy'):
        sv2 = [s for s in sv if k + '_pay' in base[s]]
        pay = sum(base[s][k + '_pay']['payers'] for s in sv2); rev_all = sum(base[s][k + '_pay']['rev'] for s in sv2)
        act = sum(base[s][k + '_act']['users'] for s in sv2 if k + '_act' in base[s])
        ud = sum(base[s][k + '_act']['user_days'] for s in sv2 if k + '_act' in base[s])
        days = sum(base[s][k + '_act']['days'] for s in sv2 if k + '_act' in base[s])
        b = sum(fam[s][k]['buyers'] for s in sv2 if k in fam[s]); rv = sum(fam[s][k]['rev'] for s in sv2 if k in fam[s])
        o[k] = dict(servers=len(sv2), server_days=days, payers_all=pay, rev_all=round(rev_all, 2), window_actives=act, dau_avg_per_srv=round(ud / days, 1) if days else None,
                    rev=round(rv, 2), buyers=b, payrate=round(b / pay, 4) if pay else None, arpu_payer=round(rv / pay, 2) if pay else None,
                    arppu=round(rv / b, 2) if b else None, share_of_all_rev=round(rv / rev_all, 4) if rev_all else None,
                    rev_per_srv_day=round(rv / days, 1) if days else None)
    # participation: nile window based
    for k, d in (('wheel', 'nile'), ('nile_exch', 'nile'), ('visit', 'nile'), ('dice', 'nile')):
        u = sum(part[s][k]['users'] for s in sv if k in part[s])
        den = sum(base[s]['nile_act']['users'] for s in sv if 'nile_act' in base[s]) if k != 'dice' else sum(base[s]['voy_act']['users'] for s in sv if 'voy_act' in base[s])
        o['part_' + k] = dict(users=u, rate=round(u / den, 4) if den else None, den=den)
    dk = ['b_lt10', 'b10_30', 'b30_100', 'b100_300', 'b300_1000', 'b1000p']
    o['dice_dist'] = {x: sum(part[s]['dice'][x] for s in sv if 'dice' in part[s]) for x in dk}
    o['wheel_dist'] = {x: sum(part[s]['wheel'][x] for s in sv if 'wheel' in part[s]) for x in dk}
    for c in ('102234', '102256'):
        ks = ['users', 'ge1', 'ge5', 'ge10', 'ge15', 'ge20']
        o['bp_' + c] = {x: sum(bp[s][c][x] for s in sv if c in bp[s]) for x in ks}
    return o

out = {'by_month': {g: agg([s for s in servers if grp_month(s) == g]) for g in GROUPS},
       'by_schedule': {g: agg([s for s in servers if COMPLETE(s) and sched(s) == g]) for g in ('老排期:航行D19起10天(102808,iGame)', '新排期:航行D22起7天(102810,TC2708)')},
       'complete_all': agg([s for s in servers if COMPLETE(s)])}

# 档位分布（已走完窗口的服）
pc = {p['id']: p for p in L('pack_config.json')}
extra = {'210630': ('尼罗装饰特惠', 19.99), '210631': ('尼罗装饰特惠', 19.99), '210632': ('尼罗装饰特惠', 19.99)}
for i, p in enumerate([1.99, 4.99, 9.99, 19.99, 49.99, 99.99, 99.99, 99.99, 99.99, 99.99, 99.99]):
    extra[str(2808012 + i)] = (f'尼罗航海成就礼包第{i+1}档', p)
NILE = ['210602', '210604', '210606', '210608', '210610', '210612', '210613', '210614', '210615', '210616', '210617', '210630', '210631', '210632', '130020', '130021']
VOY = ['207104', '207106', '207108', '207110', '207112', '207130', '13017', '13039', '13018', '13019', '13020', '280002', '280003', '280004', '280005', '130055', '130056'] + [str(x) for x in range(2808012, 2808023)]
cnt = collections.defaultdict(lambda: dict(buyers=0, orders=0, rev=0.0, servers=set(), by_sched=collections.Counter()))
for r in L('n3_iap_window.json'):
    if r['ph'] != 'win' or not COMPLETE(r['server_id']): continue
    if r['iap_id'] in VOY and not r['in_voy']: continue
    c = cnt[r['iap_id']]; c['buyers'] += r['buyers']; c['orders'] += r['orders']; c['rev'] += r['rev']; c['servers'].add(r['server_id']); c['by_sched'][sched(r['server_id'])] += r['buyers']
ca = out['complete_all']
tiers = []
for famname, ids, den in (('尼罗之辉', NILE, ca['nile']['payers_all']), ('尼罗航行大富翁', VOY, ca['voy']['payers_all'])):
    for i in ids:
        c = cnt.get(i); p = pc.get(i)
        name = (p['note'] if p else extra.get(i, ('?',))[0]); price = (p['price'] if p else extra.get(i, (None, None))[1])
        tiers.append(dict(fam=famname, iap=i, name=name, price=price, buycount=(p['buy'] if p else '1'), buyers=c['buyers'] if c else 0, orders=c['orders'] if c else 0,
                          rev=round(c['rev'], 2) if c else 0, servers=len(c['servers']) if c else 0, buy_rate_of_payers=round((c['buyers'] if c else 0) / den, 4),
                          buyers_by_sched=dict(c['by_sched']) if c else {}))
out['tiers'] = tiers

# 同窗口其他内容（已走完的服，尼罗窗口内全量 iap）按类别/命名
cat = collections.Counter(); tot = 0
grp_named = collections.Counter()
NAMED = {'海妖(阿斯忒里亚D28/提亚马特余热等,iap_type=海妖)': lambda m: m.get('iap_type') == '海妖',
         '艾琳娜(D22狩猎)': lambda m: '艾琳娜' in (m.get('iap_id_name') or ''),
         '维奥莱特/圣裁之心(D18)': lambda m: any(x in (m.get('iap_id_name') or '') for x in ('维奥莱特', '圣裁')),
         '夜玫瑰(D24幻彩)': lambda m: '玫瑰' in (m.get('iap_id_name') or ''),
         '相片墙首展(相册)': lambda m: '相片墙' in (m.get('iap_id_name') or ''),
         '冠军之路(D26)': lambda m: any(x in (m.get('iap_id_name') or '') for x in ('冠军之路', '行动次数')),
         }
for r in L('n3_iap_window.json'):
    if r['ph'] != 'win' or not COMPLETE(r['server_id']): continue
    tot += r['rev']; m = iap.get(r['iap_id'], {})
    if r['iap_id'] in NILE: grp_named['尼罗之辉(家族)'] += r['rev']; continue
    if r['iap_id'] in VOY: grp_named['尼罗航行大富翁(家族,含航行窗外少量)'] += r['rev']; continue
    for k, f in NAMED.items():
        if f(m): grp_named[k] += r['rev']; break
    else: grp_named['其他(常驻/每日/储蓄罐等)'] += r['rev']
out['window_mix'] = dict(total=round(tot, 2), parts={k: dict(rev=round(v, 2), share=round(v / tot, 4)) for k, v in grp_named.most_common()})

# 花费分层（已走完的服）
sp = collections.defaultdict(list)
for r in L('n8_family_user_spend.json'):
    if COMPLETE(r['server_id']): sp[r['fam']].append(r['spend'])
lay = {}
for k, v in sp.items():
    bk = [(0, 10), (10, 20), (20, 50), (50, 100), (100, 200), (200, 10 ** 9)]
    lay[k] = [dict(rng=f'${a}-{b if b < 10**9 else "+"}', users=sum(1 for x in v if a <= x < b), rev=round(sum(x for x in v if a <= x < b), 2)) for a, b in bk]
    lay[k].append(dict(max=max(v), median=sorted(v)[len(v) // 2], n=len(v)))
out['spend_layers'] = lay
json.dump(out, io.open(os.path.join(H, 'ground_truth.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=list)
print(json.dumps({k: out[k] for k in ('by_month', 'by_schedule', 'complete_all')}, ensure_ascii=False, indent=0)[:9000])
print(json.dumps(out['window_mix'], ensure_ascii=False))
for t in tiers: print(t['fam'], t['iap'], t['name'][:20], t['price'], 'buy', t['buycount'], 'buyers', t['buyers'], 'rev', t['rev'], 'srv', t['servers'], t['buyers_by_sched'])
print(json.dumps(lay, ensure_ascii=False))
