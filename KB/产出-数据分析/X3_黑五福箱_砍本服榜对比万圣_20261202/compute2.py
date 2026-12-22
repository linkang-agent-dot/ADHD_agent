# python -X utf8 compute2.py → 把腰部/头部追加分析写进 ground_truth.json 的 v2 键（先跑 compute.py）
import json, ast, math, statistics as st
from pathlib import Path
R = Path(__file__).parent
L = lambda n: json.loads((R / 'data' / (n + '.json')).read_text(encoding='utf-8'))
GT = json.loads((R / 'ground_truth.json').read_text(encoding='utf-8'))
MON = Path(r'C:\ADHD_agent\skills\x3-festival-monitor\x3_blackfriday_daily.py')
r2 = lambda x: round(x, 2)

# ---- 模块映射：只执行日报脚本里的映射赋值语句（不导入、不运行日报）----
ns = {}
tree = ast.parse(MON.read_text(encoding='utf-8-sig'))
for n in tree.body:
    if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id in (
            'COUPON_PACK_IDS', 'FISHING_PACK_IDS', 'BF_OVERRIDE', '_HW_PACK_MODULE'):
        exec(compile(ast.Module([n], []), 'm', 'exec'), ns)
MAP = {'bf': ns['BF_OVERRIDE'], 'hw': ns['_HW_PACK_MODULE']}
# 粗分组（玩家能感知的玩法线）
def group(lb, iap):
    m = MAP[lb].get(str(iap))
    if m is None:
        return '非节日/常规礼包'
    for k, g in [('福箱', '福箱'), ('航海之路', '大富翁(航海之路+巡航BP)'), ('巡航通行证', '大富翁(航海之路+巡航BP)'),
                 ('挖孔', '挖孔(深渊探宝)'), ('深渊探宝', '挖孔(深渊探宝)'), ('老虎机', '老虎机'), ('3735', '3735黑五特惠'),
                 ('双倍券', '双倍券礼包(折扣券期)'), ('典藏', '皮肤典藏阶梯'), ('弹弹乐', '弹弹乐'), ('酒窖', '猜酒杯'), ('猜酒杯', '猜酒杯'),
                 ('每日礼包', '节日每日礼包'), ('限时抢购', '限时抢购'), ('预购', '预购'), ('钓鱼', '钓鱼大师'), ('鉴藏册', '集卡册/至尊直购'),
                 ('至尊直购', '集卡册/至尊直购'), ('哈妮', '万圣魔女哈妮(CP644)'), ('扭蛋', '扭蛋机'), ('许愿池', '许愿池'),
                 ('省省卡', '省省卡'), ('星光', '星光集结'), ('之约', '拜访门头(之约)')]:
        if k in m:
            return g
    return '其他节日礼包'

TIER = lambda x: '超R' if x >= 1000 else '大R' if x >= 200 else '中R' if x >= 50 else '小R' if x >= 0.01 else '段前未付费'
SEG = [('$1–20', 0.01, 20), ('$20–100', 20, 100), ('$100–400', 100, 400)]
HSEG = [('$400–800', 400, 800), ('$800–1500', 800, 1500), ('≥$1500', 1500, 1e12)]
STAGES = [50, 150, 200, 300, 400, 500, 750, 800, 1000, 1200, 1500, 1800, 2400]

D = {}
for lb in ('bf', 'hw'):
    pay = {r['user_id']: r for r in L(f'{lb}_payments')}
    box = {u: float(r['box_rev'] or 0) for u, r in pay.items()}
    prior = {r['user_id']: float(r['prior_rev'] or 0) for r in L(f'{lb}_prior')}
    opens = {r['user_id']: float(r['opens']) for r in L(f'{lb}_opens')}
    ui = {}
    for r in L(f'{lb}_user_iap'):
        g = group(lb, r['iap_id'])
        d = ui.setdefault(r['user_id'], {})
        d[g] = d.get(g, 0) + float(r['rev'])
    D[lb] = dict(pay=pay, box=box, prior=prior, opens=opens, ui=ui, payers=len(pay))

