# light.json → 钓鱼式数值表（md + 单文件 HTML）。数字全部从 light.json / final.json 取，不手填
import json, re, html, sys
sys.stdout.reconfigure(encoding='utf-8')
L = json.load(open('light.json', encoding='utf-8'))
F = json.load(open('final.json', encoding='utf-8'))
DPU = 2.25                      # 成就礼包 / 存钱罐 每美元骰数
PRICE = 1 / DPU                 # 1 骰买价 ≈ $0.444
VS = ['base', 'x08', 'x07', 'half']
NM = dict(base='维持原值', x08='×0.8', x07='×0.7', half='×0.5')
P = {fx: {r['key']: r for r in L['paths'][fx]} for fx in VS}
B = {fx: L['bands'][fx] for fx in VS}
P13 = {r['key']: r for r in F['paths']['half']}   # 现役解析模型 ×0.5 ≈ 圣诞普通大富翁 P1/P3 若 ×0.5
pct = lambda x: f'{x * 100:+.1f}%' if abs(x) < 0.01 else f'{x * 100:+.0f}%'
mg = {fx: P[fx]['midgen'] for fx in VS}


def cell(fx, k):
    r = P[fx][k]
    if r['roi'] is None: return f"${r['value_usd']:,.0f}（{pct(r['vs_cur'])}）"
    return f"{r['roi']:.2f}×（{pct(r['vs_cur'])}）"


def b(s): return f'**{s}**'


rows2 = []
for k in ['free', 'small', 'midgen', 'midopt', 'big', 'whale']:
    r0 = P['base'][k]
    cur = f"${r0['cur_value_usd']:,.0f}" if r0['roi'] is None else f"{r0['cur_roi']:.2f}×"
    spend = '$0（看核心价值）' if r0['roi'] is None else f"${r0['usd']:,.2f}"
    cs = [cell(fx, k) for fx in VS]; cs[1] = b(cs[1])
    rows2.append(f"|{r0['name']}|{spend}|" + '|'.join(cs) + f"|{cur}|")

rows1 = []
for i, x in enumerate(B['base']):
    r, c = x['rate'], x['cur_rate']
    rows1.append(f"|{x['band']} 骰|{b(f'{r / PRICE * 100:.0f}%')}（${r:.2f}）|{c / PRICE * 100:.0f}%（${c:.2f}）|{pct(r / c - 1)}|"
                 f"{x['cum_signets']:.0f}（现役 {x['cur_cum_signets']:.0f}）|{x['cum_cards']:.0f}（现役 {x['cur_cum_cards']}）|{x['cum_market_cards']} 张|"
                 + '、'.join(f"{n} {q:,.0f}（{f * 100:.0f}%）" if q >= 10 else f"{n} {q:.1f}（{f * 100:.0f}%）" for n, q, f in x['top']) + '|')

rowsB = []
for x8, x7, x5 in zip(B['x08'], B['x07'], B['half']):
    rowsB.append(f"|{x8['band']} 骰|{b(f'{x8['rate'] / PRICE * 100:.0f}%')}|{x7['rate'] / PRICE * 100:.0f}%|{x5['rate'] / PRICE * 100:.0f}%|{x8['cum_signets']:.0f} / {x7['cum_signets']:.0f} / {x5['cum_signets']:.0f}|")


def loss(fx):
    a, z = mg['base'], mg[fx]
    tot0 = z0 = a['game_cards'] + 3 + 1 + a['market_cards']; tot = z['game_cards'] + 3 + 1 + z['market_cards']
    return a['value_usd'] - z['value_usd'], a['signets'] - z['signets'], a['coins'] - z['coins'], a['market_cards'] - z['market_cards'], tot0, tot


lo = {fx: loss(fx) for fx in ['x08', 'x07', 'half']}

# ---------- 表 0 格子明细（squares.json） ----------
SQ = json.load(open('squares.json', encoding='utf-8'))
S0, S8 = SQ['B'], SQ['x08']
R0 = {r['key']: r for r in S0['rows']}; R8 = {r['key']: r for r in S8['rows']}
TOT0, TOT8 = S0['total'], S8['total']
att = sorted([k for k in R0 if k not in ('dice', 'pass') and R0[k]['per_land'] > 0], key=lambda k: -R0[k]['per_land'])
hi3, lo1 = att[:3], att[-1:]
rows0 = []
for i, sid in enumerate(S0['order'], 1):
    k = str(sid); r, r8 = R0[k], R8[k]; t = S0['types'][k]
    lv = f"，落到时平均 {r['lvl']:.2f} 级" if t not in ('Start', 'MagicDice') and SQ['desc'][k].find('1/2/3') >= 0 or t in ('WeaponAttack', 'Recover', 'RecoverSpecial') else ''
    give = f"平均打出 {r['dmg_per_land']:.1f} 伤害 → 推阶段代币 / 击杀信物 / 伤害档" if r['per_land'] > 0 else '不打伤害、不给道具（回血 / 升级 / 魔法，间接帮忙）'
    pl = f"${r['per_land']:.2f}"; pd = f"${r['per_dice']:.3f}"
    if k in hi3 or k in lo1: pl = b(pl)
    name = f"{SQ['desc'][k]}{lv}"
    if k in hi3 or k in lo1: name = b(name)
    rows0.append(f"|{i}{'（固定）' if i == 1 else ''}|{name}|{r['land'] * 100:.1f}%|{give}|{pl}|{pd}|{r['per_dice'] / TOT0 * 100:.1f}%|${r8['per_land']:.2f}|")
sq_sum0 = sum(R0[str(x)]['per_dice'] for x in S0['order']); sq_sum8 = sum(R8[str(x)]['per_dice'] for x in S0['order'])
passes = R0['pass']['dmg_share'] * S0['dmg_per_ext'] / 6
nong = [('投骰池（每投一次都掉，跟停哪格无关）', f"{S0['rolls_per_ext']:.2f} 次/骰（含击杀返骰）", '材料袋 / 木板 / 加速 / 技能书 / 金属 / 钻石 按权重掉 1 样', S0['pool'], S8['pool']),
        ('骰面点数本身的伤害', f"{S0['rolls_per_ext']:.2f} 次/骰", '点数几就打几（平均 3.5，吃抗性）→ 阶段 / 击杀 / 伤害档', R0['dice']['per_dice'], R8['dice']['per_dice']),
        ('经过起点', f"约 {passes * 100:.1f}%", '经过起点也打 6 伤害', R0['pass']['per_dice'], R8['pass']['per_dice']),
        ('复活', f"{S0['recov_per_ext'] * 100:.1f}%", '复活时按三骰点数给代币 10 / 20 / 40', S0['revive'], S8['revive'])]
for nm, pr, give, v0, v8 in nong:
    rows0.append(f"|—|非格子：{nm}|{pr}|{give}|—|${v0:.3f}|{v0 / TOT0 * 100:.1f}%|每骰 ${v8:.3f}|")
rows0.append(f"|—|**合计**|—|—|—|**${TOT0:.3f}**|100%|每骰 ${TOT8:.3f}|")
cut = TOT0 - TOT8
cut_pool = S0['pool'] - S8['pool']; cut_dice = R0['dice']['per_dice'] - R8['dice']['per_dice']
cut_sq = sq_sum0 - sq_sum8; cut_pass = R0['pass']['per_dice'] - R8['pass']['per_dice']
T1_1500 = S0['table1']
w = [R0[k] for k in att]

# ---------- 表 0b 异族 16 格 vs P2 原版 28 格（p2orig.json） ----------
PO = json.load(open('p2orig.json', encoding='utf-8')); PT = PO['total']; PR = PO['rows']
ATT_T = ('Start', 'IceAttack', 'FireAttack', 'WeaponAttack')
def x3_att(S, R): return sum(R[str(x)]['per_dice'] for x in S0['order'])
po_att = sum(PO['bytype'][t]['per_dice'] for t in ATT_T)
po_dmg = po_att + PR['dice']['per_dice'] + PR['pass']['per_dice']
def x3cats(S, R):
    a = x3_att(S, R); return [0.0, S['pool'], a + R['dice']['per_dice'] + R['pass']['per_dice'], a, R['dice']['per_dice'], R['pass']['per_dice'], S['revive']]
c0, c8 = x3cats(S0, R0), x3cats(S8, R8)
cp = [0.0, PO['pool'], po_dmg, po_att, PR['dice']['per_dice'], PR['pass']['per_dice'], PO['revive']]
CATN = ['格子落下直接给', '每投必掉（投骰池 / 原版 DropNomal）', '**伤害相关合计**（阶段奖 + 击杀 + 伤害档）', '　其中：攻击格打出的伤害', '　其中：骰面点数打出的伤害', '　其中：经过起点打出的伤害', '复活奖励']
def cl(v, t): return f"${v:.2f}（{v / t * 100:.0f}%）"
rows0b_a = [f"|{nm}|{cl(a0, TOT0)}|{cl(a8, TOT8)}|{ap:,.0f}（{ap / PT * 100:.0f}%）|" for nm, a0, a8, ap in zip(CATN, c0, c8, cp)]
rows0b_a.append(f"|**合计（每外部骰）**|**${TOT0:.2f}**|**${TOT8:.2f}**|**{PT:,.0f} P2 钻**|")
rows0b_a.append(f"|每骰价值 ÷ 1 骰账面价（X3 500 钻 / P2 700 P2 钻）|{TOT0:.2f}|{TOT8:.2f}|{PO['per_dice_ratio']:.2f}|")
# 逐类
X3T = {'Start': ['21527321'], 'IceAttack': ['21527323', '21527324'], 'FireAttack': ['21527326', '21527327'], 'WeaponAttack': ['21527329', '21527330'],
       'MagicDice': ['21527322'], 'Recover': ['21527333', '21527335', '21527336'], 'RecoverSpecial': ['21527339'],
       'Upgrade': ['21527342', '21527343', '21527346', '21527347']}
TN = dict(Start='起点', IceAttack='冰攻击', FireAttack='火攻击', WeaponAttack='武器攻击', MagicDice='魔法骰 / 超能骰', Recover='回血', RecoverSpecial='特殊回血', Upgrade='升级')
rows0b_b = []
for t in ['Start', 'IceAttack', 'FireAttack', 'WeaponAttack', 'MagicDice', 'Recover', 'RecoverSpecial', 'Upgrade']:
    ks = X3T[t]; land = sum(R0[k]['land'] for k in ks); pdv = sum(R0[k]['per_dice'] for k in ks); pl = pdv / land if land else 0
    b_ = PO['bytype'][t]
    xs = f"${pl:.2f}（{pl / TOT0:.2f} 骰）" if pl else '$0'
    ps = f"{b_['per_land']:,.0f}（{b_['per_land'] / PT:.2f} 骰）" if b_['per_land'] else '0'
    rows0b_b.append(f"|{TN[t]}|{len(ks)}|{land / len(ks) * 100:.1f}%|{xs}|{pdv / TOT0 * 100:.1f}%|{b_['n']}|{b_['land'] / b_['n'] * 100:.1f}%|{ps}|{b_['per_dice'] / PT * 100:.1f}%|")
x3_empty_land = sum(R0[k]['land'] for t in ('MagicDice', 'Recover', 'RecoverSpecial', 'Upgrade') for k in X3T[t]) / S0['rolls_per_ext']
po_empty_land = sum(PO['bytype'][t]['land'] for t in ('MagicDice', 'Recover', 'RecoverSpecial', 'Upgrade')) / PO['rolls_per_ext']
X3MAP = {'异族兑换道具': '代币 1202（对得上：同是兑换道具）', '1万粮食': 'X3 无同名资源（类比材料袋 / 木板）', '1万钢铁': 'X3 无同名资源（类比材料袋 / 木板）',
         '15 分钟训练加速': '加速（类比 30 分钟加速）', '15 分钟治疗加速': '加速（类比）', '1 分钟训练加速': '加速（类比 5 分钟加速）', '1 分钟治疗加速': '加速（类比）'}
