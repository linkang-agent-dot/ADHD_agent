# -*- coding: utf-8 -*-
"""星辰命运轮（老虎机）数值审稿页：读 branch_numbers.json（分支 tsv 实值）现算，出单文件 HTML。
口径（沿老虎机现行文档《宝箱展开与福箱完整对比》）：1 美元＝500 钻；勋章 $0.048/枚（＝24 钻，两店同款金属货架共同标尺）；
传奇技能书 $2、万能传奇信物 $10、1 小时通用加速 $1.6、神秘金属 $1.2、高级木板 $0.6、驯养经验 $0.00006、同舟共济碎片 $1（用户定）。
外显（皮肤/头像框/头衔/纪念卡）不折钱；没有公认单价的道具列「未计价」，不按 0 算。
用法: python build_review_html.py <branch_numbers.json> <out.html>
"""
import html, json, sys

D = json.load(open(sys.argv[1], encoding='utf-8'))
OUT = sys.argv[2]
USD = {'3791002': 0.048, '55015': 1.0, '52003': 10.0, '19003': 2.0, '11004': 1.6, '55101': 1.2, '55100': 0.6, '1142': 0.00006,
       '1002': 1 / 500, '19002': 1.0, '11003': 0.8, '11002': 0.4 / 3, '11001': 13.3333 / 500, '1008': 0.00006, '1015': 0.00006,
       '230012': 80 / 500, '230013': 400 / 500, '166004': 35000 / 500, '166006': 2931.2 / 500}
COIN_PRICE = 4.99 / 25  # 主链边际 $/币
FX_KEY_PRICE = 4.99 / 20  # 福箱钥匙
FX_PULL = 0.77939358  # 福箱每把主池+开箱期望（现行对比文档）
fmt = lambda v, n=2: ('—' if v is None or abs(v) < 1e-12 else f'${v:,.{n}f}')
pct = lambda v, n=2: f'{v * 100:.{n}f}%'
E = html.escape


def item_usd(it):
    i = it['item']
    if i == '3791003':
        return 7 * USD['3791002']
    if i == '3791005':
        return box5
    return USD.get(i)


# ---- 宝箱
b3 = D['box_3791003']['items']
tw = sum(int(x['para']) for x in b3)
box3_medal = sum(int(x['min']) * int(x['para']) / tw for x in b3)
b5 = D['box_3791005']['items']
tw5 = sum(int(x['para']) for x in b5)
box5 = sum(int(x['min']) * int(x['para']) / tw5 * USD[x['item']] for x in b5)

# ---- 主池
combo_name = {'diff': '三格全不同'}
sym = [s['name'] for s in D['symbol_items']]
pool_rows = []
pull_usd = 0
per_item = {}
for k, e in D['combos'].items():
    if k == 'diff':
        label = '三格全不同'
    else:
        s, n = k.split('-')
        label = f'「{sym[int(s) - 1]}」{"两个相同" if n == "2" else "三个相同"}'
    v = 0
    desc = []
    for it in e['items']:
        q = int(it['min'])
        u = item_usd(it)
        v += q * (u or 0)
        desc.append(f"{it['name']}×{q}")
        per_item[it['name']] = per_item.get(it['name'], 0) + q * e['prob']
    pull_usd += v * e['prob']
    pool_rows.append((label, e['prob'], ' + '.join(desc), v, v * e['prob']))
pool_rows.sort(key=lambda r: -r[1])
ret_pool = pull_usd / COIN_PRICE
ret_fx = FX_PULL / FX_KEY_PRICE

# ---- 累计阶段
stage_rows, stage_usd = [], 0
for s in D['stages']:
    v, desc, skin = 0, [], False
    for it in s['reward']:
        q = int(it['min'])
        u = item_usd(it)
        if it['item'].startswith('53044'):
            skin = True
        v += q * (u or 0)
        desc.append(f"{it['name']}×{q}")
    stage_usd += v
    stage_rows.append((int(s['count']), ' + '.join(desc), v, skin))
max_stage = max(r[0] for r in stage_rows)

# ---- 每日
daily = [(t['SymbolIndex'], t['Target'], sum(int(i['min']) for i in t['reward'])) for t in D['daily']]
daily_medal = sum(d[2] for d in daily)