out = {}
# ---------- 一、腰部细分 ----------
seg = {}
for lb in ('hw', 'bf'):
    d = D[lb]; rows = []
    for name, a, b in SEG + HSEG:
        us = [u for u, v in d['box'].items() if a <= v < b]
        rv = sum(d['box'][u] for u in us)
        op = [d['opens'].get(u, 0) for u in us]
        rows.append(dict(seg=name, n=len(us), payrate=r2(100 * len(us) / d['payers']), arpu=r2(rv / d['payers']),
                         arppu=r2(rv / len(us)) if us else 0, rev=r2(rv), opens_median=r2(st.median(op)) if op else 0))
    seg[lb] = rows
out['seg'] = seg
# 腰部 × R 级
segr = {}
for lb in ('hw', 'bf'):
    d = D[lb]; t = {}
    for tr in ('超R', '大R', '中R', '小R', '段前未付费'):
        base = [u for u in d['pay'] if TIER(d['prior'].get(u, 0)) == tr]
        row = dict(tier=tr, payers=len(base))
        for name, a, b in SEG:
            us = [u for u in base if a <= d['box'][u] < b]
            rv = sum(d['box'][u] for u in us)
            row[name] = dict(n=len(us), payrate=r2(100 * len(us) / len(base)) if base else 0, arppu=r2(rv / len(us)) if us else 0,
                             arpu=r2(rv / len(base)) if base else 0)
        waist = [u for u in base if 0 < d['box'][u] < 400]
        row['waist'] = dict(n=len(waist), payrate=r2(100 * len(waist) / len(base)) if base else 0,
                            arpu=r2(sum(d['box'][u] for u in waist) / len(base)) if base else 0)
        t[tr] = row
    segr[lb] = t
out['seg_tier'] = segr

# ---------- 钱流向：全体付费玩家按玩法线 ARPU ----------
def mod_arpu(lb, users=None):
    d = D[lb]; us = users if users is not None else list(d['pay'])
    acc = {}
    for u in us:
        for g, v in d['ui'].get(u, {}).items():
            acc[g] = acc.get(g, 0) + v
    n = len(us) or 1
    return {g: r2(v / n) for g, v in sorted(acc.items(), key=lambda x: -x[1])}, len(us)
out['module_arpu_all'] = {lb: mod_arpu(lb)[0] for lb in ('hw', 'bf')}

# 同人对齐：两期都在各自服段付费的玩家
both = sorted(set(D['hw']['pay']) & set(D['bf']['pay']))
out['paired_n'] = len(both)
def paired(filter_fn, label):
    us = [u for u in both if filter_fn(u)]
    if not us:
        return dict(label=label, n=0)
    h = sum(D['hw']['box'][u] for u in us) / len(us); b = sum(D['bf']['box'][u] for u in us) / len(us)
    hg = sum(float(D['hw']['pay'][u]['game_rev']) for u in us) / len(us); bg = sum(float(D['bf']['pay'][u]['game_rev']) for u in us) / len(us)
    mh, _ = mod_arpu('hw', us); mb, _ = mod_arpu('bf', us)
    return dict(label=label, n=len(us), box_hw=r2(h), box_bf=r2(b), nonbox_hw=r2(hg - h), nonbox_bf=r2(bg - b),
                game_hw=r2(hg), game_bf=r2(bg), mod_hw=mh, mod_bf=mb,
                box_buy_rate_hw=r2(100 * sum(D['hw']['box'][u] > 0 for u in us) / len(us)),
                box_buy_rate_bf=r2(100 * sum(D['bf']['box'][u] > 0 for u in us) / len(us)))
out['paired'] = [
    paired(lambda u: 0 < D['hw']['box'][u] < 400, '万圣腰部（福箱$1–399）'),
    paired(lambda u: D['hw']['box'][u] >= 400, '万圣头部（福箱≥$400）'),
    paired(lambda u: D['hw']['box'][u] == 0 and TIER(D['hw']['prior'].get(u, 0)) in ('大R', '中R'), '万圣未买福箱的大R/中R（对照）'),
    paired(lambda u: True, '两期都付费的全部玩家'),
]
# ---------- 新老：万圣腰部/头部在黑五窗口去哪了；黑五腰部从哪来 ----------
xp = {r['user_id']: r for r in L('xp_hw_in_bf')}
xpb = {r['user_id']: r for r in L('xp_bf_in_hw')}
def fate(us, xpm, dst):
    c = dict(n=len(us), bought_box=0, paid_no_box=0, login_no_pay=0, no_login=0)
    for u in us:
        r = xpm.get(u)
        if r is None:
            c['no_login'] += 1; continue
        if float(r['box']) > 0: c['bought_box'] += 1
        elif float(r['rev']) > 0: c['paid_no_box'] += 1
        elif int(r['login_days']) > 0: c['login_no_pay'] += 1
        else: c['no_login'] += 1
    return c
