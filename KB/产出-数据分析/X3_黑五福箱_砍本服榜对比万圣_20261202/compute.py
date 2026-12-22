# python -X utf8 compute.py  → ground_truth.json（报告只读它）
import json, re, math, statistics as st
from pathlib import Path
R = Path(__file__).parent
SRC = Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_黑五第一轮福箱_互动触达与榜收入_20261123')
ANN = Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_福箱对比周年两期_20261026\box3_raw.json')
L = lambda n: json.loads((R / 'data' / (n + '.json')).read_text(encoding='utf-8'))


def svlist(lb):
    s = (SRC / f'{lb}_payments.sql').read_text(encoding='utf-8')
    return [int(x) for x in re.search(r'IN \(([\d,]+)\) GROUP BY', s).group(1).split(',')]


DAYS = {'bf': 10.0, 'hw': (9 * 24 * 60 + 16 * 60 + 14) / 1440}  # hw 10-16 15:46 ~ 10-26 08:00
SV = {lb: svlist(lb) for lb in ('bf', 'hw')}
COMMON = sorted(set(SV['bf']) & set(SV['hw']))
TIERS = [('超R', 1000, 1e18), ('大R', 200, 1000), ('中R', 50, 200), ('小R', 0.01, 50), ('段前未付费', -1, 0.01)]


def tier(x):
    for n, a, b in TIERS:
        if a <= x < b:
            return n


def pct(a, q):
    a = sorted(a)
    if not a:
        return 0
    k = (len(a) - 1) * q
    f = int(k)
    c = min(f + 1, len(a) - 1)
    return a[f] + (a[c] - a[f]) * (k - f)


def r2(x):
    return round(x, 2)


def dist(a):
    if not a:
        return dict(mean=0, p25=0, median=0, p75=0, max=0, sum=0)
    return dict(mean=r2(st.mean(a)), p25=r2(pct(a, .25)), median=r2(pct(a, .5)), p75=r2(pct(a, .75)), max=r2(max(a)), sum=r2(sum(a)))