# ---- 排行
rk = D['rank'][0]
rank_rows = []
for r in D['rank_slots']:
    names = ' + '.join(f"{i['name']}×{i['min']}" for i in r['reward'])
    v = sum(int(i['min']) * (USD.get(i['item']) or 0) for i in r['reward'])
    sk = any(i['item'] == '5304411' for i in r['reward'])
    ttl = any(i['item'] == '82046' for i in r['reward'])
    rank_rows.append((r['RankSlotBegin'], r['RankSlotEnd'], names, v, sk, ttl))

# ---- 兑换
ex_rows = []
for r in D['exchange']:
    q, n, lim = int(r['ChangeItemNum']), int(r['NeedItemNum']), int(r['Limit'] or 0)
    u = USD.get(r['ChangeItem'])
    per_medal = (q * u / n) if u else None
    import re as _re
    ex_rows.append((r['give'], q, n, lim, per_medal, _re.sub(r'<[^>]+>', '', r.get('Label', '') or ''), r['ChangeItem']))

# ---- 通行证
bp_track = {'免费轨': 'free', '进阶轨（$9.99）': 'adv', '至尊轨（$19.99）': 'sup'}
bp_sum = {}
unpriced_bp = set()
for t, key in bp_track.items():
    coins = dia = usd = 0
    for lv in D['bp_levels']:
        for it in lv[key]:
            q = int(it['min'])
            if it['item'] == '3791001':
                coins += q
            elif it['item'] == '1002':
                dia += q
            elif USD.get(it['item']) is not None:
                usd += q * USD[it['item']]
            else:
                unpriced_bp.add(it['name'])
    bp_sum[t] = (coins, dia, usd)
bp_need = sum(int(l['Count']) for l in D['bp_levels'])

# ---- 累充（积分＝美分/10，10 分＝$1）
cum = [(int(t['count']) / 10, sum(int(i['min']) for i in t['reward'])) for t in D['cum_recharge']]

# ---- 礼包链
def packrow(c):
    price = c['usd'] or 0
    coins = sum(int(i['min']) for i in c['reward'] if i['item'] == '3791001')
    dia = sum(int(i['min']) for i in c['reward'] if i['item'] == '1002')
    vip = sum(int(i['min']) for i in c['reward'] if i['item'] == '2022')
    other = ' + '.join(f"{i['name']}×{i['min']}" for i in c['reward'] if i['item'] not in ('3791001', '1002', '2022'))
    return (price, coins, dia, vip, other, c.get('buy'))
chain = [packrow(c) for c in D['chain']]
flash = [packrow(c) for c in D['flash']]


coin_full = pull_usd + stage_usd / max_stage  # 主池＋阶段摊到每币（走满 5000 币）

# ---------------------------------------------------------------- HTML
CSS = """
:root{--bg:#f7f6f2;--card:#fff;--ink:#1d1d1f;--mute:#6b6b70;--line:#e3e1da;--acc:#5b3fd1;--warn:#b54708;--bad:#b42318;--good:#067647;--chip:#efeafd}
@media (prefers-color-scheme:dark){:root{--bg:#141317;--card:#1d1c22;--ink:#ecebf0;--mute:#a09fa8;--line:#2e2c35;--acc:#a996ff;--warn:#f79009;--bad:#f97066;--good:#47cd89;--chip:#2a2440}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1080px;margin:0 auto;padding:28px 16px 80px}h1{font-size:26px;margin:0 0 6px}h2{font-size:20px;margin:36px 0 10px;padding-top:8px;border-top:2px solid var(--line)}
h3{font-size:16px;margin:18px 0 8px}.lead{color:var(--mute);margin:0 0 18px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:12px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:14px 0}.kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.kpi b{display:block;font-size:22px}.kpi span{color:var(--mute);font-size:13px}.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px;background:var(--card)}
th,td{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}th{background:var(--chip);font-weight:600;white-space:nowrap}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.verdict{border-left:4px solid var(--acc);padding:8px 12px;background:var(--chip);border-radius:6px;margin:10px 0}.bad{color:var(--bad);font-weight:600}.warn{color:var(--warn);font-weight:600}.good{color:var(--good);font-weight:600}
.tag{display:inline-block;font-size:12px;padding:1px 7px;border-radius:9px;background:var(--chip);color:var(--acc);margin-left:4px}.issue{border:1px solid var(--line);border-left:5px solid var(--warn);border-radius:10px;padding:12px 14px;margin:12px 0;background:var(--card)}
.issue.p0{border-left-color:var(--bad)}.issue.done{border-left-color:var(--mute);opacity:.75}.issue.done h3{text-decoration:line-through}.issue h3{margin:0 0 6px}.small{font-size:13px;color:var(--mute)}nav{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}nav a{font-size:13px;padding:3px 9px;border-radius:12px;background:var(--chip);color:var(--acc);text-decoration:none}
"""