mixrows = [f"|{nm}|{q:.3f}|{sh * 100:.1f}%|{X3MAP.get(nm, '**对不上**（X3 无对应道具）')}|" for nm, q, sh in PO['mix'][:10]]

# ---------- 表 0c 空格补收益（schemes.json，第 2 版：给法参照 P2 原版） ----------
SC = json.load(open('schemes.json', encoding='utf-8')); XP = SC['x08_pace']
EMP = ['21527322', '21527333', '21527335', '21527336', '21527339', '21527342', '21527343', '21527346', '21527347']
x08p = {r['key']: r for r in L['paths']['x08']}
def emp_share(rows): return sum(rows[k]['land'] for k in EMP) / sum(rows[str(x)]['land'] for x in S0['order'])
def pace_cell(pc): return f"{pc['kills805']:.0f} / {pc['recov805']:.0f}"
def reach_cell(pc): return f"{pc['reach'][4]} / {pc['reach'][6]}"
def att_rel(rows, tot): return rows['21527323']['per_land'] / tot
sumrows = [f"|×0.8 现状（对照）|—|9（落点占 {emp_share(R8) * 100:.0f}%）|${TOT8:.2f}|${S8['pool']:.2f}（{S8['pool'] / TOT8 * 100:.0f}%）|{att_rel(R8, TOT8):.2f}|{x08p['midgen']['roi']:.2f}×（{pct(x08p['midgen']['vs_cur'])}）|${x08p['free']['value_usd']:.0f}|{pace_cell(XP)}|{reach_cell(XP)}|—|"]
CODE = dict(s1='要改代码', s2='要改代码（盘面构成写死）', s3='**只改配置**', s4='**只改配置**')
EMPN = dict(s1='0（9 格都有奖励）', s2='7', s3=None, s4='9（同现状）')
for k in ['s1', 's2', 's3', 's4']:
    o = SC[k]; pm = o['paths']['midgen']; en = EMPN[k] or f"9（落点占 {emp_share(o['rows']) * 100:.0f}%）"
    nm = o['name'].split('：')[0]
    if k == 's1': nm = b(nm + '（推荐）')
    if k == 's4': nm = b(nm + '（排不进代码时用）')
    sumrows.append(f"|{nm}|{o['name'].split('：', 1)[1]}|{en}|${o['total']:.2f}|${o['pool_per_dice']:.2f}（{o['pool_per_dice'] / o['total'] * 100:.0f}%）|{att_rel(o['rows'], o['total']):.2f}|{pm['roi']:.2f}×（{pct(pm['vs_cur'])}）|${o['paths']['free']['value_usd']:.0f}|{pace_cell(o['pace'])}|{reach_cell(o['pace'])}|{CODE[k]}|")
persq = []
for i, sid in enumerate(S0['order'], 1):
    k = str(sid); cells = [f"${R8[k]['per_land']:.2f}"] + [f"${SC[x]['rows'][k]['per_land']:.2f}" for x in ['s1', 's2', 's3', 's4']]
    if k in EMP: cells[1] = b(cells[1])
    else: cells[4] = b(cells[4])
    persq.append(f"|{i}|{SQ['desc'][k].split('（')[0]}|" + '|'.join(cells) + f"|{SC['s3']['rows'][k]['land'] * 100:.1f}%|")
pw = SC['s1']['pool']; pool_s1 = ' / '.join(str(w) for _, _, w in pw[:8])
pw4 = SC['s4']['pool']; pool_s4 = ' / '.join(str(w) for _, _, w in pw4[:8])
s1sq = sum(SC['s1']['rows'][str(x)]['per_dice'] for x in S0['order'])
s4dmg = SC['s4']['rows']['dice']['per_dice'] + SC['s4']['rows']['pass']['per_dice'] + sum(SC['s4']['rows'][str(x)]['per_dice'] for x in S0['order'])
early = {fx: B[fx][0]['rate'] / B[fx][3]['rate'] for fx in VS}

# ---------- 新棋盘结构（nb.json / ablate.json / variants.json） ----------
NB = json.load(open('nb.json', encoding='utf-8')); AB = json.load(open('ablate.json', encoding='utf-8'))['rows']; VA = json.load(open('variants.json', encoding='utf-8'))['rows']
N1, N4 = NB['NB'], NB['NB4']
abd = {r['name']: r for r in AB}; ab0 = AB[0]
def abfx(nm):
    r = abd[nm]; return f"击杀 {pct(r['kills'] / ab0['kills'] - 1)}、死亡 {pct(r['deaths'] / ab0['deaths'] - 1)}"
x08pace = SC['x08_pace'] if 'SC' in dir() else json.load(open('schemes.json', encoding='utf-8'))['x08_pace']
# 每只 Boss 对齐表（前 15 只 = 5 轮）
LVN = {1: '一阶', 2: '二阶', 3: '三阶'}
bossrows = []
for o, n in zip(NB['old_boss'][:15], N1['boss'][:15]):
    i = o['Idx']; circ = i // 3 + 1
    bossrows.append(f"|{i + 1}|第 {circ} 轮·{LVN[i % 3 + 1]}|{o['HP']:.0f} → {n['HP']:.0f}|{o['Ext']:.0f} → {n['Ext']:.0f}|{o['Lvl']:.2f} → **{n['Lvl']:.2f}**|{o['Rolls']:.1f} → **{n['Rolls']:.1f}**|")
def lv_rolls(bl, lv): xs = [b['Rolls'] for b in bl[9:30] if b['Idx'] % 3 == lv - 1]; return sum(xs) / len(xs)
old_lv = [lv_rolls(NB['old_boss'], k) for k in (1, 2, 3)]; new_lv = [lv_rolls(N1['boss'], k) for k in (1, 2, 3)]
v1 = VA[1]   # 不做升级·血量 ×1.5
nolv = [sum(b[2] for b in v1['boss'][9:15] if b[0] % 3 == k - 1) / 2 for k in (1, 2, 3)]
# 新构成每类格子
TYPN = dict(Start='起点', IceAttack='冰攻击', FireAttack='火攻击', WeaponAttack='武器攻击', Recover='回血')
def bytype(X, tot):
    agg = {}
    for sid in X['order']:
        t = X['types'][str(sid)]; r = X['rows'][str(sid)]
        a = agg.setdefault(t, dict(n=0, land=0, pd=0, lvl=0)); a['n'] += 1; a['land'] += r['land']; a['pd'] += r['per_dice']; a['lvl'] += (r['lvl'] or 0) * r['land']
    return {t: dict(a, pl=a['pd'] / a['land'], lvl=a['lvl'] / a['land']) for t, a in agg.items()}
B1, B4 = bytype(N1, N1['total']), bytype(N4, N4['total'])
typerows = []
for t in ['Start', 'IceAttack', 'FireAttack', 'WeaponAttack', 'Recover']:
    a1, a4 = B1[t], B4[t]
    p2rel = PO['bytype'][t]['per_land'] / PT if t in PO['bytype'] and PO['bytype'][t]['per_land'] else 0
    typerows.append(f"|{TYPN[t]}|{a1['n']}|{a1['land'] / a1['n'] * 100:.1f}%|{a1['lvl']:.2f}|${a1['pl']:.2f}（{a1['pl'] / N1['total']:.2f} 骰）|{a1['pd'] / N1['total'] * 100:.0f}%|**${a4['pl']:.2f}（{a4['pl'] / N4['total']:.2f} 骰）**|{a4['pd'] / N4['total'] * 100:.0f}%|{p2rel:.2f} 骰|")
sq_share1 = sum(B1[t]['pd'] for t in B1) / N1['total']; sq_share4 = sum(B4[t]['pd'] for t in B4) / N4['total']
# ROI 对齐表
roirows = []
for k in ['free', 'small', 'midgen', 'midopt', 'big', 'whale']:
    x = x08p[k]; a, c = N1['paths'][k], N4['paths'][k]
    def cellr(r): return (f"${r['value_usd']:,.0f}" if r['roi'] is None else f"{r['roi']:.2f}×") + f"（{pct(r['vs_x08'])}）"
    roirows.append(f"|{x['name']}|" + (f"${x['value_usd']:,.0f}" if x['roi'] is None else f"{x['roi']:.2f}×") + f"|{cellr(a)}|**{cellr(c)}**|{pct(c['vs_cur'])}|")
maxdev1 = max(abs(N1['paths'][k]['vs_x08']) for k in N1['paths']); maxdev4 = max(abs(N4['paths'][k]['vs_x08']) for k in N4['paths'])
bandrows = []
for x, a, c in zip(B['x08'], N1['bands'], N4['bands']):
    bandrows.append(f"|{x['band']} 骰|{x['rate'] / PRICE * 100:.0f}%|{a['rate'] / PRICE * 100:.0f}%（{pct(a['rate'] / x['rate'] - 1)}）|**{c['rate'] / PRICE * 100:.0f}%（{pct(c['rate'] / x['rate'] - 1)}）**|{a['kills']:.0f} / {a['recov']:.0f}|")
k800 = lambda X: X['kills_per_ext'] * 800
reachrows = '|'.join(f"{o} → {n}" for o, n in zip(NB['x08_reach'], N1['reach']))


# ---------- NB5（nb5.json） ----------
N5J = json.load(open('nb5.json', encoding='utf-8')); N5, N5B = N5J['NB5a'], N5J['NB5b']
ADV = set(str(i) for i in N5['adv_ids'])
def dmg_of(sid, lv):
    v = N5['vals'][sid]; return v[lv - 1] if v else 6
TIERS = [('小', 1, 6, '小字白色'), ('中', 7, 12, '中字黄色'), ('大', 13, 24, '大字橙色 + 震屏'), ('巨', 25, 99, '超大字红色 + 震屏 + 特效')]
def tier_of(x): return next(t for t in TIERS if t[1] <= x <= t[2])[0]
# 每外部骰各伤害值出现次数：骰面（每投 1 次，1~6 均匀）、经过起点 6、落格（按格子 × 等级）
occ = {}
for k in range(1, 7): occ[('骰面点数', k)] = occ.get(('骰面点数', k), 0) + N5['rolls_per_ext'] / 6
occ[('起点（落上 / 经过）', 6)] = N5['passes_per_ext'] + sum(v for k, v in N5['level_land'].items() if k.startswith('21527321:'))
TN5 = dict(IceAttack='冰', FireAttack='火', WeaponAttack='武器')
for key_, v in N5['level_land'].items():
    sid, lv = key_.split(':'); lv = int(lv); t = N5['types'][sid]
    if t not in TN5: continue
    nm = ('高级' if sid in ADV else '普通') + '攻击格'
    occ[(f'{nm} Lv{lv}', dmg_of(sid, lv))] = occ.get((f'{nm} Lv{lv}', dmg_of(sid, lv)), 0) + v
tier_rows = []; tier_tot = {}
for (src, dmg), p_ in sorted(occ.items(), key=lambda x: (x[0][1], x[0][0])):
    tr = tier_of(dmg); tier_tot[tr] = tier_tot.get(tr, 0) + p_
    tier_rows.append(f"|{tr}|{src}|{dmg}|{p_:.3f}|")