def build(lb, servers=None):
    pay = L(f'{lb}_payments'); opn = L(f'{lb}_opens')
    prior = {r['user_id']: float(r['prior_rev'] or 0) for r in L(f'{lb}_prior')}
    oprior = {r['user_id']: float(r['prior_rev'] or 0) for r in L(f'{lb}_opener_prior')}
    if servers:
        S = set(servers)
        pay = [r for r in pay if int(r['sid']) in S]
        opn = [r for r in opn if int(r['sid']) in S]
    svs = servers or SV[lb]
    nsv = len(svs); days = DAYS[lb]
    paid = {r['user_id']: r for r in pay}
    box = {r['user_id']: float(r['box_rev'] or 0) for r in pay}
    buyers = [u for u, v in box.items() if v > 0]
    rev = sum(box.values()); game = sum(float(r['game_rev']) for r in pay); payers = len(pay)
    o = {'n_servers': nsv, 'days': r2(days)}
    o['overall'] = dict(payers=payers, buyers=len(buyers), box_rev=r2(rev), game_rev=r2(game), nonbox_rev=r2(game - rev),
                        payrate=r2(100 * len(buyers) / payers), arpc=r2(rev / payers), arppu=r2(rev / len(buyers)),
                        nonbox_arpc=r2((game - rev) / payers), box_share_of_game=r2(100 * rev / game),
                        box_rev_per_server_day=r2(rev / nsv / days), payers_per_server=r2(payers / nsv))
    tr = []
    for n, _, _ in TIERS:
        us = [u for u in paid if tier(prior.get(u, 0)) == n]
        b = [u for u in us if box[u] > 0]
        rv = sum(box[u] for u in us); gv = sum(float(paid[u]['game_rev']) for u in us)
        tr.append(dict(tier=n, payers=len(us), buyers=len(b), payrate=r2(100 * len(b) / len(us)) if us else 0,
                       arpc=r2(rv / len(us)) if us else 0, arppu=r2(rv / len(b)) if b else 0, box_rev=r2(rv),
                       rev_share=r2(100 * rv / rev) if rev else 0, nonbox_arpc=r2((gv - rv) / len(us)) if us else 0))
    o['tiers'] = tr
    s = sorted((box[u] for u in buyers), reverse=True)
    o['head_spend'] = {f'top{k}': r2(sum(s[:k])) for k in (1, 3, 10, 20, 50)}
    o['head_spend']['top20_share'] = r2(100 * sum(s[:20]) / rev)
    o['spend_bands'] = [dict(band=f'>={t}', n=sum(x >= t for x in s), rev=r2(sum(x for x in s if x >= t))) for t in (100, 200, 400, 800, 1500)]
    ops = sorted(opn, key=lambda r: -float(r['opens']))
    o['opens_rank'] = {f'top{k}_box': r2(sum(box.get(r['user_id'], 0) for r in ops[:k])) for k in (1, 3, 10, 20)}
    o['opens_rank']['rank1_opens'] = int(float(ops[0]['opens'])); o['opens_rank']['rank20_opens'] = int(float(ops[19]['opens']))
    oc = [float(r['opens']) for r in opn]
    bins = [(0, 500), (500, 1000), (1000, 1500), (1500, 2000), (2000, 2500), (2500, 3000), (3000, 3500), (3500, 4000),
            (4000, 4500), (4500, 5000), (5000, 7000), (7000, 10 ** 9)]
    o['opens_bins'] = [dict(lo=a, hi=b, n=sum(a <= x < b for x in oc),
                            buyers=sum(1 for r in opn if a <= float(r['opens']) < b and box.get(r['user_id'], 0) > 0),
                            box=r2(sum(box.get(r['user_id'], 0) for r in opn if a <= float(r['opens']) < b))) for a, b in bins]
    o['openers'] = len(oc); o['ge2500'] = sum(x >= 2500 for x in oc); o['ge4000'] = sum(x >= 4000 for x in oc); o['ge5000'] = sum(x >= 5000 for x in oc)
    by = {}
    for r in opn:
        by.setdefault(int(r['sid']), []).append(r)
    bybox = {}
    for u, v in box.items():
        if v > 0:
            bybox.setdefault(int(paid[u]['sid']), []).append(v)
    first_box, first_opens, cnt2500, top3, first_users = [], [], [], [], []
    for sv in svs:
        rs = sorted(by.get(sv, []), key=lambda r: -float(r['opens']))
        cnt2500.append(sum(float(r['opens']) >= 2500 for r in rs))
        if rs:
            first_opens.append(float(rs[0]['opens'])); first_users.append(rs[0]['user_id'])
        else:
            first_opens.append(0)
        first_box.append(max(bybox.get(sv, [0])))
        for r in rs[:3]:
            if float(r['opens']) >= 2500:
                top3.append(r['user_id'])
    o['server_first_box'] = dist(first_box)
    o['server_first_opens'] = dist(first_opens)
    o['server_first_byopens_box'] = dist([box.get(u, 0) for u in first_users])
    o['server_first_box_bands'] = [dict(band=f'>={t}', servers=sum(x >= t for x in first_box)) for t in (200, 400, 800, 1500)]
    o['server_first_box_list'] = sorted(first_box)
    o['servers_ge2500_dist'] = {k: sum(1 for c in cnt2500 if (c >= 4 if k == '4+' else c == int(k))) for k in ('0', '1', '2', '3', '4+')}
    o['servers_with_qualifier'] = sum(c > 0 for c in cnt2500)
    o['servers_with_qualifier_pct'] = r2(100 * sum(c > 0 for c in cnt2500) / nsv)
    o['qualifiers_per_server'] = r2(sum(cnt2500) / nsv)
    tb = [box.get(u, 0) for u in top3]
    o['server_top3_ge2500'] = dict(n=len(top3), lt400=sum(x < 400 for x in tb), **dist(tb))
    skin = top3 if lb == 'hw' else [r['user_id'] for r in opn if float(r['opens']) >= 4000]
    sb = [box.get(u, 0) for u in skin]
    o['legend_skin'] = dict(rule='本服前3且≥2500次（按开箱推算）' if lb == 'hw' else '累计开箱≥4000次', n=len(skin), **dist(sb),
                            lt400=sum(x < 400 for x in sb), b400_800=sum(400 <= x < 800 for x in sb),
                            b800_1500=sum(800 <= x < 1500 for x in sb), ge1500=sum(x >= 1500 for x in sb))
    q = [r['user_id'] for r in opn if float(r['opens']) >= 2500]
    o['qualifier_tiers'] = {n: sum(1 for u in q if tier(oprior.get(u, 0)) == n) for n, _, _ in TIERS}
    return o


out = {'meta': dict(windows={'bf': '2026-11-13 08:00 ~ 11-23 08:00 北京', 'hw': '2026-10-16 15:46 ~ 10-26 08:00 北京'},
                    servers={'bf': len(SV['bf']), 'hw': len(SV['hw']), 'common': len(COMMON)}, common=COMMON)}
for lb in ('bf', 'hw'):
    out[lb] = build(lb)
    out[lb + '_common'] = build(lb, COMMON)