hw_waist = [u for u, v in D['hw']['box'].items() if 0 < v < 400]
hw_head = [u for u, v in D['hw']['box'].items() if v >= 400]
bf_waist = [u for u, v in D['bf']['box'].items() if 0 < v < 400]
bf_head = [u for u, v in D['bf']['box'].items() if v >= 400]
out['fate_hw_in_bf'] = {'腰部': fate(hw_waist, xp, 'bf'), '头部': fate(hw_head, xp, 'bf'),
                         '全部付费玩家': fate(list(D['hw']['pay']), xp, 'bf')}
out['origin_bf_in_hw'] = {'腰部': fate(bf_waist, xpb, 'hw'), '头部': fate(bf_head, xpb, 'hw')}
# 万圣腰部里黑五「付费但没买福箱」的人，钱去了哪（黑五服段内）
pnb = [u for u in hw_waist if u in xp and float(xp[u]['box']) == 0 and float(xp[u]['rev']) > 0]
m, n = mod_arpu('bf', [u for u in pnb if u in D['bf']['pay']])
out['hw_waist_paid_no_box_bf_modules'] = dict(n=len(pnb), n_in_bf_servers=n, per_user=m,
                                              rev_total_any_server=r2(sum(float(xp[u]['rev']) for u in pnb)))
# 黑五仍买福箱的万圣腰部：同人花费变化
kept = [u for u in hw_waist if u in xp and float(xp[u]['box']) > 0]
out['hw_waist_kept'] = dict(n=len(kept), box_hw=r2(sum(D['hw']['box'][u] for u in kept)), box_bf=r2(sum(float(xp[u]['box']) for u in kept)))
# 腰部收入变化分解：留存买家 / 流失买家 / 新增买家
newb = [u for u in bf_waist if not (u in xpb and float(xpb[u]['box']) > 0)]
out['waist_flow'] = dict(hw_waist_rev=r2(sum(D['hw']['box'][u] for u in hw_waist)), bf_waist_rev=r2(sum(D['bf']['box'][u] for u in bf_waist)),
                         hw_waist_n=len(hw_waist), bf_waist_n=len(bf_waist),
                         bf_waist_also_bought_hw=len(bf_waist) - len(newb), bf_waist_new=len(newb),
                         bf_waist_new_rev=r2(sum(D['bf']['box'][u] for u in newb)))

# ---------- 腰部行为：开箱停在哪个阶段奖区间 ----------
def stage_bin(x):
    prev = 0
    for s in STAGES + [2500, 4000, 10 ** 9]:
        if x < s:
            return f'{prev}–{s - 1}' if s < 10 ** 9 else f'≥{prev}'
        prev = s
beh = {}
for lb in ('hw', 'bf'):
    d = D[lb]
    ws = [u for u, v in d['box'].items() if 0 < v < 400]
    cnt = {}
    for u in ws:
        k = stage_bin(d['opens'].get(u, 0)); cnt[k] = cnt.get(k, 0) + 1
    order = [stage_bin(x) for x in [0] + STAGES + [2500, 4000]]
    reach = {s: r2(100 * sum(d['opens'].get(u, 0) >= s for u in ws) / len(ws)) for s in (150, 500, 1000, 1500, 2400)}
    # 所有开箱者（含免费）到达各阶段的比例
    allop = list(d['opens'].values())
    reach_all = {s: sum(x >= s for x in allop) for s in (50, 500, 1000, 1500, 2400, 2500, 4000)}
    beh[lb] = dict(n=len(ws), dist=[dict(bin=k, n=cnt.get(k, 0)) for k in order], reach_pct=reach, reach_all=reach_all,
                   opens_median=r2(st.median([d['opens'].get(u, 0) for u in ws])),
                   usd_per_open=r2(sum(d['box'][u] for u in ws) / max(1, sum(d['opens'].get(u, 0) for u in ws))))