def table(head, rows, num_cols=()):
    h = ''.join(f'<th class="{"n" if i in num_cols else ""}">{E(x)}</th>' for i, x in enumerate(head))
    b = ''.join('<tr>' + ''.join(f'<td class="{"n" if i in num_cols else ""}">{x}</td>' for i, x in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


P = []
P.append('<h1>星辰命运轮（老虎机）数值审稿</h1>')
P.append('<p class="lead">黑五 · 星璃 · 数据取自分支 feature/bf-slot-v1-df-20261105 的配置表实值（11-09 现读）；口径沿老虎机现行文档：1 美元＝500 钻，星璃纪念勋章按 $0.048/枚（24 钻）。外显（皮肤、头像框、头衔、纪念卡）不折钱；没有公认单价的道具标「未计价」，不当成零。</p>')
P.append('<nav>' + ''.join(f'<a href="#{a}">{t}</a>' for a, t in [('sum', '一页结论'), ('pool', '主池'), ('box', '宝箱'), ('stage', '累计档'), ('rank', '排行'), ('shop', '兑换商店'),
                                                                          ('fb', '返场内容'), ('bp', '通行证'), ('cum', '累充'), ('daily', '每日任务'), ('buy', '礼包与抢购'), ('issues', '待拍板')]) + '</nav>')

# 一页结论
P.append('<h2 id="sum">一页结论</h2>')
P.append('<div class="kpis">' + ''.join(f'<div class="kpi"><b>{a}</b><span>{b}</span></div>' for a, b in [
    (fmt(pull_usd, 3), '每抽（1 币）主池＋开箱期望价值'),
    (f'{ret_pool:.2f} 倍', f'主池返还率（按主链 {fmt(COIN_PRICE, 4)}/币）'),
    (f'{ret_fx:.2f} 倍', f'福箱同口径返还率（{fmt(FX_PULL, 3)}/把 ÷ {fmt(FX_KEY_PRICE, 4)}/把）'),
    (fmt(coin_full, 3), '每币期望（主池＋累计档摊到 5000 币，不含皮肤）'),
    ('3000 / 5000 币', '普通皮 / 私密皮（固定累计，100% 拿到）'),
    (f'跨服前 20 · {rk["RankCondition"]} 分', '至尊皮只走排行；1 币＝1 分'),
]) + '</div>')
P.append(f'<div class="verdict">单抽价值比福箱低约 {pct(1 - pull_usd / FX_PULL, 1)}，但一枚币比一把钥匙便宜 {pct(1 - COIN_PRICE / FX_KEY_PRICE, 1)}，所以按花的钱算，老虎机主池返还率反而比福箱高约 {pct(ret_pool / ret_fx - 1, 1)}。'
         f'用户 11-06 定稿时看的「同 4000 次材料老虎机比福箱低 16.85%」是按抽数比的，两句话不矛盾：同样抽数拿得少，同样花钱拿得多。'
         f'<br><span class="good">排行前 20 都能直接拿到至尊皮：「魔法女神赫卡忒·高级皮肤」获得即解锁至尊形态（11-09 核于分支 cb811c2ed50，服务端解锁无前置门槛）；头像框、头衔只是套装收集项。</span>本页初稿的「第 2~20 名进阶不了」判断有误，已作废，见末尾。</div>')

# 主池
P.append('<h2 id="pool">1. 主池：13 种结果</h2>')
P.append(f'<p>每次抽奖从 216 条联合结果里随机一条（总权重 {D["pool_total_weight"]:,}），×5 / ×10 只随机一次、奖励和消耗同时放大，所以每币期望不变、波动更大。下表按概率从高到低。</p>')
P.append(table(['结果', '概率', '每次给（×1）', '这一结果价值', '对单抽期望的贡献'],
               [(E(a), pct(b, 4), E(c), fmt(d, 3), fmt(e, 4)) for a, b, c, d, e in pool_rows], (1, 3, 4)))
P.append(f'<div class="verdict">单抽期望 <b>{fmt(pull_usd, 4)}</b>，返还率 <b>{ret_pool:.2f} 倍</b>；福箱 {fmt(FX_PULL, 4)}/把、{ret_fx:.2f} 倍。'
         f'老虎机最大头是万能传奇信物（直接掉 2.70%/抽）和勋章；福箱是加速、技能书多。皮肤在主池里的掉率为零，只走累计档和排行。</div>')

# 宝箱
P.append('<h2 id="box">2. 两个宝箱的箱内概率</h2>')
P.append(table(['宝箱', '箱内物品', '概率', '每箱期望数量'],
               [(E(D['box_3791003']['name']), f"星璃纪念勋章×{x['min']}", pct(int(x['para']) / tw, 1), f"{int(x['min']) * int(x['para']) / tw:.2f}") for x in b3] +
               [(E(D['box_3791005']['name']), f"{E(x['name'])}×{x['min']}", pct(int(x['para']) / tw5, 1), f"{int(x['min']) * int(x['para']) / tw5:g}") for x in b5], (2, 3)))
P.append(f'<div class="verdict">兑换币宝箱每箱平均 {box3_medal:.1f} 枚勋章（{fmt(box3_medal * 0.048, 3)}）；养成资源箱每箱 {fmt(box5, 2)}，技能书 34.5%、信物 0.5%（11-06 用户要求「提技能书、降信物」后的值，已在分支）。</div>')

# 累计档
P.append('<h2 id="stage">3. 累计消耗档（9 档，按实际耗币累计）</h2>')
P.append(table(['累计耗币', '奖励', '材料价值', '到这一档最低需花'],
               [(f'{a:,}', E(b) + ('<span class="tag">外显</span>' if s else ''), fmt(c, 2) if c else '外显不折钱', fmt(a * COIN_PRICE, 0) + ' 起') for a, b, c, s in stage_rows], (0, 2, 3)))
P.append(f'<div class="verdict">九档材料合计 <b>{fmt(stage_usd, 2)}</b>（6150 勋章＋150 养成箱），摊到走满 5000 币，每币多 {fmt(stage_usd / max_stage, 3)}，主池＋累计档合计每币 {fmt(coin_full, 3)}、返还率 {coin_full / COIN_PRICE:.2f} 倍。'
         f'「到这一档最低需花」只按主链 5 币/美元粗算；把 BP、累充、拜访等全来源算进去，用户定稿口径是普通皮最低 $464.85、私密皮 $709.81（不参与末期抢购则 $504.73 / $844.70）。</div>')

# 排行
P.append('<h2 id="rank">4. 排行（至尊皮唯一来源）</h2>')
P.append(f'<p>活动配置为跨服排行，上榜门槛 {rk["RankCondition"]} 分；每次抽奖结果计分 1/1/1，即<b>每消耗 1 币记 1 分</b>（×10 记 10 分），纯比消耗、不看运气。门槛 2500 分 ≈ 主链 {fmt(2500 * COIN_PRICE, 0)}。</p>')
P.append(table(['名次', '奖励', '信物价值', '至尊皮（获得即解锁）', '套装头衔「璀璨冠」'],
               [(f'{a}' if a == b else f'{a}~{b}', E(c), fmt(d, 0), '✓' if s else '—', '有' if t else ('无（不影响至尊皮）' if s else '—')) for a, b, c, d, s, t in rank_rows], (2,)))
P.append('<div class="verdict">「魔法女神赫卡忒·高级皮肤」是自动使用的道具，效果＝直接解锁至尊皮（永久），服务端解锁时不检查前置皮肤，也不检查头像框和头衔。至尊皮配置里列的三件（高级皮肤＋主题头像框＋秘法·璀璨冠）只用于界面上的套装收集进度（0/3～3/3）。所以第 1~20 名都拿到至尊皮；头像框任何人可用 1000 勋章兑换；璀璨冠是第 1 名的专属荣誉，第 2~20 名套装进度会停在 2/3，但皮肤本身不受影响。这和同节日福箱艾琳娜、万圣夜玫瑰、周年凌霜的排行结构一致。<span class="small">（核于分支 feature/bf-slot-v1-df-20261105@cb811c2ed50：道具 5304411 使用效果 22→皮肤 104404；HeroMeta.Skin.UnlockSkin 无门槛；进阶消耗扣除原因无调用点。dev_festival / dev / qa / master 的至尊皮配置相同。）</span></div>')

# 兑换
P.append('<h2 id="shop">5. 兑换商店（21 档，全部花星璃纪念勋章）</h2>')
P.append('<p>原 15 档按福箱结构 1:1 照搬（价格、限购同福箱），另加无限次 1 分钟加速和 5 张返场纪念卡。「每勋章价值」＞ $0.048 说明这一档比标尺划算。</p>')
P.append(table(['商品', '每份', '价格（勋章）', '限购', '每勋章价值', '对标尺 $0.048', '标签'],
               [(E(g), f'×{q:,}', f'{n:,}', '不限' if lim in (0, 9999) else f'{lim:,}', fmt(pm, 4) if pm else '未计价',
                 (f'<span class="good">{pm / 0.048:.2f} 倍</span>' if pm and pm > 0.048 * 1.05 else (f'{pm / 0.048:.2f} 倍' if pm else '—')), E(lb)) for g, q, n, lim, pm, lb, _ in ex_rows], (1, 2, 3, 4, 5)))
fin = [(g, n, lim) for g, q, n, lim, pm, lb, _ in ex_rows if lim not in (0, 9999)]
P.append(f'<div class="verdict">有限货架总价 {sum(n * l for _, n, l in fin):,} 勋章。老虎机每抽出勋章比福箱快约 29%，同价同限购意味着信物（100 勋章限 5、200 勋章限 100）、技能书（20 勋章限 300）、幸运英雄装备宝箱（50 勋章限 300）这几档会比福箱更早被买空——用户 11-06 已接受「照福箱 1:1」，这里只提示，不建议改。</div>')

# 返场
P.append('<h2 id="fb">6. 返场内容</h2>')
P.append('<p>本期返场的是 5 张往期节日纪念卡，都放在兑换商店，花星璃纪念勋章兑换，带「返场纪念卡」标签；已满级的卡会置灰、服务端也拒绝兑换。皮肤（普通 / 私密 / 至尊）、头像框、头衔都是本期新品，不是返场。按勋章标尺折算：150 勋章≈$7.20、300 勋章≈$14.40。</p>')
FB = [('绿茵之星', '世界杯（6 月底～7 月）', '兑换：400 荣耀币 1 张，限 99；另有世界杯福箱、排行', 150, 99, 399, '原币种不同，无现金可比价，<span class="warn">待核</span>'),
      ('远航之歌', '深海节（7 月）', '兑换：400 深海珍珠 1 张，限 99；另有深海转盘、排行、礼包（7/3～16 样本 2115 张/861 人，兑换占 1978 张）', 150, 99, 399, '原币种不同，<span class="warn">待核</span>'),
      ('幻紫魅影', '马戏节（7/31 起）', '马戏福箱兑换：150 马戏勋章 1 张，限 5；另有阶段、排行、登录、拼图、礼包', 150, 5, 82, '同为福箱型勋章、同价同限购 → <b>持平</b>'),
      ('鎏金魅影', '马戏节（7/31 起）', '马戏福箱兑换：300 马戏勋章 1 张，限 1；$49.99 礼包含 3 张、6 个 $99.99 礼包各含 3 张（共 22 张）', 300, 1, 22, '兑换持平；对礼包（$49.99 含 3 张及其他物品，≤$16.66/张）<b>略便宜</b>'),
      ('王后的私局', '尼罗 / 航海改版（8 月）', '兑换：3000 航海货币 1 张，限 3；另有里程碑、礼包', 300, 3, 62, '原币种不同，<span class="warn">待核</span>')]
P.append(table(['纪念卡', '原节日', '当时怎么卖 / 怎么给', '本期价格（勋章）', '折美元', '本期限购', '从零满级需', '和当时比'],
               [(a, b, c, f'{d}', fmt(d * 0.048, 2), f'{e}', f'{f} 张', g) for a, b, c, d, e, f, g in FB], (3, 4, 5, 6)))
P.append(f'<div class="verdict">5 卡买满共 207 张、31,650 勋章（≈{fmt(31650 * 0.048, 0)}）；世界杯和深海两张每张满级要 399 张，本期限购 99 张只能到 19 级，<b>不承诺本期升满</b>。马戏两张对标当时同样的福箱勋章价，是持平；世界杯、深海、尼罗三张原来花的是另一种节日币，没有共同标尺，「贵还是便宜」只能定性——三张都是从 400 / 400 / 3000 原币压到 150 / 150 / 300 勋章。卡本身不折钱，所以不进返还率。</div>')

P.append('<h3>限购核算：坑深、往期已投放量、建议限购（用户：「看看卡的坑深，应该可以 99 的」）</h3>')
P.append('<p>判断规则：限购 ≤ 坑深 − 头部玩家已有张数，就不会出现「买到一半已满级、多出来的卡用不掉」。已满级的卡兑换会被拦截：客户端置灰「已满级」，服务端在扣币前拒绝。这段代码写在通用兑换接口里，对老虎机兑换商店同样生效；但它只拦「已满级」，不拦「差几张满级却一次多买」，所以仍要用头部持有量来核。</p>')
CARDS = [('绿茵之星', 399, '世界杯福箱、兑换（限 99）、排行；全期无硬上限', 99),
         ('远航之歌', 399, '深海转盘、兑换（限 99）、排行、礼包；7/3～16 样本 861 人共 2115 张（人均约 2.5 张）', 99),
         ('幻紫魅影', 82, '马戏福箱阶段/排行、登录、拼图、航海里程碑、礼包、兑换（限 5）', 5),
         ('鎏金魅影', 22, '兑换 1 张＋$49.99 礼包 3 张＋6 个 $99.99 礼包各 3 张，原方案上限合计 22 张＝坑深', 1),
         ('王后的私局', 62, '里程碑 20＋礼包 39＋兑换 3，设计上限 62 张＝坑深', 3)]
# 数仓 11-10 实测（v1090.ods_user_asset，change_type=1 累计获得，2026-06-20 起；卡用掉即升级，累计获得≈已投入张数）：
# asset → (人数, P50, P90, P99, 最高, 已满人数, 买满限购会溢出的人数)，原始结果 cards_holdings_result.txt
HOLD = {'绿茵之星': (2951, 1, 3, 23, 105, 0, 0), '远航之歌': (943, 1, 5, 41, 94, 0, 0), '幻紫魅影': (12031, 2, 6, 15, 92, 2, 5),
        '鎏金魅影': (4470, 1, 2, 3, 23, 1, 1), '王后的私局': (5512, 2, 4, 9, 62, 1, 1)}
ADVICE = {'绿茵之星': '99（确认：最高 105 张，余 294 ≥ 99）', '远航之歌': '99（确认：最高 94 张，余 305 ≥ 99）',
          '幻紫魅影': '5（保持：2 人已满会被拦截；另 3 人差不到 5 张，最多溢出 4 张）',
          '鎏金魅影': '1（保持：1 人已满会被拦截）', '王后的私局': '3（保持：1 人已满会被拦截）'}
P.append(table(['纪念卡', '坑深（从未解锁到满级）', '往期投放渠道 / 上限', '玩家已有：持有人数 · 中位 / P90 / P99 / 最高', '剩余缺口（坑深−最高）', '本期限购（现配）', '建议限购'],
               [(a, f'{b} 张', c, '{:,} 人 · {} / {} / {} / {}'.format(*HOLD[a][:5]), f'{b - min(HOLD[a][4], b)} 张', f'{d}', ADVICE[a]) for a, b, c, d in CARDS], (1, 4, 5)))
P.append('<div class="verdict">数仓已核（11-10）：世界杯、深海两张头部最多只有 105 / 94 张，离 399 满级还差约 300 张，限购 99 不会出现买了用不掉——<b>两张限购 99 确认</b>。另外三张维持原限购：已满级的少数人（幻紫 2 人、鎏金 1 人、王后 1 人）兑换会被满级拦截；幻紫另有 3 人差不到 5 张，一次买满最多溢出 4 张，量很小可接受。满级拦截代码随老虎机 !5230 合入 dev_festival（11-09 leader 裁决：以 !5230 里重放的那份为准，合后关闭 !5172；已写进 !5230 描述）。最终限购：绿茵之星 99、远航之歌 99、幻紫魅影 5、鎏金魅影 1、王后的私局 3。</div>')

# BP
P.append('<h2 id="bp">7. 通行证（20 级，按实际耗币直接计分）</h2>')
P.append(f'<p>1 级要 1 分、之后每级 100 分，满级共 {bp_need:,} 分＝消耗 {bp_need:,} 币。按币计价时，1 币按主池期望 {fmt(pull_usd, 3)} 算（不含累计档，偏保守）。</p>')
bp_rows = []
for t, (c, d, u) in bp_sum.items():
    val = c * pull_usd + d / 500 + u
    price = 9.99 if '9.99' in t else (19.99 if '19.99' in t else None)
    bp_rows.append((t, f'{c}', f'{d:,}' if d else '—', fmt(u, 2), fmt(val, 2), f'{val / price:.2f} 倍' if price else '免费'))
P.append(table(['轨道', '老虎机币', '钻石', '其他已计价材料', '合计价值', '返还率'], bp_rows, (1, 2, 3, 4, 5)))
P.append(f'<div class="verdict">未计价道具（不当零）：{E("、".join(sorted(unpriced_bp)))}。福箱通行证是免费 7 / 高级 35 / 至尊 128 把钥匙、同为 $9.99 / $19.99；老虎机三轨 10 / 44 / 160 币，给量相当、略多。</div>')

# 累充
P.append('<h2 id="cum">8. 老虎机专属累充（10 档，白名单礼包积分，10 分＝$1）</h2>')
acc, rows = 0, []
for i, (usd, c) in enumerate(cum):
    acc += c
    rows.append((fmt(usd, 0), f'{c}', f'{acc:,}', fmt(c * pull_usd, 2), f'{acc / usd:.2f}'))
P.append(table(['累计充值', '本档给币', '累计给币', '本档币价值', '累计每美元多给几币'], rows, (0, 1, 2, 3, 4)))
P.append(f'<div class="verdict">满档 $2,000 累计多给 {acc:,} 币（≈{fmt(acc * pull_usd, 0)} 主池价值），相当于主链每美元 5 币之外再加 {acc / 2000:.2f} 币。福箱累充在 7150 分（≈$715）给到 1400 把钥匙；老虎机在 $700 档累计 {sum(c for u, c in cum if u <= 700)} 币，<span class="warn">同等充值给量明显少于福箱</span>（用户 11-06 已按此定稿）。</div>')

# 每日
P.append('<h2 id="daily">9. 每日收集任务（6 个，按顺序解锁，UTC 每日重置）</h2>')
P.append(table(['顺序', '收集图案', '目标次数', '奖励（勋章）'], [(f'{i + 1}', E(sym[int(s) - 1]), t, f'{m}') for i, (s, t, m) in enumerate(daily)], (0, 2, 3)))
P.append(f'<div class="verdict">每天最多 {daily_medal} 勋章（{fmt(daily_medal * 0.048, 2)}），7 天 {daily_medal * 7} 勋章（{fmt(daily_medal * 7 * 0.048, 2)}），量很小，只起引导每日登录的作用。</div>')

# 礼包
P.append('<h2 id="buy">10. 礼包链与抢购</h2>')
prow = lambda rows: [('每日免费' if not p else fmt(p, 2), f'{c}' if c else '—', f'{d:,}' if d else '—', f'{v}' if v else '—', E(o) or '—', b, f'{c / p:.2f}' if p and c else '—') for p, c, d, v, o, b in rows]
P.append('<h3>主链（每日按顺序买，每天重置）</h3>')
P.append(table(['礼包', '老虎机币', '钻石', 'VIP 点数', '其他', '每日限购', '每美元币数'], prow(chain), (1, 2, 3, 5, 6)))
P.append('<h3>末期抢购（12-05～06）</h3>')
P.append(table(['礼包', '老虎机币', '钻石', 'VIP 点数', '其他', '限购', '每美元币数'], prow(flash), (1, 2, 3, 5, 6)))
P.append('<div class="verdict">主链付费五档都是每美元约 5 币＋500 钻＋VIP，线性一致；末档美酒礼包不给币。末期抢购每美元约 6 币、钻石多 25%（比主链同价多给 20% 币）。用户定稿口径：含抢购的普通皮全来源最低 $464.85、私密皮 $709.81。</div>')

# 待拍板
P.append('<h2 id="issues">11. 我认为需要用户拍板的点</h2>')
ISS = [
    ('done', '【已作废】至尊皮第 2~20 名进阶不了', '初稿按配置里「三件集齐才进阶」的写法判断第 2~20 名缺璀璨冠头衔、进阶不了。核实后不成立：「魔法女神赫卡忒·高级皮肤」获得即自动解锁至尊皮，服务端无前置门槛；三件只是套装收集展示。',
     '无需改动。核于分支 feature/bf-slot-v1-df-20261105@cb811c2ed50（dev_festival / dev / qa / master 同）。若希望第 2~20 名的套装收集也能集满，可以另议把璀璨冠也发给前 20，但会稀释第 1 名的专属头衔，不推荐。'),
    ('', '排行是纯消耗比拼、跨服前 20', '计分 1/1/1，1 币 1 分，和运气无关；门槛 2500 分≈主链 $499。跨服只有 20 个至尊名额。',
     '推荐保持：至尊定位就是最顶部稀缺。只需确认运营口径是「跨服」而不是「本服」（早期方案写的是本服前 20）。'),
    ('', '返场卡限购与价格', '世界杯 / 深海两张限购 99、单价 150 勋章，买满 99 张≈$713 等值勋章，但仍只到 19 级；马戏、尼罗三张数量少。',
     '推荐保持 150 / 300 勋章、限购 99 / 99 / 5 / 1 / 3。若想让返场更「稀缺」，可把前两张限购降到 50，其余不动。'),
    ('', '累充给量明显低于福箱', f'同样约 $700 充值，福箱累充给 1400 把钥匙，老虎机给 {sum(c for u, c in cum if u <= 700)} 币。',
     '用户 11-06 已定稿接受，推荐保持；只在这里提示对比结果。'),
    ('', '兑换商店照搬福箱，但勋章产出快 29%', '高价值货架（信物、技能书、幸运英雄装备宝箱）会更早被买空；买空后只剩 1 勋章换 1 分钟加速（低于标尺）。',
     '推荐保持（用户已定 1:1 照福箱）。'),
]
for sev, t, why, rec in ISS:
    P.append(f'<div class="issue {sev}"><h3>{"" if sev == "done" else "【确认】"}{E(t)}</h3><p>{why}</p><p>{rec}</p></div>')
P.append('<p class="small">数据来源：分支 feature/bf-slot-v1-df-20261105（本地 WT 已核数值与基座 cb811c2e 一致，本人只改了名称 / 图标 / 底图）；价值标尺和福箱对比取自老虎机现行文档《宝箱展开与福箱完整对比》《用户定稿 11-06》《返场纪念卡说明》。'
         '复算：tools/extract_slot_numbers.py → tools/build_review_html.py。</p>')

doc = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
       f'<title>星辰命运轮数值审稿</title><style>{CSS}</style></head><body><main>' + '\n'.join(P) + '</main></body></html>')
import re; bad=re.findall(r".{40}$0.00(?![0-9]*[1-9]).{10}", doc); print("ZERO", bad[:5])
open(OUT, 'w', encoding='utf-8').write(doc)
print('ok', OUT, 'pull', round(pull_usd, 5), 'ret', round(ret_pool, 3), 'fx', round(ret_fx, 3), 'stage', round(stage_usd, 2), 'box5', box5, 'cum', acc)