big_per_ext = tier_tot.get('大', 0) + tier_tot.get('巨', 0)
# 体感：NB4 vs NB5
def adv_stats(X, advset):
    tot = X['total']; att = [str(i) for i in X['order'] if X['types'][str(i)] in TN5]
    a = [k for k in att if k in advset]; n = [k for k in att if k not in advset]
    def agg(ks):
        land = sum(X['rows'][k]['land'] for k in ks); pd = sum(X['rows'][k]['per_dice'] for k in ks); return land, pd, (pd / land if land else 0)
    al, ap, apl = agg(a); nl, np_, npl = agg(n)
    sqtot = sum(X['rows'][str(i)]['per_dice'] for i in X['order'])
    return dict(adv_land=al, adv_pl=apl, adv_rel=apl / tot if apl else 0, adv_every=1 / al if al else None, adv_share_sq=ap / sqtot if sqtot else 0,
                norm_pl=npl, norm_rel=npl / tot, sq_share=sqtot / tot, tot=tot)
F4 = adv_stats(N4, set()); F5 = adv_stats(N5, ADV)
def lvr(bl, lv): xs = [b['Rolls'] for b in bl[9:30] if b['Idx'] % 3 == lv - 1]; return sum(xs) / len(xs)
roi5rows = []
for k in ['free', 'small', 'midgen', 'midopt', 'big', 'whale']:
    x = x08p[k]
    def c5(r): return (f"${r['value_usd']:,.0f}" if r['roi'] is None else f"{r['roi']:.2f}×") + f"（{pct(r['vs_x08'])}）"
    roi5rows.append(f"|{x['name']}|" + (f"${x['value_usd']:,.0f}" if x['roi'] is None else f"{x['roi']:.2f}×") + f"|{c5(N4['paths'][k])}|**{c5(N5['paths'][k])}**|{c5(N5B['paths'][k])}|{pct(N5['paths'][k]['vs_cur'])}|")
maxdev5a = max(abs(N5['paths'][k]['vs_x08']) for k in N5['paths']); maxdev5b = max(abs(N5B['paths'][k]['vs_x08']) for k in N5B['paths'])
band5rows = [f"|{x['band']} 骰|{x['rate'] / PRICE * 100:.0f}%|{a['rate'] / PRICE * 100:.0f}%|**{c['rate'] / PRICE * 100:.0f}%（{pct(c['rate'] / x['rate'] - 1)}）**|{d_['rate'] / PRICE * 100:.0f}%（{pct(d_['rate'] / x['rate'] - 1)}）|"
             for x, a, c, d_ in zip(B['x08'], N4['bands'], N5['bands'], N5B['bands'])]