out['waist_behavior'] = beh

# ---------- 二、头部：去掉前3后分层 + 同人对齐 + 卡点 ----------
hd = {}
for lb in ('hw', 'bf'):
    d = D[lb]
    hs = sorted([u for u, v in d['box'].items() if v >= 400], key=lambda u: -d['box'][u])
    top3 = hs[:3]; rest = hs[3:]
    rows = []
    for name, a, b in HSEG:
        us = [u for u in rest if a <= d['box'][u] < b]
        rv = sum(d['box'][u] for u in us)
        rows.append(dict(seg=name, n=len(us), rev=r2(rv), arppu=r2(rv / len(us)) if us else 0, payrate=r2(100 * len(us) / d['payers']),
                         arpu=r2(rv / d['payers']), opens_median=r2(st.median([d['opens'].get(u, 0) for u in us])) if us else 0))
    rv = sum(d['box'][u] for u in rest)
    hd[lb] = dict(top3_rev=r2(sum(d['box'][u] for u in top3)), rest_n=len(rest), rest_rev=r2(rv), rest_arpu=r2(rv / d['payers']),
                  rest_arppu=r2(rv / len(rest)), layers=rows, top3=top3)
out['head'] = {k: {kk: vv for kk, vv in v.items() if kk != 'top3'} for k, v in hd.items()}
bodyB = GT['did_head_body']['body_bf'] / D['bf']['payers']; bodyH = GT['did_head_body']['body_hw'] / D['hw']['payers']
hB = hd['bf']['rest_rev'] / D['bf']['payers']; hH = hd['hw']['rest_rev'] / D['hw']['payers']
out['did_head_ex_top3'] = dict(head_ex3_chg=r2(100 * (hB / hH - 1)), body_chg=r2(100 * (bodyB / bodyH - 1)),
                               did_logpts=r2(100 * (math.log(hB / hH) - math.log(bodyB / bodyH))))
# 人数 × 人均 分解（去前3，每付费玩家口径）
nH, nB = hd['hw']['rest_n'] / D['hw']['payers'], hd['bf']['rest_n'] / D['bf']['payers']
aH, aB = hd['hw']['rest_arppu'], hd['bf']['rest_arppu']
tot = math.log(nB * aB / (nH * aH))
out['head_decomp'] = dict(total_logpts=r2(100 * tot), people_logpts=r2(100 * math.log(nB / nH)), per_person_logpts=r2(100 * math.log(aB / aH)),
                          n_per_1000_payers_hw=r2(1000 * nH), n_per_1000_payers_bf=r2(1000 * nB))