# 周年池1（无本服榜、≥5000次必得传说皮）参考，取自往期 box3_raw（UTC 整日窗口，口径见该案口径统一.md）
a = json.loads(ANN.read_text(encoding='utf-8'))['周年池1·凌霜']
tot = [float(r['total']) for r in a['buy'] if float(r['total']) > 0]
payers = a['den']['payers']; rv = sum(tot); s = sorted(tot, reverse=True)
fb = {}
for r in a['buy']:
    if float(r['total']) > 0:
        fb[r['sid']] = max(fb.get(r['sid'], 0), float(r['total']))
first = list(fb.values()) + [0] * max(0, a['n_srv'] - len(fb))
by = {}
for r in a['opens']:
    by.setdefault(r['sid'], []).append(float(r['opens']))
cnt = [sum(x >= 2500 for x in v) for v in by.values()]
out['ann1'] = dict(n_servers=a['n_srv'], days=10, payers=payers, buyers=len(tot), box_rev=r2(rv), game_rev=a['den']['rev'],
                   payrate=r2(100 * len(tot) / payers), arpc=r2(rv / payers), arppu=r2(rv / len(tot)),
                   nonbox_arpc=r2((a['den']['rev'] - rv) / payers),
                   top1=r2(s[0]), top3=r2(sum(s[:3])), top10=r2(sum(s[:10])), top20=r2(sum(s[:20])),
                   ge1500=sum(x >= 1500 for x in s), ge800=sum(x >= 800 for x in s), ge400=sum(x >= 400 for x in s),
                   server_first_box_median=r2(pct(first, .5)), server_first_box_mean=r2(sum(first) / a['n_srv']),
                   servers_with_qualifier_pct=r2(100 * sum(c > 0 for c in cnt) / a['n_srv']),
                   ge2500=sum(float(r['opens']) >= 2500 for r in a['opens']), ge5000=sum(float(r['opens']) >= 5000 for r in a['opens']),
                   box_rev_per_server_day=r2(rv / a['n_srv'] / 10))


def did(x, y, base):
    b = math.log(x['arpc'] / y['arpc']); c = math.log(x['nonbox_arpc'] / y['nonbox_arpc'])
    return dict(base=base, box_arpc_chg=r2(100 * (x['arpc'] / y['arpc'] - 1)),
                nonbox_arpc_chg=r2(100 * (x['nonbox_arpc'] / y['nonbox_arpc'] - 1)), did_logpts=r2(100 * (b - c)))


out['did'] = [did(out['bf']['overall'], out['hw']['overall'], '黑五 vs 万圣（全服段）'),
              did(out['bf_common']['overall'], out['hw_common']['overall'], '黑五 vs 万圣（共同服段）'),
              did(out['hw']['overall'], out['ann1'], '万圣 vs 周年池1（加本服榜那次，参考）')]
out['did_tiers'] = []
for tb, th in zip(out['bf']['tiers'], out['hw']['tiers']):
    if th['arpc'] > 0 and tb['arpc'] > 0 and th['nonbox_arpc'] > 0 and tb['nonbox_arpc'] > 0:
        out['did_tiers'].append(dict(tier=tb['tier'], box_arpc_chg=r2(100 * (tb['arpc'] / th['arpc'] - 1)),
                                     nonbox_arpc_chg=r2(100 * (tb['nonbox_arpc'] / th['nonbox_arpc'] - 1)),
                                     did_logpts=r2(100 * (math.log(tb['arpc'] / th['arpc']) - math.log(tb['nonbox_arpc'] / th['nonbox_arpc'])))))
# 福箱内 DID：受榜影响的头部（福箱花费≥$400）vs 不受影响的腰部（<$400），每付费玩家收入变化
def hb(o):
    head = [b for b in o['spend_bands'] if b['band'] == '>=400'][0]['rev']
    return head, o['overall']['box_rev'] - head, o['overall']['payers']
hB, bB, pB = hb(out['bf']); hH, bH, pH = hb(out['hw'])
out['did_head_body'] = dict(head_bf=r2(hB), head_hw=r2(hH), body_bf=r2(bB), body_hw=r2(bH),
                            head_per_payer_chg=r2(100 * ((hB / pB) / (hH / pH) - 1)), body_per_payer_chg=r2(100 * ((bB / pB) / (bH / pH) - 1)),
                            did_logpts=r2(100 * (math.log((hB / pB) / (hH / pH)) - math.log((bB / pB) / (bH / pH)))))
(R / 'ground_truth.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for k in ('bf', 'hw', 'bf_common', 'hw_common'):
        o = dict(out[k]); o.pop('server_first_box_list')
        print('=====', k); print(json.dumps(o, ensure_ascii=False))
    for k in ('ann1', 'did', 'did_tiers', 'did_head_body'):
        print('=====', k); print(json.dumps(out[k], ensure_ascii=False))