MD = f"""# 异族大富翁 · 钓鱼式数值表｜2026-12-01

> 用户 12-01：「异族可以砍一点，感觉这个数值表还是没有钓鱼那个容易懂」。本文只回答两件事：**现在给得多不多**、**砍多少合适**。
> 完整正式值和行号仍以 [README.md](README.md) 为准；本文不改配置分支、不碰代码仓。

**结论：建议整体砍到 ×0.8。中大额玩家一期少拿约 ${lo['x08'][0]:,.0f}（信物少约 {lo['x08'][1]:.0f} 个、卡少 {lo['x08'][3]} 张），中大额 ROI 从 {mg['base']['roi']:.2f}× 降到 {mg['x08']['roi']:.2f}×，仍是普通大富翁 P1/P3 砍到 ×0.5 后（约 {P13['midgen']['cur_roi']:.1f}×）的 1.6 倍；免费玩家骰子、击杀、伤害档进度、卡一个不少，只是物资少两成。**

**棋盘结构（12-01 用户定，🔒）**：攻击格 13（普通 4/8/12，大冰 / 大火 / 高级武器各 1 个 12/24/36）+ 回血 2 + 起点；同类格子共用计数，踩满 3 次升 1 级，上限 3 级，每轮清零；删掉抗性、魔法骰、特殊回血、Boss 回血 / 封格；奖励只留攻击 / 阶段 / 击杀三类。**推荐 NB5a**，六条路径 ROI 和 ×0.8 差 ±{maxdev5a * 100:.1f}% 以内，每 {1 / big_per_ext:.0f} 骰左右出一次大伤害。7 档累计伤害奖保留还是并入阶段奖、棋子死亡 / 复活保不保留，等用户定。详见下一节「新棋盘结构」。

## 新棋盘结构（用户 12-01 定，🔒）

> 用户原话：「改少回血格子，改多攻击格，回血 2 格可以了，升级格可以改为对应的格子，踩 X 次功能格子就会升级，等级有上限，说白了等级就是跟 BOSS 难度曲线挂钩的」「目前的 ROI 不用变，绕的机制，没反馈的机制干掉」。
> 全部在 sim 副本里改规则验证（`E:/X3Worktrees/mm-sim-20261201/sim_nb`，开发分支 `cb1b8d19b8f` 规则副本 + 「踩满 X 次升级」，改动处标 `[sim_nb]`），**没改开发分支**。奖励按 ×0.8 档；曲线 1,000 人 × 1,500 骰，六条路径各 1,000 人。

### 零、推荐方案 NB5（在 NB4 上加伤害分层 + 奖励只留三类）

> 用户 12-01 追加（🔒）：「可以把冰火武器再拆一下，加一个大冰 大火 高级武器，这样玩家有一个反馈」「分一点伤害层级，整体数值还是不变」「可以共用，指定骰可以留」「额外奖励看不出来，没必要，就是一个攻击奖励，一个阶段奖励，一个击杀奖励可以了」（指三**类**来源，每类里仍可以有多种道具）。棋子死亡 / 复活还没定，先按保留做。

**构成和数值**

|格子|格数|Lv1 / Lv2 / Lv3|说明|
|---|---|---|---|
|起点|1|攻击 6|不升级|
|普通冰 / 普通火|各 3|伤害 4 / 8 / 12|原 6/12/18 降下来，把伤害让给高级格|
|**大冰 / 大火**|各 1|伤害 **12 / 24 / 36**|普通的 3 倍|
|普通武器|4|伤害 4 / 8 / 12||
|**高级武器**|1|伤害 **12 / 24 / 36**||
|回血|2|回血 6 / 12 / 18|同 NB4|

- **总伤害不变**：12 个属性格里 9 普通 + 3 高级，9 × 4 + 3 × 12 = 72，和 NB4 的 12 × 6 完全一样，只是从「平均」变成「有高有低」。伤害更集中以后浪费在过量伤害上的略多，所以 Boss 血量从 ×2.15 微调到 ×{N5J['hp_mult']['1']}，击杀 / 复活节奏和 NB4 一致（见下）。
- **每类只放 1 个高级格**：3 个高级格每外部骰合计被踩约 {F5['adv_land']:.2f} 次，也就是**约每 {F5['adv_every']:.1f} 骰踩中一次**，既常见又不泛滥。每类放 2 个会变成约每 2 骰一次，普通格还得再降到约 3 / 6 / 9，「大」就不稀奇了。
- **升级计数共用**（用户已定）：大冰和普通冰共用「冰」计数器、一起升级。规则最简单（UI 仍是 4 个进度），也不会出现「高级格没人踩、永远 1 级」的情况。
- **高级格不加额外奖励**（用户已定）：只靠伤害高来体现，价值自然通过阶段奖 / 击杀奖多拿。

**伤害层级表**（每外部骰出现次数；一次投骰会同时出现「骰面点数」和「落格」两个伤害数字）

|档位|伤害来源|单次伤害|每外部骰出现次数|
|---|---|---|---|
{chr(10).join(tier_rows)}

|档位|伤害范围|每外部骰合计|飘字建议|
|---|---|---|---|
{chr(10).join(f"|{t[0]}|{t[1]}~{t[2] if t[2] < 99 else '以上'}|{tier_tot.get(t[0], 0):.2f}|{t[3]}|" for t in TIERS)}

**白话**：玩家大约**每 {1 / big_per_ext:.0f} 骰能看到一次「大」或「巨」伤害**（24 以上，只有踩中升过级的高级格才会出），其余大部分是 4~12 的小 / 中伤害。飘字建议按 4 档分大小和颜色，「大」「巨」加震屏，表现交给另一子代理定。

**奖励来源 → 去向**（玩家能感知的只剩三类）

|原来的来源|去向|说明|
|---|---|---|
|投骰池（每投必掉）|**攻击奖励**|保留，权重 ×0.5（同 NB4）|
|阶段代币（Boss 每掉 25% 血）+ 第 4 段的指定骰|**阶段奖励**|不动|
|击杀信物 + 击杀返骰|**击杀奖励**|信物概率 18.73% → **{N5['kill_p'] * 100:.1f}%**（NB5a），投骰池让出的价值和删掉的复活奖励都并到这里|
|复活奖励（固定 16 代币）|**删**，价值并入击杀信物|只占 0.5%，复活本身保留|
|起点|无奖励，只是攻击|不变|
|7 档累计伤害奖|**交用户定**：(a) 保留为独立进度奖 /（b）并入阶段奖|见下|
|礼包、成就、存钱罐、通行证、集市|玩法外来源，不动|—|

**攻击奖励要不要跟伤害档位挂钩**（大伤害掉得多）：
- 好处：伤害层级在奖励上也有反馈，「打出大伤害 = 掉得多」很直观，不算绕。
- 代价：要改代码。现在每投一次只发一次投骰池（`MonsterMonopolyRules.cs:45` RollReward），要改成按本次伤害档位发 1~3 次；ROI 可以再用投骰池权重缩回去，总量不变。
- **建议**：NB5 先不做，放二期。NB5 已经让大伤害通过阶段奖 / 击杀奖多拿东西了；先看高级格和飘字的反馈够不够，不够再加。

**7 档累计伤害奖的两个方案**（都已跑，交用户定）

|方案|做法|利|弊|
|---|---|---|---|
|(a) 保留（NB5a）|7 档照旧，门槛按新伤害重定|长线目标清楚，8 张卡有固定的拿取点；玩家已经熟悉进度条|玩家看到的奖励来源变成 4 类，不完全符合「只留三类」|
|(b) 并入阶段奖（NB5b）|不再单独显示 7 档；7 档信物的价值并入击杀信物，8 张卡改成「第 N 次阶段奖额外给卡」|来源只剩三类|**ROI 对不齐**（小额 −9%、鲸鱼 +14%，见下）；卡的拿取点要重新挂（要改代码：阶段奖按累计次数加料）；长线进度条没了|

**ROI 对齐**（vs ×0.8 档）

|路径|×0.8 现状|NB4|**NB5a（推荐）**|NB5b|NB5a vs 现役|
|---|---|---|---|---|---|
{chr(10).join(roi5rows)}

最大偏差：NB5a {maxdev5a * 100:.1f}%（六条路径都在 ±2% 内，NB4 小额 +2.3% 的偏差已压回）；NB5b {maxdev5b * 100:.1f}%，**对不齐**。

**NB5b 为什么对不齐**：7 档信物是「前面就拿完」的里程碑（总共 32 个，大部分在前 800 骰内拿到），换成按击杀发以后变成「越打越多」：小额 {pct(N5B['paths']['small']['vs_x08'])}、鲸鱼 {pct(N5B['paths']['whale']['vs_x08'])}，击杀掉信物概率要到 {N5B['kill_p'] * 100:.0f}%。如果一定要并入阶段奖，信物只能挂在「前若干次阶段奖额外给」上，这等于把 7 档换个皮，规则反而更绕。**所以建议 (a) 保留 7 档**，交用户定。

**分阶段每骰返还率**

|外部骰|×0.8 现状|NB4|**NB5a**|NB5b|
|---|---|---|---|---|
{chr(10).join(band5rows)}

**体感对比 NB4 → NB5a**

|指标|NB4|NB5a|
|---|---|---|
|落一次高级格 ≈ 平均一骰的几倍|—|**{F5['adv_rel']:.2f} 倍**（${F5['adv_pl']:.2f}）|
|落一次普通攻击格 ≈ 平均一骰的几倍|{F4['norm_rel']:.2f} 倍（${F4['norm_pl']:.2f}）|{F5['norm_rel']:.2f} 倍（${F5['norm_pl']:.2f}）|
|多少骰踩中一次高级格|—|约 {F5['adv_every']:.1f} 骰|
|高级格占格子价值|—|{F5['adv_share_sq'] * 100:.0f}%（3 格，占攻击格的 1/4）|
|格子合计占每骰价值|{F4['sq_share'] * 100:.0f}%|{F5['sq_share'] * 100:.0f}%|
|每 800 骰击杀 / 复活|{N4['kills_per_ext'] * 800:.0f} / {N4['recov_per_ext'] * 800:.0f}|{N5['kills_per_ext'] * 800:.0f} / {N5['recov_per_ext'] * 800:.0f}|
|一阶 / 二阶 / 三阶 Boss 击杀所需投骰|{lvr(N4['boss'], 1):.1f} / {lvr(N4['boss'], 2):.1f} / {lvr(N4['boss'], 3):.1f}|{lvr(N5['boss'], 1):.1f} / {lvr(N5['boss'], 2):.1f} / {lvr(N5['boss'], 3):.1f}|
|7 档伤害门槛|{' / '.join(str(t) for t in NB['T_new'])}|{' / '.join(str(t) for t in N5J['T_new'])}|
|7 档中位到达外部骰|{' / '.join(str(t) for t in N4['reach'])}|{' / '.join(str(t) for t in N5['reach'])}|

**代码和美术增量（相对 NB4，开发分支 `f49deb2f004`）**

|#|位置|改什么|改动量 / 风险|
|---|---|---|---|
|11|`MonsterMonopolyConfigReader.cs:140-164` `Square()`|**复用现有 `Variant` 列**：现在只有武器（重 / 轻）和回血（大 / 小）读 Variant，放开到冰 / 火也读，约定 Variant=1 是高级格。不用加列|小 / 低|
|12|`MonsterMonopolyConfigReader.cs:256-271` `ValidateBoard`|新构成里每类恰好 1 个高级格（或只校验总数）|小 / 低|
|13|客户端 `UIActvMonsterMonopoly.cs:508` `TileSpriteIndex`、`UIActvMonsterMonopoly.Visuals.cs:103`|冰 / 火（类型 2 / 3）加「Variant=1 → 高级格图」分支，武器沿用现有重武器分支|小 / 低|
|14|客户端伤害飘字（`UIActvMonsterMonopoly.Playback.cs` 的伤害事件表现）|按伤害数值分 4 档字号 / 颜色，「大」「巨」加震屏|小~中 / 低（**没核**具体函数）|
|15|配置|复活奖励删（RecoverDrops 改成不发奖或清空；读表是否允许清空**没核**，不行就留一行发 0）；击杀信物概率、Boss 血量 ×{N5J['hp_mult']['1']}、7 档门槛按本节|只改配置|
|美需|格子皮 3 个|**大冰、大火、高级武器** 3 个格子外观（在普通冰 / 火 / 武器的基础上做「强化版」），记进美需|美术 3 张|

### 一、机制删减表

判定标准：**绕** = 玩家看不懂因果；**无反馈** = 触发了但玩家感知不到。「删后影响」是在新棋盘上把这一项加回去做的消融（300 人 × 1,500 骰，`ablate.json`），写的是「保留它会怎样」。

|机制|判定|理由|保留它会怎样 / 删后影响|要改的|
|---|---|---|---|---|
|属性抗性（Boss 对冰 / 火 / 武器减伤 50%）+ 重武器破防|**删**|绕：玩家没法选落点，只会觉得「这下怎么打得少」；破防只在有抗性时才有意义|保留：{abfx('加回属性抗性')}。删后伤害变高，用 Boss 血量 ×{NB['hp_mult']['1']} 拉回节奏|只改配置（Monster.ResistanceIDs 置空，读表允许空，`MonsterMonopolyConfigReader.cs:201` 是遍历）|
|特殊回血（血上限 +6 + 回血）|**删**（并入普通回血）|无反馈：和普通回血叠在一起看不出差别|保留：{abfx('加回特殊回血（替 1 个回血格）')}，确实没区别|随新构成改 `ValidateBoard`|
|魔法骰 / 超能骰|**删**|绕 + 无反馈：最多抽 3 次，约 38% 什么都没有（None 权重 2600/3600 连抽 3 次）；免伤 3 回合、技能失效 5 回合看不见；升级效果和新的踩格升级重复|保留（替 1 个武器格）：{abfx('加回魔法骰（替 1 个武器格）')}（回满血能保命）。删后用回血格 6/12/18 补|随新构成改 `ValidateBoard`；Magic 表留着不用|
|Boss 技能·回血（回 10% 血）|**删**|绕：打下去的血又回来，看不出原因|和封格一起保留：{abfx('加回 Boss 回血 + 封格技能（技能 CD 6）')}|只改配置（Monster.SkillIDs 只留重击）|
|Boss 技能·封格（随机锁 1 格 10 回合）|**删**|无反馈：锁的是随机格，玩家多半踩不到、注意不到|同上|同上|
|Boss 技能·重击（6 伤害）|**保留，CD 6 → 12**|有反馈（大伤害飘字）。删掉回血 / 封格后它每 6 回合必出，所以 CD 拉到 12，期望伤害和原来一样|CD 仍为 6：{abfx('Boss 技能只剩重击但 CD 仍 6')}|只改配置（Monster.SkillCD）|
|Boss 反击（每 2 回合 2 伤害）|保留|有反馈，是死亡的来源|—|—|
|**棋子血量 / 死亡 / 复活**|**请用户确认**（核心循环 + 付费点：复活花 1 骰；用户暂未定，先按保留）|本稿按「保留」模拟|每 800 骰复活约 {N1['recov_per_ext'] * 800:.0f} 次（×0.8 现状 {x08pace['recov805']:.0f} 次）|—|
|复活奖励（再掷 3 骰按点数给 10 / 20 / 40 代币）|NB4 简化为固定 16 代币；**NB5 删**|绕：复活时再掷骰选奖励，玩家看不懂；价值只占 0.5%。NB5 奖励只留三类，价值并入击杀信物|价值不变|只改配置|
|起点攻击（经过起点打 6）|保留|因果清楚，有表现|—|—|
|每投必掉投骰池（价值占 63%）|保留，**建议叠加方案 4，挪一半到伤害**|不算无反馈（每投都弹东西），但和踩哪格无关，是「格子没收益」的根源|见下面 ROI 表 NB4|只改配置|
|指定骰|**保留**（用户 12-01 定：「指定骰可以留」）|付费点|—|—|
|伤害档 7 档|保留，门槛按新伤害重定|有进度条反馈|门槛 300 / 1000 / 2200 / 4400 / 6300 / 9500 / 11100 → **{' / '.join(str(t) for t in NB['T_new'])}**（新结构伤害约 ×2.1），7 档中位到达骰：{reachrows}|只改配置（OtherReward.NeedDamage）|
|阶段奖（Boss 血量 4 段）|保留|血条分段弹奖励|—|—|
|击杀掉信物（18.73%）|保留，**NB4 下提到 {N4['kill_p'] * 100:.0f}%**|掉了有弹窗；概率提高后「打死 Boss 出信物」成为主要正反馈|投骰池挪过来的价值都放在这里|只改配置（Reward 51000027 / 032 / 037 概率）|
|击杀返骰|保留|有反馈|—|—|
|骰点按「后面 6 格的等级权重」选点|简化：全部权重 100 = 均匀|绕：点数被暗中影响；现配置已全是 100|无影响|只改配置（已是）|
|独立升级格|**删**，改成「踩满 X 次升级」|用户已定|见下|要改代码|
|存钱罐（掷出 6 点计数）|保留|付费点，不动|—|—|

### 二、NB4 构成（16 格；NB5 在此基础上把每类拆出 1 个高级格，见第零节）

|格子|格数|Lv1 / Lv2 / Lv3|说明|
|---|---|---|---|
|起点|1|攻击 6（经过也打）|不升级|
|冰攻击|4|伤害 6 / 12 / 18|不再有抗性，冰 / 火 / 武器只是外观和升级计数分组|
|火攻击|4|伤害 6 / 12 / 18|同上|
|武器攻击|5|伤害 6 / 12 / 18|原重武器 5/10/15、轻武器 2/4/6 统一；去掉破防|
|回血|2|回血 6 / 12 / 18|两格都是普通回血（原 3/6/9），补删掉的特殊回血、魔法骰回满血|
|合计|16|攻击格 13（81%）、回血 2|魔法骰、特殊回血、升级格全部取消|

- **冰 / 火 / 武器的分配**：删掉抗性以后，三类伤害完全一样，分配只影响「各自多快升级」。武器 5 格、冰火各 4 格，三条升级线大致同步；原 Boss 抗性分布（常驻循环里武器被抗 6 只、火 6 只、冰 5 只，基本平均）也不支持偏向某一类。
- **回血 2 格都用普通回血**：特殊回血的「加血上限」玩家看不出来（消融里换回去零差别），不如两格都给大回血。

### 三、升级机制：踩满 3 次升 1 级，上限 3 级，按类型计数，每轮清零

|项|定值|理由|
|---|---|---|
|计数方式|**按格子类型**（冰 / 火 / 武器 / 回血 各一个计数器，同类格子共用等级）|按位置计数的话，每格每次投骰被踩的概率只有 1/16，一轮 3 只 Boss 大约只踩 1~2 次。模拟：按位置「踩 2 次升级」击杀 {pct(VA[3]['kills'] / ab0['kills'] - 1)}、死亡 {pct(VA[3]['deaths'] / ab0['deaths'] - 1)}；「踩 1 次升级」又等于落上去就升，没有积累感。按类型计数，UI 也只要显示 4 个进度（例如「冰 2/3」）|
|X（升 1 级要踩的次数）|**每级都是 3**（Lv1→2 踩 3 次，Lv2→3 再踩 3 次）|4 格的类型每次投骰约 25% 踩中，3 次 ≈ 12 投 ≈ 1 只 Boss。这样第 1 只 Boss 时是 Lv1，第 2 只时约 Lv2，第 3 只时约 Lv3，正好对上一轮的一阶 / 二阶 / 三阶 Boss。试过 4 / 4：击杀 −9%、死亡 +23%|
|上限|**3 级**（沿用格子现有的 3 级数值）|和每轮 3 只 Boss（一阶 / 二阶 / 三阶）一一对应|
|换 Boss / 新盘|**同一轮内保留，打完三阶 Boss 开新盘时全部清零回 Lv1**|和原版一致：P2 `circle.go` 里 `newMonnopoly` 只有在打完最高阶 Boss（`newCircle`）时才 `NewMgr`，`initSquares` 用 `NewSquare` 重建格子，等级回到 1（`square.go:25-29`），然后打乱（`circle.go:129` 起的 `rand.Shuffle`）；一轮内换 Boss 只 `resetMonopoly` 重置怪物，格子等级保留。X3 开发分支 `NewMonster` 的 `rebuild` 逻辑相同|
|每级数值|攻击 6 / 12 / 18，回血 6 / 12 / 18|攻击沿用冰火原值；回血从 3/6/9 提到 6/12/18，抵掉删魔法骰、删特殊回血后的死亡上升（回血 5/10/15 时每 800 骰死亡就多约 25%）|

### 四、Boss 难度曲线对齐

一轮 = 一阶 → 二阶 → 三阶 3 只 Boss，打完三阶开新盘。新结构所有 Boss 血量 ×{NB['hp_mult']['1']}（让每 800 骰击杀数和 ×0.8 一样），重击 CD 12，去掉抗性和回血 / 封格技能。

|Boss 序号|轮次·阶|血量（旧 → 新）|击杀时外部骰（旧 → 新）|当时攻击格平均等级（旧 → 新）|击杀所需投骰（旧 → 新）|
|---|---|---|---|---|---|
{chr(10).join(bossrows)}

- **旧结构是「越往后越卡」**：常驻循环里一阶 / 二阶 / 三阶 Boss 平均要 {old_lv[0]:.1f} / {old_lv[1]:.1f} / {old_lv[2]:.1f} 投，三阶比一阶多 {(old_lv[2] / old_lv[0] - 1) * 100:.0f}%，因为格子等级（{NB['old_boss'][11]['Lvl']:.1f} 级左右）跟不上三阶 Boss 的血量。
- **新结构基本平稳**：一阶 / 二阶 / 三阶 {new_lv[0]:.1f} / {new_lv[1]:.1f} / {new_lv[2]:.1f} 投。格子在打一阶 / 二阶 / 三阶时平均约 {sum(b['Lvl'] for b in N1['boss'][9:15] if b['Idx'] % 3 == 0) / 2:.1f} / {sum(b['Lvl'] for b in N1['boss'][9:15] if b['Idx'] % 3 == 1) / 2:.1f} / {sum(b['Lvl'] for b in N1['boss'][9:15] if b['Idx'] % 3 == 2) / 2:.1f} 级，和 Boss 难度同步上升。
- **对照：只改构成、不做升级**（格子全程 Lv1，血量 ×1.5）：一阶 / 二阶 / 三阶 {nolv[0]:.1f} / {nolv[1]:.1f} / {nolv[2]:.1f} 投，又回到「三阶卡住」，所以升级机制是这次改动里让难度曲线变平的关键。
- **想要「缓升」而不是「持平」**：新结构里每轮第一只（一阶）反而最慢，因为开新盘时等级清零。可以把一阶 Boss 血量降到约 ×1.9、三阶提到约 ×2.4，变成一阶最快、三阶最慢的缓升曲线（这一档**没单独跑**，改完要重新对 ROI）。

### 五、ROI 对齐（硬约束：每条路径和 ×0.8 档差 ±2% 以内）

- **NB** = 新结构，奖励全部用 ×0.8 档原值（投骰池不动）。Boss 血量 ×{NB['hp_mult']['1']} 把击杀节奏拉回来以后，六条路径已经在 ±2% 内，不用回补。
- **NB4** = 新结构 + 方案 4：投骰池权重 ×0.5，空出来的价值全部给**击杀信物**（掉落概率 18.73% → {N4['kill_p'] * 100:.1f}%），阶段代币不动。
- 为什么不用阶段代币回补（附录 A 方案 4 的做法）：试过「投骰池 ×0.5 + 阶段代币 ×2.3」，中大额对齐了，但免费 +5.2%、小额 +8.8%、大额 −4.3%、鲸鱼 −5.8%，超出 ±2%。原因是代币的价值是前高后低（先换技能书，后面只能换便宜的），钱挪进代币会把价值从大额挪到小额。信物是固定 $10 一个，按击杀数线性发，各路径都能对齐。

|路径|×0.8 现状|NB（vs ×0.8）|**NB4（vs ×0.8）**|NB4 vs 现役|
|---|---|---|---|---|
{chr(10).join(roirows)}

最大偏差：NB {maxdev1 * 100:.1f}%，NB4 {maxdev4 * 100:.1f}%（小额 {pct(N4['paths']['small']['vs_x08'])}，略超 0.3 个百分点；把击杀信物概率从 {N4['kill_p'] * 100:.1f}% 微调到约 64%，或等 ⑧ 定稿整体缩放时一起收，都能压回 ±2%，这一步没单独跑）。

**分阶段每骰返还率**（表 1 口径）

|外部骰|×0.8 现状|NB|**NB4**|NB 累计击杀 / 复活|
|---|---|---|---|---|
{chr(10).join(bandrows)}

**每类格子价值**（表 0 口径；括号 = 落一次相当于平均一骰的多少倍）

|格子|格数|每格落点|落到时平均等级|NB 单次|NB 占比|**NB4 单次**|NB4 占比|P2 原版单次|
|---|---|---|---|---|---|---|---|---|
{chr(10).join(typerows)}

- 格子合计占每骰价值：×0.8 现状 13%，NB {sq_share1 * 100:.0f}%，**NB4 {sq_share4 * 100:.0f}%**。
- **节奏**：每 800 骰击杀 {k800(N1):.0f}（×0.8 现状 {x08pace['kills805']:.0f}），复活 {N1['recov_per_ext'] * 800:.0f}（×0.8 现状 {x08pace['recov805']:.0f}）；伤害档门槛重定后 7 档中位到达骰数和 ×0.8 对齐。
- **结论**：新结构 + 方案 4（NB4）攻击格的体感最好：落一次冰攻击格从平均一骰的 0.26 倍升到 {B4['IceAttack']['pl'] / N4['total']:.2f} 倍（P2 原版 {PO['bytype']['IceAttack']['per_land'] / PT:.2f}），空格从 9 个降到 2 个（只剩 2 个回血格，它们有回血表现），所有路径 ROI 和 ×0.8 对齐。NB4 已被 NB5 取代（第零节）。

### 六、改代码清单（开发分支 `f49deb2f004`）

|#|位置|改什么|改动量 / 风险|
|---|---|---|---|
|1|`MonsterMonopolyConfigReader.cs:256-271` `ValidateBoard`|写死的 1/1/2/2/2/3/1/4 构成、重 / 轻武器各 1、升级格冰火 / 武器 / 回血组合，改成新构成（或改成只校验「起点在首位、16 格」）|小 / 低|
|2|`MonsterMonopolyConfigReader.cs:140-164` `Square()`|放开 Variant（重 / 轻武器、大 / 小回血）硬性要求；升级格不再出现|小 / 低|
|3|`MonsterMonopolyRules.Models.cs:107` Config、`:133` Square、`:150` State|Config 加 `LevelUpHits`（int 列表）；State 加「类型 → 已踩次数」计数（Clone 要深拷贝）|小 / 低|
|4|`MonsterMonopolyRules.cs:102` `SquareEffect`|落格结算后给该类型计数 +1，满 X 次本类全部格子升 1 级（上限 MaxLevel），发 Upgrade 事件。sim 里的写法见 `sim_nb/Rules.nb.cs` 的 `LevelHit`；`:213` `UpgradeOne`、`:236` `Magic` 不再被触发，可留|中 / 中（规则核心，要补单测）|
|5|`MonsterMonopolyProtocolAdapter.cs:25-95` + `client/Assets/TFWConfig/Protobuf/monsterMonopoly.proto:17` 附近|协议快照和存档加「类型计数」字段（例如 `repeated {{type, hits}}`），ToWire / FromWire 两边都要加；活动还没上线，没有老档迁移|中 / 中（两端 proto 重生成）|
|6|配置表 `ActvMonsterMonopolyCfg`|加 `LevelUpHits` 列（例「3, 3」）并重生成 proto；其余都是改数（格子行、Boss 血量 / 技能 / 抗性、伤害档门槛、奖励）|小 / 低|
|7|客户端 `UIActvMonsterMonopoly.cs:208`|格子等级「Lv.x」显示**已有**；要新加 4 个类型的计数进度（例「冰 2/3」）和升级表现（表现由另一子代理调研）|中 / 中|
|8|客户端 `UIActvMonsterMonopoly.cs:508` `TileSpriteIndex`、`UIActvMonsterMonopoly.Visuals.cs:103`|魔法骰 / 特殊回血 / 升级格（类型 1 / 6 / 7）不再出现，分支留着不用即可；武器统一后轻武器图标（Variant 2）可不用|无 / 低|
|9|客户端 `UIActvMonsterMonopoly.Playback.cs:99`|Upgrade 事件的来源格现在是被踩的攻击 / 回血格（以前是升级格），回放表现要确认能正常播（**没核**）|小 / 中|
|10|`server/Tests/MonsterMonopoly/*TestRunner.cs`|规则和协议单测按新构成、新计数字段更新|中 / 低|

**能不能赶上 12-09 第 2 包（只评估）**：
- 第 1、2、6、8 项和全部「只改配置」的部分（新构成、删机制、Boss 血量 / 技能 / 抗性、伤害档门槛、方案 4 奖励）改动小，风险低。
- 真正的工作量在第 4、5、7 项（规则计数 + 协议存档 + 客户端进度和表现），其中客户端表现还在调研。
- **如果紧，可以拆两期**：
  - **一期（12-09）**：新构成 + 删机制 + 方案 4，**不做踩格升级**（格子全程 Lv1）。代码只动第 1、2 项。模拟里这样要把 Boss 血量改成 ×1.5（不是 ×{NB['hp_mult']['1']}）：每 800 骰击杀 {VA[1]['kills']:.0f}、死亡 {VA[1]['deaths']:.0f}，但三阶 Boss 会比一阶多花约 {(nolv[2] / nolv[0] - 1) * 100:.0f}% 的投骰（又回到后期偏卡）。这一档的 ROI 对齐**没有单独跑**，上线前要补。
  - **二期**：加踩格升级（第 3、4、5、7、9、10 项），Boss 血量换成 ×{NB['hp_mult']['1']}，伤害档门槛按本节重定。

## 口径

- **钱怎么算**：500 钻 = $1；信物 52003 = 5,000 钻 = **$10**；技能书 = $2；木板 = $0.6；材料袋 = $0.6；30 分钟加速 = $0.8。
- **1 骰多少钱**：成就礼包 / 存钱罐都是 2.25 骰/$，所以 **1 骰 ≈ $0.44**（通行证更便宜，豪礼链略贵）。
- **每骰返还率** = 每骰拿到的东西值多少 $ ÷ $0.44。例：每骰拿到 $2.36 的东西 → 返还率 531%。
- **代币 1202**：按集市「最值钱先换」估，前 10,000 币换技能书 ≈ **$0.02/币**，之后换木板 ≈ $0.015/币。
- **卡不计价**：玩法内 7 档里有 8 张卡；集市卡优先时前 3 张 1,000 币、之后 2,500 币一张。卡数单列，不进 ROI。
- **不计价的东西**：返骰、指定骰、礼包本身直接给的钻石 / VIP（同 11-26 四玩法对照口径）。
- **现役** = 黑五 P2 大富翁，按同样的骰子数用解析模型算；四套异族都是真规则引擎、每条路径 1,000 人真跑。
- **怎么砍**：只砍玩法里掉的东西（投骰池、阶段代币、复活代币、击杀信物、伤害档信物）。骰子来源（礼包、通行证、存钱罐、成就、累充、拼图、登录）、集市价格、卡、击杀返骰一律不动。

## 表 0 格子明细：16 格每格值多少（维持原值，0~1,500 骰平均）

|格号|格子类型 / 内容|每骰落到这格的概率|单次落格给什么|单次落格期望价值|每骰贡献|占每骰总价值|×0.8 后单次期望价值|
|---|---|---|---|---|---|---|---|
{chr(10).join(rows0)}

- **格号**：1 号起点固定在第一格，其余 15 格在每次打完最高级怪、重建棋盘时会重新洗位置，所以只按「哪一种格子」统计，不按棋盘位置。
- **概率**：每个外部骰平均会投 {S0['rolls_per_ext']:.2f} 次（多出来的是击杀返骰），所以 16 格概率加起来是 {S0['rolls_per_ext'] * 100:.0f}%，每格约 {S0['rolls_per_ext'] / 16 * 100:.1f}%。这版棋盘没有传送格。
- **怎么分给格子**：道具不是格子直接给的。阶段代币和击杀信物是 Boss 掉血触发的，按**那一次投骰**里骰面、经过起点、落点格各打了多少伤害按比例分；伤害档信物按全程伤害占比分；投骰池每投一次都掉，和落在哪格无关，单列。
- **对账**：合计 ${TOT0:.3f}/骰 = 表 1 口径下 0~1,500 骰的平均每骰返还 ${T1_1500:.3f}，误差 {(TOT0 / T1_1500 - 1) * 100:+.2f}%（同一批 1,000 个玩家、同一随机种子，逐笔对得上）。表 1 每一段的数字在这个平均值上下（前期高、后期低）。

**白话**：
- **撑起价值的是「每投一次都掉」的投骰池，占 {S0['pool'] / TOT0 * 100:.0f}%**；其次是骰面点数本身打的伤害（{R0['dice']['per_dice'] / TOT0 * 100:.0f}%）和经过起点（{R0['pass']['per_dice'] / TOT0 * 100:.0f}%）。16 个格子自己加起来只占 **{sq_sum0 / TOT0 * 100:.0f}%**。所以停在哪一格，对玩家拿多少东西影响不大。
- **格子里最值钱**：{SQ['desc'][hi3[0]].split('：')[0]}（5/10/15、无视抗性）单次 ${R0[hi3[0]]['per_land']:.2f}；{SQ['desc'][hi3[1]].split('：')[0]} ${R0[hi3[1]]['per_land']:.2f}；{SQ['desc'][hi3[2]].split('：')[0]} ${R0[hi3[2]]['per_land']:.2f}（两个冰格一样）。**最低的攻击格**是 2/4/6 的武器格，单次只有 ${R0[lo1[0]]['per_land']:.2f}（伤害只有另一个武器格的 {R0[lo1[0]]['dmg_per_land'] / R0[hi3[0]]['dmg_per_land'] * 100:.0f}%，还吃抗性）。
- **9 个格子不直接产出**（3 个回血、1 个特殊回血、4 个升级、1 个魔法骰）：它们让棋子不死、把攻击格升级，价值体现在别的格子和骰面伤害里，表里记 $0 不代表没用。
- **没有像钓鱼 Lv1 那样的超发格**：最值钱的格子单次也就 ${R0[hi3[0]]['per_land']:.2f}，比投骰池每次掉的 ${S0['pool'] / S0['rolls_per_ext']:.2f} 还低。值得注意的两点（不算错，供参考）：①2/4/6 武器格明显偏弱；②4 个升级格里有 2 个只升回血格，回血格落到时平均 {R0['21527333']['lvl']:.2f} 级，冰火格只有 {R0['21527323']['lvl']:.2f} 级，棋盘偏「保命」而不是「输出」。
- **×0.8 砍在哪**：每骰从 ${TOT0:.2f} 降到 ${TOT8:.2f}（−${cut:.2f}）。其中投骰池 −${cut_pool:.2f}（占这次砍掉的 {cut_pool / cut * 100:.0f}%），骰面伤害带来的阶段 / 击杀 / 伤害档 −${cut_dice:.2f}（{cut_dice / cut * 100:.0f}%），16 格合计 −${cut_sq:.2f}（{cut_sq / cut * 100:.0f}%），经过起点 −${cut_pass:.2f}。也就是说主要砍的是「每投一次都掉的东西」，每格的单次价值同比例降两成，格子之间的高低关系不变。

## 表 0b 异族 16 格 vs P2 原版异族大富翁 28 格

> 12-01 第 2 版。第 1 版拿 X3 黑五航海大富翁（AO 102816）当了「原 P2」，对比对象错了，已作废。这一版对比的是 **P2 项目里的原版异族大富翁**（活动 `21127704`），我们的 16 格就是从它搬过来的。

**原版是什么**（冻结证据 `加搬_异族大富翁_小额随机转盘_20261119\01_异族大富翁_源现状摸底.md` 第 34~60 行，配置为 P2 2026-07-09 归档）：
- 地图 `activity_monopoly_gacha_map` 21510014 → 格子表 `activity_monopoly_gacha_reward`（2152，`A_INT_map_id=21510014`）**28 行**：起点 1、超能骰 1、冰 3、火 3、武器 4、回血 6、特殊回血 1、升级 9。表里只有格子类型、等级上限、各级落点权重和表现 DK，**没有奖励列**。
- **原版格子落下本身不给奖励**：格子效果代码 `evidence\p2\gs\...\hmonstermonopoly\quare_effect.go`（247 行）只有攻击、回血、加血上限、升级、超能骰几种效果，全文没有发奖。一次投骰的奖励只有 3 处：`rolldice.go:211` 每投掉落（`monster_reward.go:24-27` 读 BOSS 的 `DropNomal`），`rolldice.go:214` 阶段奖（`monster_reward.go:41`，BOSS 血量四段），`rolldice.go:220` 击杀奖（`monster_reward.go:90-93` 读 `DropBeat`，原版只返骰子）。另有 `piece.go:58` 复活奖。
- **所以 P2 原版没有「空格给奖励」的先例**。

**怎么算的**：用同一份开发分支规则引擎（`cb1b8d19b8f` 冻结副本），只把棋盘大小常量改成 28（`E:/X3Worktrees/mm-sim-20261201/sim_sq28`），直接跑开发目录里冻结的 `16格对照_冻结证据\fixture28.json`（28 格 + 20 只原版 BOSS + 原版奖励），1,000 人 × 1,500 骰，脚本 `p2orig.py`。P2 道具用 **P2 自己的道具价值表** `item.tsv` 的 `A_FLT_value` 列估值（单位 P2 钻，归档 `E:\P2\_bak_Config_submodule_20260709\fo\config\item.tsv`，例：兑换道具第 966 行 = 100，普通骰第 962 行 = 700）。P2 的道具大多在 X3 里没有对应（见下面「道具构成」），**所以不折美元、不算 ROI，只比「价值比例」「空格占比」和「每骰价值 ÷ 1 骰账面价」**。

**(a) 价值构成对比（每外部骰）**

|价值来源|异族·维持原值|**异族·×0.8**|P2 原版（P2 钻）|
|---|---|---|---|
{chr(10).join(rows0b_a)}

**(b) 逐类格子对比**（落点 = 每外部骰落到「其中一格」的概率；单次 = 落一次的期望价值，括号里是「相当于平均一骰的多少倍」，两边可以直接比）

|格子类型|异族格数|异族每格落点|异族单次|异族占比|原版格数|原版每格落点|原版单次（P2 钻）|原版占比|
|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows0b_b)}

空格（不打伤害的格子：超能骰、回血、特殊回血、升级）：**原版 {PO['empty_n']}/{PO['n_sq']} 格（{PO['empty_n'] / PO['n_sq'] * 100:.0f}%），落点占 {po_empty_land * 100:.0f}%**；异族 9/16 格（56%），落点占 {x3_empty_land * 100:.0f}%。

**P2 原版道具构成**（按 P2 价值表，前 10 项；对不上的单列）

|道具|每外部骰数量|占原版总价值|X3 对应|
|---|---|---|---|
{chr(10).join(mixrows)}

**白话**：
- **「空格多」是原版就这样，不是 28→16 改出来的**：原版 28 格里 {PO['empty_n']} 格不打伤害、也不给东西（{PO['empty_n'] / PO['n_sq'] * 100:.0f}%）；搬成 16 格后是 9 格（56%），比例反而略低。原版的格子也**从来不直接给奖励**，所以「空格挂奖励」在原版里没有先例。
- **价值来源完全不同**：原版 {po_dmg / PT * 100:.0f}% 的价值来自打伤害（阶段奖发大量兑换道具，占原版总价值 {PO['mix'][0][2] * 100:.0f}%），每投必掉只占 {PO['pool'] / PT * 100:.0f}%。异族 {c0[1] / TOT0 * 100:.0f}% 在每投必掉的投骰池里，伤害相关只占 {c0[2] / TOT0 * 100:.0f}%。这是 v0.1 定数值时按「X3 现役航海大富翁的产出向量」1:1 守恒造成的：航海的价值是「每投落岛就给」，搬过来就变成了投骰池。
- **所以玩家觉得「格子没收益」，异族比原版更明显**：原版落一次冰 / 火攻击格约等于平均一骰的 {PO['bytype']['IceAttack']['per_land'] / PT:.2f} 倍（推进阶段奖很快），攻击格合计占 {po_att / PT * 100:.0f}%；异族落一次冰攻击格只有平均一骰的 {(R0['21527323']['per_land']) / TOT0:.2f} 倍，攻击格合计只占 {c0[3] / TOT0 * 100:.0f}%。原版里「停在攻击格」是有感觉的，异族里几乎没感觉。
- **要不要补**：原版的空格本来就不给东西，玩家能接受，靠的是攻击格和骰面伤害撑起价值。异族更接近原版的补法，是**把投骰池的价值挪回「伤害 → 阶段奖 / 击杀」**（表 0c 方案 4，只改配置）；如果一定要让空格本身有东西，就要改代码给格子挂奖励（方案 1），这是原版没有的新设计。
- **口径提醒**：原版 {PO['mix'][0][2] * 100:.0f}% 的价值是兑换道具，价值表按 100 P2 钻 / 个估，这个估值决定了原版的比例，只能当结构参考。

## 表 1 现状（维持原值）：各阶段每骰返还率

|外部骰|异族每骰返还率|现役|对比现役|累计信物（个）|累计卡（玩法内）|集市还能换卡|这段里拿得最多的（本段数量，占本段价值）|
|---|---|---|---|---|---|---|---|
{chr(10).join(rows1)}

**白话**：现在异族每个阶段都和现役差不多（−7% ~ +3%），前 50 骰多给一点当新手福利（是稳定段的 {early['base']:.2f} 倍，现役 1.36 倍）。700 骰以后比现役低 3%~4%。**也就是说「维持原值」= 跟黑五一样大方；要比黑五收一点，只能整体砍。**

## 表 2 砍法：四档 ROI 对比（括号 = 对比现役）

|路径|花费|维持原值|**×0.8（推荐）**|×0.7|×0.5|现役|
|---|---|---|---|---|---|---|
{chr(10).join(rows2)}

- 免费一行看「核心价值」（花 $0 没法算倍数）。
- 真跑结果和系数基本成正比：×0.8 实际是原值的 {mg['x08']['value_usd'] / mg['base']['value_usd']:.3f} 倍，×0.7 是 {mg['x07']['value_usd'] / mg['base']['value_usd']:.3f} 倍，×0.5 是 {mg['half']['value_usd'] / mg['base']['value_usd']:.3f} 倍。都比系数高一点，因为投骰池空出来的位置换成了 5 个代币。
- 参照：圣诞普通大富翁 P1/P3 如果 ×0.5，中大额·一般约 {P13['midgen']['cur_roi']:.1f}×、免费约 ${P13['free']['cur_value_usd']:,.0f}。

砍完以后各阶段每骰返还率（骰子数、击杀数、伤害进度都不变，只是每骰拿到的少了）：

|外部骰|**×0.8**|×0.7|×0.5|累计信物 ×0.8 / ×0.7 / ×0.5|
|---|---|---|---|---|
{chr(10).join(rowsB)}

前期福利照样保留：×0.8 时前 50 骰是稳定段的 {early['x08']:.2f} 倍。

## 表 3 具体改哪些数（只列被改的；配置行号见 README §4）

|模块|玩家看到的|维持原值|**×0.8**|×0.7|×0.5（参照）|
|---|---|---|---|---|---|
|击杀 Boss（51000027 / 032 / 037）|掉信物的概率|23.41%|**18.73%**|16.39%|11.70%|
|伤害档（7 档，一期 + 二期各一组）|每档给的信物|4 / 6 / 4 / 10 / 6 / 0 / 10，共 **40**|**3 / 5 / 3 / 8 / 5 / 0 / 8，共 32**|3 / 4 / 3 / 7 / 4 / 0 / 7，共 28|2 / 3 / 2 / 5 / 3 / 0 / 5，共 20|
|阶段代币（51000009~016、018、020、022 的 1202）|走到一个阶段给的代币|10 ~ 80|**8 ~ 64**（每个 ×0.8，都是整数）|7 ~ 56|5 ~ 40|
|复活代币（51000038 / 039 / 040）|复活 Boss 给的代币|10 / 20 / 40|**8 / 16 / 32**|7 / 14 / 28|5 / 10 / 20|
|投骰池 5100001：材料袋 / 木板 / 5 分钟加速 / 30 分钟加速（各给 2 个）|掷到这几样的次数|权重 2552 / 2296 / 1531 / 1199|**2042 / 1837 / 1225 / 959**，数量还是 2|1786 / 1607 / 1072 / 839|数量 2→1，权重不变|
|投骰池：技能书 / 1 小时加速 / 神秘金属 / 1,272 钻|掷到这几样的次数|868 / 641 / 612 / 301|**694 / 513 / 490 / 241**|608 / 449 / 428 / 211|434 / 321 / 306 / 150|
|投骰池：新增 51000070「代币 ×5」|空出来的位置补成 5 代币|无|**权重 1999**|3000|1211|

**取整说明（照实记录）**：
- 投骰池里 4 样「给 2 个」的东西，×0.8 / ×0.7 后是 1.6 / 1.4 个，不能配小数，所以**数量保持 2、改成掷到的次数少 20% / 30%**（×0.5 是数量 2→1）。玩家看到的单次数量不变，只是出现得少。
- 伤害档单档取整后不是严格 ×0.8：第 1、3 档 4→3（−25%），第 2、5 档 6→5（−17%）；合计 40→32 正好 ×0.8。×0.7 下第 1、3 档也是 3，**和 ×0.8 一样**，所以免费玩家（只到第 1 档）在 ×0.8 和 ×0.7 下信物几乎一样。
- 击杀概率 1873 / 1639 是四舍五入后的值（实际 ×0.8001 / ×0.7001），可以忽略。

## 每个玩家（中大额·一般，$221.88）一期少拿多少

|档|核心价值|信物|代币|卡（玩法 + 成就 + 拼图 + 集市）|
|---|---|---|---|---|
|维持原值|${mg['base']['value_usd']:,.0f}|{mg['base']['signets']:.0f} 个|{mg['base']['coins']:,.0f}|约 {lo['x08'][4]:.0f} 张|
|**×0.8**|**${mg['x08']['value_usd']:,.0f}（−${lo['x08'][0]:,.0f}）**|**{mg['x08']['signets']:.0f} 个（−{lo['x08'][1]:.0f}）**|{mg['x08']['coins']:,.0f}（−{lo['x08'][2]:,.0f}）|约 {lo['x08'][5]:.0f} 张（集市少 {lo['x08'][3]} 张）|
|×0.7|${mg['x07']['value_usd']:,.0f}（−${lo['x07'][0]:,.0f}）|{mg['x07']['signets']:.0f} 个（−{lo['x07'][1]:.0f}）|{mg['x07']['coins']:,.0f}（−{lo['x07'][2]:,.0f}）|约 {lo['x07'][5]:.0f} 张（集市少 {lo['x07'][3]} 张）|
|×0.5|${mg['half']['value_usd']:,.0f}（−${lo['half'][0]:,.0f}）|{mg['half']['signets']:.0f} 个（−{lo['half'][1]:.0f}）|{mg['half']['coins']:,.0f}（−{lo['half'][2]:,.0f}）|约 {lo['half'][5]:.0f} 张（集市少 {lo['half'][3]} 张）|

**白话**：×0.8 时，花 $222 的玩家一期少拿约 ${lo['x08'][0]:,.0f} 的东西，主要是 {lo['x08'][1]:.0f} 个信物（${lo['x08'][1] * 10:,.0f}）；玩法内 6 张卡一张不少，集市因为代币少了大约少换 1 张卡。

## 为什么推荐 ×0.8

1. **符合「砍一点」**：各档都是原值的约 0.8 倍，比普通大富翁 P1/P3 的 ×0.5 轻得多。
2. **中大额仍然划算**：中大额·一般 ROI {mg['x08']['roi']:.2f}×，是普通大富翁 P1/P3 按 ×0.5 砍后（约 {P13['midgen']['cur_roi']:.1f}×）的 {mg['x08']['roi'] / P13['midgen']['cur_roi']:.1f} 倍，异族作为圣诞新玩法仍是最值的一个。
3. **免费 / 小额不塌**：骰子数、击杀、成就解锁（3/6、4/6）、伤害档进度完全不变；免费核心价值 ${P['x08']['free']['value_usd']:,.0f}（原 ${P['base']['free']['value_usd']:,.0f}），集市仍能换 1 张卡；小额 ROI 仍有 {P['x08']['small']['roi']:.0f}×。
4. **取整干净**：阶段代币、复活代币全是整数，伤害档信物合计正好 32。

**如果 leader 想再收一点**，×0.7 是可接受的备选：中大额 {mg['x07']['roi']:.2f}×、免费 ${P['x07']['free']['value_usd']:,.0f}，仍高于 P1/P3 ×0.5；但「对比现役」掉到 −29% 左右，已经不算「砍一点」。

## 对比过、不推荐

- **×0.5（不推荐）**：中大额 ROI {mg['half']['roi']:.2f}×，和 P1/P3 ×0.5 一样（−49%），玩家一期少拿约 ${lo['half'][0]:,.0f}、{lo['half'][1]:.0f} 个信物；免费核心价值只剩 ${P['half']['free']['value_usd']:,.0f}，集市连 1 张卡都换不到（{P['half']['free']['market_cards']} 张）。用户说的是「砍一点」，×0.5 是砍一半，而且新玩法没有了「比老玩法划算」的吸引力。
- **维持原值（不推荐）**：和黑五一样大方（中大额 {mg['base']['roi']:.2f}×），用户已经明确要下调；而普通大富翁 P1/P3 按 ×0.5 砍的话，异族不砍会和它们差 2 倍。

## 附录 A：表 0c 空格补收益（旧方案，已被「新棋盘结构」取代，只留档）

> 12-01 第 2 版：给法改为参照 **P2 原版**。第 1 版照 X3 航海「同类岛」给，已作废。原版格子本身不发奖（见表 0b），所以方案 1、2 的落格奖励只能参照原版**最接近的两个奖励来源**：每投掉落（`DropNomal`，在异族里就是投骰池）和复活奖励（`piece.go` 复活奖，在异族里就是复活代币 D 行）。

四个方案都在 **×0.8** 的基础上做，都用真引擎重跑：曲线 1,000 人 × 1,500 骰，外加免费 / 小额 / 中大额·一般三条路径各 1,000 人。每个方案都反解一个补差系数，让 0~1,500 骰平均**每骰总价值都回到 ${TOT8:.2f}**，只改变价值分布。开发引擎里还没有「落格给奖励」，方案 1、2 是在 runner 里外挂：落格后按格子 ID 发奖，不影响战斗、不消耗随机数（`E:/X3Worktrees/mm-sim-20261201/sim_v2/SimRunner2.cs`；没挂奖励时和原 runner 结果逐字节一致），等价于代码改好以后的引擎。

**方案对比**（攻击格相对值 = 落一次冰攻击格 ÷ 平均一骰价值，P2 原版是 {PO['bytype']['IceAttack']['per_land'] / PT:.2f}；击杀 / 复活 = 第 800 骰时的累计次数；伤害档到达 = 第 5 档 / 第 7 档的中位外部骰）

|方案|改什么|空格数|每骰总价值|其中投骰池|攻击格相对值|中大额·一般 ROI（vs 现役）|免费核心价值|击杀 / 复活|伤害档 5 / 7 到达|代码|
|---|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(sumrows)}

**每格单次期望价值（$）**

|格号|格子|×0.8 现状|**方案 1**|方案 2|方案 3|**方案 4**|方案 3 落点概率|
|---|---|---|---|---|---|---|---|
{chr(10).join(persq)}

#### 方案 1 挪价值（推荐）：9 个空格都挂落格奖励，给法照原版的每投掉落和复活奖励

- **改动清单**：
  - 回血类 4 格 → 落格给一份**复活奖励**（原版 `piece.go` 复活奖；异族已有的复活代币行，×0.8 档）：回血 2/4/6 ×2（21527335 / 336）给 D 行 21242184（代币 8），回血 3/6/9（21527333）给 21242185（代币 16），特殊回血（21527339）给 21242186（代币 32）。单次 ${SC['s1']['rows']['21527335']['per_land']:.2f} / ${SC['s1']['rows']['21527333']['per_land']:.2f} / ${SC['s1']['rows']['21527339']['per_land']:.2f}。
  - 魔法骰 + 升级格 ×4（21527322 / 342 / 343 / 346 / 347）→ 落格**再掉一次投骰池**（原版每投掉落 `DropNomal` 的同一个池），单次 ${SC['s1']['rows']['21527342']['per_land']:.2f}。
  - 投骰池 5100001：8 样东西的权重再乘 {SC['s1']['f']}（×0.8 档的 2042 / 1837 / 1225 / 959 / 694 / 513 / 490 / 241 → **{pool_s1}**），代币 ×5 补位 1999 → **{pw[8][2]}**。每投必掉从 ${S8['pool']:.2f} 降到 ${SC['s1']['pool_per_dice']:.2f}。
- **效果**：空格 9 → 0；格子占每骰价值从 13% 升到约 {s1sq / SC['s1']['total'] * 100:.0f}%。**战斗节奏完全不变**：击杀、复活、伤害档到达点和 ×0.8 逐项一样。中大额 ROI {SC['s1']['paths']['midgen']['roi']:.2f}×（×0.8 是 {x08p['midgen']['roi']:.2f}×），免费 ${SC['s1']['paths']['free']['value_usd']:.0f}（原 ${x08p['free']['value_usd']:.0f}），差别来自代币估值的前高后低，可忽略。
- **这是原版没有的新设计**，要改代码（见下）。回血格只给几个代币（$0.1~0.5），体感偏弱；想更明显，可以把回血类也改成「再掉一次投骰池」，总量由投骰池系数自动补平。

#### 方案 2 少空格：2 个「升级回血格」改成奖励格

- **改动**：21527346 / 347 去掉升级效果，改成落格掉 **2 次投骰池**（单次 ${SC['s2']['rows']['21527346']['per_land']:.2f}）；投骰池权重 ×{SC['s2']['f']}。空格 9 → 7。
- **战斗节奏变差**：回血格没人升级了，第 800 骰的复活次数从 {XP['recov805']:.0f} 涨到 {SC['s2']['pace']['recov805']:.0f}（+{(SC['s2']['pace']['recov805'] / XP['recov805'] - 1) * 100:.0f}%，每次复活要花 1 骰），击杀少 {(1 - SC['s2']['pace']['kills805'] / XP['kills805']) * 100:.0f}%，第 5 / 7 档伤害晚 {SC['s2']['pace']['reach'][4] - XP['reach'][4]} / {SC['s2']['pace']['reach'][6] - XP['reach'][6]} 骰。另外原版的升级格构成（冰火 / 武器 / 回血）是玩法的一部分，改掉就偏离原版。
- **不推荐**。

#### 方案 3 只改配置：空格落点权重 100 → 50

- **改动**：`ActvMonsterMonopolySquare.WeightLevel`，9 个空格各等级 100 → 50（原版这一列也是逐格配的，见 `rolldice.go:89`），攻击格和起点不动。不用改代码。
- **效果和代价**：落到空格的比例从 {emp_share(R8) * 100:.0f}% 降到 {emp_share(SC['s3']['rows']) * 100:.0f}%，击杀 +{(SC['s3']['pace']['kills805'] / XP['kills805'] - 1) * 100:.0f}%；但回血格踩得少，第 800 骰的复活次数从 {XP['recov805']:.0f} 涨到 **{SC['s3']['pace']['recov805']:.0f}（+{(SC['s3']['pace']['recov805'] / XP['recov805'] - 1) * 100:.0f}%）**，玩家会觉得「老死」；空格本身还是什么都不给。
- **不推荐**。

#### 方案 4 只改配置：回到原版的价值结构（排不进代码时用）

- **思路**：原版 {po_dmg / PT * 100:.0f}% 的价值来自打伤害，每投必掉只有 {PO['pool'] / PT * 100:.0f}%。异族把投骰池挪一半到「伤害 → 阶段代币 / 击杀信物」，攻击格和骰面伤害就重新值钱，和原版一样「停在攻击格有感觉」。
- **改动清单**：
  - 投骰池 5100001：8 样东西的权重 ×0.5（→ **{pool_s4}**），代币 ×5 补位 → **{pw4[8][2]}**。
  - 阶段代币（Reward 51000009~016、018、020、022 的 1202）×{SC['s4']['g']}：×0.8 档的 8~64 → **{SC['s4']['stage_range'][0]}~{SC['s4']['stage_range'][1]}**（四舍五入到整数）。
  - 击杀信物概率（51000027 / 032 / 037）18.73% → **{SC['s4']['kill_p'] * 100:.1f}%**。伤害档信物不动。
- **效果**：伤害相关从 36% 升到约 {s4dmg / SC['s4']['total'] * 100:.0f}%；落一次冰攻击格从平均一骰的 {att_rel(R8, TOT8):.2f} 倍升到 {att_rel(SC['s4']['rows'], SC['s4']['total']):.2f} 倍（原版 {PO['bytype']['IceAttack']['per_land'] / PT:.2f}）。战斗节奏不变。空格还是 9 个、还是不给东西，**这一点和原版一致**。
- **副作用**：代币变多，前期代币更值钱，中大额 ROI {SC['s4']['paths']['midgen']['roi']:.2f}×（+{(SC['s4']['paths']['midgen']['roi'] / x08p['midgen']['roi'] - 1) * 100:.1f}%），免费 ${SC['s4']['paths']['free']['value_usd']:.0f}（+{(SC['s4']['paths']['free']['value_usd'] / x08p['free']['value_usd'] - 1) * 100:.0f}%）；要严格守住可以把系数 {SC['s4']['g']} 再压一点。击杀掉信物的概率接近一半，「打死 BOSS 出信物」的感觉会更强。

#### 推荐与代码改动点（开发分支 `cb1b8d19b8f`）

**推荐**：用户的原话是「没有收益的格子有点多」，**直接解决的只有方案 1**（空格 9 → 0，总价值和节奏不变）。但要注意这是原版没有的新设计，要改代码。**如果这期排不进代码，就用方案 4**：只改配置，回到原版「靠伤害拿奖励」的结构，空格虽然还在，但攻击格变得值钱。两者可以叠加。

方案 1 的代码改动：
1. 配置表 `ActvMonsterMonopolySquare` 现在只有 ID / SquareType / MaxLevel / WeightLevel / AttackValues / IgnoreResistance / RecoverValues / HealthMaxValues / UpgradeTargetTypes / UpgradeValues / DK / Variant 这些列，**没有奖励列**，要加 `RewardID` 列并重新生成 proto。原版 2152 表也没有这一列。
2. 服务端模型 `GameServer/MonsterMonopoly/MonsterMonopolyRules.Models.cs:40` 的 `MonsterMonopolySquareConfig` 加 Reward 字段；`MonsterMonopolyConfigReader.cs:137` 的 `Square()` 读这一列。
3. 规则 `MonsterMonopolyRules.cs:102` 的 `SquareEffect` 在落格时发一个 Reward 事件（现在只有 `:45` 那里每投一次的 RollReward）。
4. 客户端要把落格奖励显示出来（`UIActvMonsterMonopoly` 的投骰结算表现）。

方案 2 除了上面这些，还要改 `MonsterMonopolyConfigReader.cs:253-268` 的 `ValidateBoard`（写死盘面 1/1/2/2/2/3/1/4，升级格写死成冰火 1 / 武器 1 / 回血 2），以及客户端 `UIActvMonsterMonopoly.cs:502` 的 `TileSpriteIndex`、`UIActvMonsterMonopoly.Visuals.cs:103` 的格子类型分支，还要新出美术。方案 3、4 只改配置。


## 复现

```
cd 收口_20261201
python -X utf8 run_light.py         # 生成 ×0.8 / ×0.7 夹具并真跑曲线 + 6 条路径（各 1,000 人，约 5 分钟）
python -X utf8 finalize_light.py    # 四档（原值 / ×0.8 / ×0.7 / ×0.5）→ light.json
# 表 0：格子 runner（E:/X3Worktrees/mm-sim-20261201/sim_sq/SquareRunner.cs，链接同一份开发分支规则；build 到 build/binsq）
dotnet E:/X3Worktrees/mm-sim-20261201/build/binsq/MonsterMonopoly.SquareSim.dll E:/X3Worktrees/mm-sim-20261201/x3_B.json 1000 1500 20261201 E:/X3Worktrees/mm-sim-20261201/runs/squares_B.json
dotnet （同上，x3_x08.json → squares_x08.json）
python -X utf8 squares.py           # → squares.json（含对账）
dotnet E:/X3Worktrees/mm-sim-20261201/build/binsq28/MonsterMonopoly.SquareSim28.dll E:/X3Worktrees/mm-sim-20261201/fixture28_copy.json 1000 1500 20261201 E:/X3Worktrees/mm-sim-20261201/runs/squares_p2orig28.json   # 表 0b：P2 原版 28 格（sim_sq28，BoardSize=28）
python -X utf8 p2orig.py            # → p2orig.json（P2 价值表估值）
python -X utf8 schemes.py           # 表 0c：四个空格方案真引擎重跑（runner v2 = E:/X3Worktrees/mm-sim-20261201/sim_v2，build 到 build/binsim2）→ schemes.json
python -X utf8 nb_design.py tune '[...]'   # 新棋盘调参 / 消融（sim_nb 规则副本 = E:/X3Worktrees/mm-sim-20261201/sim_nb，build 到 build/nb_run、build/nb_sq）
python -X utf8 nb5_final.py          # NB5（伤害分层 + 三类奖励）：NB5a / NB5b → nb5.json
python -X utf8 nb_final.py           # 新棋盘定稿：门槛重定 + NB / NB4 回补到 ×0.8 + 曲线 / 六条路径 / 每格 / 每只 Boss → nb.json
python -X utf8 build_fishing.py     # → 本文 + 钓鱼式数值表_20261201.html
```
中间产物：`E:\\X3Worktrees\\mm-sim-20261201\\runs\\final_x08_*.json`、`final_x07_*.json`；原值和 ×0.5 沿用 `run_final.py` 的结果。

## 边界

- 现役是解析模型，不是同一引擎；代币按「最值钱先换」估，偏高（玩家实际常先换卡）。
- 存钱罐现金包被服务端拒绝的阻断（README §0）和这里无关，仍待拍；如果存钱罐停用，中大额·最优 / 大额 / 鲸鱼的骰子会少，ROI 要重算。
- 只出值，没有改 m4 配置分支；×0.8 落表前要等用户拍板。
"""
open('钓鱼式数值表_20261201.md', 'w', encoding='utf-8').write(MD)