# 同人：万圣头部（去前3）在黑五
hw_rest = sorted([u for u, v in D['hw']['box'].items() if v >= 400], key=lambda u: -D['hw']['box'][u])[3:]
bf_rest = sorted([u for u, v in D['bf']['box'].items() if v >= 400], key=lambda u: -D['bf']['box'][u])[3:]
def bfbox(u): return float(xp[u]['box']) if u in xp else 0.0
def hwbox(u): return float(xpb[u]['box']) if u in xpb else 0.0
bf_top3 = set(sorted([u for u, v in D['bf']['box'].items() if v >= 400], key=lambda u: -D['bf']['box'][u])[:3])
bf_rest_set = set(bf_rest)
stay = [u for u in hw_rest if u in bf_rest_set]            # 两边都在「头部去前3」
to_top3 = [u for u in hw_rest if u in bf_top3]              # 万圣头部(去前3) → 黑五前3
drop = [u for u in hw_rest if bfbox(u) < 400]
other = [u for u in hw_rest if u not in bf_rest_set and u not in bf_top3 and bfbox(u) >= 400]  # 黑五≥$400 但不在黑五服段
newh = [u for u in bf_rest if hwbox(u) < 400]
out['head_paired'] = dict(
    hw_rest_n=len(hw_rest), stay_n=len(stay), stay_hw=r2(sum(D['hw']['box'][u] for u in stay)), stay_bf=r2(sum(bfbox(u) for u in stay)),
    drop_n=len(drop), drop_hw=r2(sum(D['hw']['box'][u] for u in drop)), drop_bf=r2(sum(bfbox(u) for u in drop)),
    drop_bf_paid=sum(1 for u in drop if u in xp and float(xp[u]['rev']) > 0), drop_bf_game=r2(sum(float(xp[u]['rev']) for u in drop if u in xp)),
    drop_hw_game=r2(sum(float(D['hw']['pay'][u]['game_rev']) for u in drop)),
    drop_no_login=sum(1 for u in drop if u not in xp or int(xp[u]['login_days']) == 0),
    new_n=len(newh), new_bf=r2(sum(D['bf']['box'][u] for u in newh)), new_hw_box=r2(sum(hwbox(u) for u in newh)),
    bf_rest_n=len(bf_rest), bf_rest_rev=r2(sum(D['bf']['box'][u] for u in bf_rest)),
    to_top3_n=len(to_top3), to_top3_hw=r2(sum(D['hw']['box'][u] for u in to_top3)), to_top3_bf=r2(sum(bfbox(u) for u in to_top3)),
    other_n=len(other), other_hw=r2(sum(D['hw']['box'][u] for u in other)), other_bf=r2(sum(bfbox(u) for u in other)))
out['head_paired']['drop_list'] = sorted([dict(hw_box=r2(D['hw']['box'][u]), bf_box=r2(bfbox(u)), hw_game=r2(float(D['hw']['pay'][u]['game_rev'])),
                                               bf_game=r2(float(xp[u]['rev'])) if u in xp else 0, hw_opens=int(D['hw']['opens'].get(u, 0)),
                                               bf_login_days=int(xp[u]['login_days']) if u in xp else 0) for u in drop], key=lambda x: -x['hw_box'])
# 卡点：刚过 4000 就停（4000–4499）、停在 2500–2999
stops = {}
for lb in ('hw', 'bf'):
    d = D[lb]; op = d['opens']
    def band(a, b):
        us = [u for u, x in op.items() if a <= x < b]
        return dict(n=len(us), buyers=sum(1 for u in us if d['box'].get(u, 0) > 0), box=r2(sum(d['box'].get(u, 0) for u in us)),
                    box_mean=r2(sum(d['box'].get(u, 0) for u in us) / len(us)) if us else 0)
    stops[lb] = {'2500–2999': band(2500, 3000), '3000–3999': band(3000, 4000), '4000–4499': band(4000, 4500),
                 '4500–6999': band(4500, 7000), '≥7000': band(7000, 10 ** 9)}
out['stops'] = stops
# 钥匙来源（change_type=1 按 reason）；buy_gift 在万圣含免费礼包（黑五拆成 buy_free_gift），付费/免费在万圣分不开
ki = {}
for lb in ('hw', 'bf'):
    rows = L(f'{lb}_key_income')
    ki[lb] = dict(rows=[dict(reason=r['reason_id'], users=int(r['users']), keys=int(float(r['keys']))) for r in rows],
                  non_buy_gift=int(sum(float(r['keys']) for r in rows if r['reason_id'] != 'buy_gift')))
out['key_income'] = ki
# 窗口内 W2/W3 模块（挖孔/老虎机/3735）收入核对
ui_bf = L('bf_user_iap')
def s(ids): S = {str(i) for i in ids}; return r2(sum(float(r['rev']) for r in ui_bf if str(r['iap_id']) in S))
out['bf_w23_in_window'] = {'3735黑五特惠': s(range(3735001, 3735010)), '挖孔(深渊探宝)': s(list(range(13701, 13706)) + list(range(208501, 208534)) + [208561, 208562]),
                           '星璃老虎机': s(list(range(3791101, 3791126)) + [3791201, 3791202]), '双倍券礼包': s(range(3740001, 3740020))}
GT['v2'] = out
(R / 'ground_truth.json').write_text(json.dumps(GT, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for k, v in out.items():
        print('=====', k); print(json.dumps(v, ensure_ascii=False)[:3500])