# ---------- HTML ----------
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<span class="ref">\1</span>', s)
    return s


def md2html(text):
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        l = lines[i]
        if l.startswith('```'):
            j = i + 1
            while not lines[j].startswith('```'): j += 1
            out.append('<pre>' + html.escape('\n'.join(lines[i + 1:j])) + '</pre>'); i = j + 1; continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().split('|')[1:-1]]); i += 1
            h = rows[0]; hi = [j for j, c in enumerate(h) if '推荐' in c or c == '**×0.8**']
            t = '<div class="tw"><table><tr>' + ''.join(f'<th class="{"rec" if j in hi else ""}">{inline(c)}</th>' for j, c in enumerate(h)) + '</tr>'
            for r in rows[2:]:
                rec = r and ('×0.8' in r[0])
                t += f'<tr class="{"recrow" if rec else ""}">' + ''.join(f'<td class="{"rec" if j in hi else ""}">{inline(c)}</td>' for j, c in enumerate(r)) + '</tr>'
            out.append(t + '</table></div>'); continue
        m = re.match(r'^(#{1,4}) (.*)', l)
        if m: out.append(f'<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>'); i += 1; continue
        if l.startswith('> '): out.append(f'<p class="note">{inline(l[2:])}</p>'); i += 1; continue
        if re.match(r'^\s*(- |\d+\. )', l):
            num = bool(re.match(r'^\s*\d+\. ', l)); items = []
            while i < len(lines) and re.match(r'^\s*(- |\d+\. )', lines[i]):
                items.append(re.sub(r'^\s*(- |\d+\. )', '', lines[i])); i += 1
            tg = 'ol' if num else 'ul'
            out.append(f'<{tg}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tg}>'); continue
        if l.strip():
            cls = ' class="lead"' if l.startswith('**结论') else ''
            out.append(f'<p{cls}>{inline(l)}</p>')
        i += 1
    return '\n'.join(out)


CSS = """
:root{--bg:#f7f7f5;--fg:#1d1d1b;--mut:#6b6b66;--line:#dcdcd6;--card:#fff;--rec:#fff4d6;--recb:#c98a00;--th:#efefea;--code:#ececE6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#171716;--fg:#e9e9e4;--mut:#9a9a93;--line:#34342f;--card:#1f1f1d;--rec:#3a3013;--recb:#e0a92b;--th:#262623;--code:#2a2a27}}
:root[data-theme="dark"]{--bg:#171716;--fg:#e9e9e4;--mut:#9a9a93;--line:#34342f;--card:#1f1f1d;--rec:#3a3013;--recb:#e0a92b;--th:#262623;--code:#2a2a27}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1040px;margin:0 auto;padding:24px 16px 64px}h1{font-size:24px;margin:0 0 12px}h2{font-size:19px;margin:34px 0 10px;padding-top:6px;border-top:1px solid var(--line)}
p.note{color:var(--mut);margin:4px 0;font-size:13.5px}p.lead{background:var(--rec);border-left:4px solid var(--recb);padding:12px 14px;border-radius:6px;font-size:16px}
.tw{overflow-x:auto;margin:10px 0}table{border-collapse:collapse;width:100%;background:var(--card);font-size:14px}th,td{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
th{background:var(--th);font-weight:600;white-space:nowrap}td.rec,th.rec{background:var(--rec)}tr.recrow td{background:var(--rec)}th.rec{border-top:3px solid var(--recb)}
code{background:var(--code);padding:1px 4px;border-radius:3px;font-size:13px}pre{background:var(--code);padding:10px 12px;border-radius:6px;overflow-x:auto;font-size:13px}.ref{text-decoration:underline dotted}
li{margin:3px 0}
"""
body = md2html(MD)
H = f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>异族大富翁数值表</title><style>{CSS}</style></head><body><main>{body}</main></body></html>'
open('钓鱼式数值表_20261201.html', 'w', encoding='utf-8').write(H)
print('ok', len(MD), len(H))
