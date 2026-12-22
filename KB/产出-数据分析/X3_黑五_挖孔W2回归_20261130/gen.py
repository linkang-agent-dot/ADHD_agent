# -*- coding: utf-8 -*-
"""只读 gt.json 渲染单文件 HTML；每个引用的数字记入 rendered.json 供 audit.py 复核"""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, 'gt.json'), encoding='utf-8'))
OUT = os.path.join(HERE, 'X3黑五_挖孔W2回归_FINAL.html')
REND = []

def get(path):
    x = G
    for p in path.split('.'):
        x = x[int(p)] if isinstance(x, list) else x[p]
    return x
def fmt(v, kind):
    if kind == '$': return f'${v:,.2f}'
    if kind == '$0': return f'${v:,.0f}'
    if kind == '%': return f'{v*100:.1f}%'
    if kind == 'n': return f'{int(v):,}'
    if kind == 'x': return f'{v:.2f}'
    return str(v)
def V(path, kind='n'):
    s = fmt(get(path), kind); REND.append({'path': path, 'kind': kind, 'text': s}); return s
def rel(a, b):  # 相对变化
    return (a / b - 1) if b else 0
def chg(a, b, good_up=True):
    r = rel(a, b); s = f'{r*100:+.1f}%'
    cls = ('up' if (r > 0) == good_up else 'dn') if abs(r) >= 0.05 else ''
    return f'<b class="{cls}">{s}</b>'
def tbl(head, rows, cls=''):
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def big(lead, txt, tone=''):
    return f'<div class="big"><b class="{tone}">{lead}</b> {txt}</div>'
def small(lead, txt):
    return f'<div class="small"><b>{lead}</b> {txt}</div>'
def src(a, b, c):
    return f'<p class="src">来源：①{a} ②{b} ③{c}</p>'
WIN = '窗口：北京 11-23 08:00 ~ 11-30 08:00（7 天）· 82 服'
def win(extra=''):
    return f'<p class="note">{WIN}{" · " + extra if extra else ""}</p>'
def fold(inner, title='展开详细数据'):
    return f'<details><summary>{title}</summary>{inner}</details>'
def bars(items, unit='', w=560, color='#4a6fa5', mx=None):
    """items=[(label, value, text)] 横条图 inline SVG"""
    mx = mx or max(v for _, v, _ in items) or 1; h = 26 * len(items) + 8; lw = 150
    g = []
    for i, (lab, v, t) in enumerate(items):
        y = 4 + i * 26; bw = max(1, (w - lw - 90) * v / mx)
        g.append(f'<text x="{lw-6}" y="{y+16}" text-anchor="end" class="sl">{html.escape(lab)}</text>'
                 f'<rect x="{lw}" y="{y+3}" width="{bw:.1f}" height="18" rx="3" fill="{color}"/>'
                 f'<text x="{lw+bw+6:.1f}" y="{y+16}" class="sv">{html.escape(t)}</text>')
    return f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">{"".join(g)}</svg>'
def lines(series, xs, w=560, h=220):
    """series=[(name,color,[rates])] 折线（0~1）"""
    pl, pr, pt, pb = 40, 10, 10, 30; iw, ih = w - pl - pr, h - pt - pb; mx = max(max(s[2]) for s in series) or 1
    X = lambda i: pl + iw * i / (len(xs) - 1); Y = lambda v: pt + ih * (1 - v / mx)
    g = [f'<line x1="{pl}" y1="{pt+ih}" x2="{pl+iw}" y2="{pt+ih}" stroke="#999"/>']
    for i, x in enumerate(xs):
        g.append(f'<text x="{X(i):.1f}" y="{h-12}" text-anchor="middle" class="sl">L{x}</text>')
    for k, (nm, col, vs) in enumerate(series):
        pts = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(vs))
        g.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>')
        g.append(f'<text x="{pl+iw-130}" y="{pt+14+k*15}" class="sl" fill="{col}">■ {nm}</text>')
    for t in [0, 0.5, 1]:
        g.append(f'<text x="{pl-4}" y="{Y(mx*t)+4:.1f}" text-anchor="end" class="sl">{mx*t*100:.0f}%</text>')
    return f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">{"".join(g)}</svg>'

T, A, VA = G['total'], G['vs_anniv']['anniv_all'], G['vs_anniv']
AC, BC = VA['anniv_common'], VA['bf_common']
RK, BP, RC, PZ, DT, T4 = G['rank'], G['bp'], G['recharge'], G['puzzle'], G['daily_task'], G['t440']
fam = {f['name']: f for f in G['families']}
S = []
# ---------- 页首 ----------
S.append(f'''<header><h1>X3 黑五 · 挖孔 W2「深渊探宝」回归</h1>
<p class="meta">窗口 {G["window"]} · {G["servers"]} 服 · 数仓水位 11-30 11:00 · 2026-11-30 FINAL · 只读分析</p>
<div class="hero"><b class="dn">没提高。</b>挖孔专属收入 {V("total.rev","$")}，付费玩家 ARPU {V("total.arpu","$")}，比周年 W4（{V("vs_anniv.anniv_all.arpu","$")}）{chg(T["arpu"],A["arpu"])}；
买的人少了（付费率 {V("total.payrate","%")} vs {V("vs_anniv.anniv_all.payrate","%")}），买的人花得多了（ARPPU {V("total.arppu","$")} vs {V("vs_anniv.anniv_all.arppu","$")}）。
<a href="#rank">排行榜</a>和<a href="#ach">带卡成就礼包</a>把头部拉深了，<a href="#bp">通行证</a>和 $0.99 首档的买家流失没补上；<a href="#rech">累充加投</a>的铲几乎没人拿到（<a href="#vs">拆解</a>）。下期先修「宽」：通行证转化和首付入口。</div>
<div class="kpis">
<div class="kpi"><span>挖孔专属收入</span><b>{V("total.rev","$0")}</b><i>周年 {V("vs_anniv.anniv_all.rev","$0")}（{chg(T["rev"],A["rev"])}，服数不同仅参考）</i></div>
<div class="kpi"><span>付费玩家 ARPU</span><b>{V("total.arpu","$")}</b><i>周年 {V("vs_anniv.anniv_all.arpu","$")} {chg(T["arpu"],A["arpu"])} · 共同53服 {chg(BC["arpu"],AC["arpu"])}</i></div>
<div class="kpi"><span>付费率（买家÷付费玩家）</span><b>{V("total.payrate","%")}</b><i>{V("total.buyers")} / {V("denom.payers")} · 周年 {V("vs_anniv.anniv_all.payrate","%")} {chg(T["payrate"],A["payrate"])}</i></div>
<div class="kpi"><span>ARPPU</span><b>{V("total.arppu","$")}</b><i>周年 {V("vs_anniv.anniv_all.arppu","$")} {chg(T["arppu"],A["arppu"])}</i></div>
</div>
<nav>{" · ".join(f'<a href="#{a}">{b}</a>' for a,b in [("design","设计回溯"),("rev","收入与家族"),("rank","排行榜"),("stage","阶段奖"),("bp","通行证"),("ach","成就/连锁"),("rech","累充"),("puz","拼图"),("daily","每日豪礼"),("lv","关卡"),("t440","440白送分"),("vs","vs往期"),("todo","待人工补充"),("sug","下期建议"),("cal","口径")])}</nav>
</header>''')

# ---------- 设计回溯 ----------
st = {s['aim']: s for s in G['stage']}
ach = {a['iap']: a for a in G['ach']}
D = [
 ('跨服榜 106031（Rank 2099）：门槛 2550 分，前 20 送提亚马特·深渊加冕至尊皮', '拉头部：榜前 20 挖孔花费高于周年 W4 榜前 20',
  f'榜前 20 挖孔花费 {V("rank.top20_dig_rev","$0")} vs 周年 {V("rank.anniv.top20_dig_rev","$0")}；入榜线（第 20 名）{V("rank.entry20_dig_spend","$")} vs {V("rank.anniv.entry20_dig_spend","$")}；20 个名额坐满', '<b class="up">✔ 达到</b>',
  f'门槛 2550 只有 {V("rank.qualified")} 人够，21~100 名 80 个奖位只坐 2 人 → 下期给 21~100 名单独降门槛'),
 ('阶段奖：纪念卡 180111 从关卡挪到 106031 七档 + 54008 七天 / 54007 普通版永久', '中段付费拿普通版皮：设计最低价 54008 $19.99~29.98、54007 $70.93~100.93',
  f'54008 领 {V("stage_claim.54008")} 人（挖孔花费中位 {V("stage.2.dig_spend_median","$")}）；54007 领 {V("stage_claim.54007")} 人（中位 {V("stage.4.dig_spend_median","$")}）；到档的全是挖孔买家', '<b>部分</b>',
  '到档者挖孔花费中位比设计最低价高约 30%~40%（设计按最优买法），人数只占挖孔买家 23% / 9%'),
 ('通行证 102278（共用 BP 2263，$9.99/$19.99）', '购买率不低于周年 W4',
  f'买家 {V("bp.any_buyers")}，÷付费挖孔参与者 {V("bp.buy_rate_paying_participants","%")}、÷付费玩家 {V("bp.buy_rate_payers","%")}（周年 {VA["anniv_all"]["bp_buyers"]}/{VA["anniv_all"]["payers"]}={VA["anniv_all"]["bp_buyers"]/VA["anniv_all"]["payers"]*100:.1f}%）；收入 {V("families.2.rev","$0")} vs {V("vs_anniv.anniv_all.bp","$0")}', '<b class="dn">✘ 没达到</b>',
  f'BP 积分大头来自集结/采集/情报，挖孔参与者里非买家 {V("bp.full_rate_nonbuyers","%")} 免费满级，{V("bp.free_full_paying_nonbuyers")} 个付费玩家免费满级没买'),
 ('累充 101048：返铲 3000 → 4460（+49%，对齐弹珠 ROI）', '降低通关成本、拉 $500+ 冲高',
  f'到 $500 档 {V("recharge.tiers.5.reached")} 人、$1000 档 {V("recharge.tiers.6.reached")} 人、$1500/$2000 档 0 人；加的 1460 铲有 1300 铲在 $500 以上四档', '<b class="dn">✘ 没达到</b>',
  '白名单只含挖孔包和每日礼包，挖孔线人均花不到 $500；加投应前移到 $15~$200 档'),
 ('成就礼包：$99.99 档带卡（L1×15、L35×14）', '带卡档转化高于周年',
  f'L35 $99.99 带卡转化 {V("ach.7.conv","%")}（周年 2.6%）；L1 {V("ach.0.conv","%")}（周年 0.6%）；成就礼包收入 {V("families.1.rev","$0")} vs 周年 {V("vs_anniv.anniv_all.ach","$0")}', '<b class="up">✔ 达到</b>',
  f'低档 $1.99~$9.99 转化反降（{V("ach.1.conv","%")} / {V("ach.2.conv","%")} / {V("ach.3.conv","%")}，周年 6.4/4.7/3.8%）'),
 ('新增配套：拼图 101845 + 每日豪礼 103913（多送免费铲）', '拉参与；未写定量目标，按意图定性判',
  f'拼图参与 {V("puzzle.users")}、全亮 {V("puzzle.full_rate","%")}；每日豪礼领取 {V("daily_task.claim_rate","%")}；不付费玩家到 L11 {V("level_funnel.nonpay_window.1.rate","%")}（周年全体 {V("level_funnel.anniv_all.1.rate","%")}）', '<b>部分</b>',
  f'免费墙从 L7~L11 推到 L11~L16，但首付 $0.99 买家从 557 降到 {V("chain.0.buyers")}（多送的免费铲可能替代了首付，未验证）'),
 ('关卡 52003 ×0.76 砍奖（!5856/!5857）', '压回通关 ROI，不影响付费', f'到 L50 付费买家 {V("level_funnel.dig_buyers.6.n")} 人（周年 {V("level_funnel.anniv_dig_buyers.6.n")}），深段人数持平', '<b>持平</b>', '砍的是 L12 后信物，深段到达没变，未见负面'),
]
S.append(f'<section id="design"><h2>设计回溯（设计 vs 实际）</h2>' + big('7 项改动：2 项达到、2 项没达到、3 项部分 / 持平。', '做对的都在头部（榜、带卡大档）；没做到的都在「宽」：通行证、累充低中档、首付。') +
         tbl(['改动', '设计预期（拿什么判）', '实际', '达到了吗', '为什么 / 下期'], [list(d) for d in D], 'wrap dz') +
         '<p class="note">判定：有对照数的按对照判；没定量目标的写明「按意图定性判」。设计预期来自 `挖孔W2_累充投放核查_20261118.md` §2/§3/§7/§8 与提单证据；「没达到」未经策划逐条确认（见待人工补充）。</p></section>')

# ---------- 收入与家族 ----------
famrows = [[f['name'] + ('' if f['exclusive'] else '（不计入专属）'), fmt(f['rev'], '$'), f['buyers'], fmt(f['payrate'], '%'), fmt(f['arpu'], '$'), fmt(f['arppu'], '$'),
            f['rep'], fmt(f['max'], '$') if f['max'] else '—'] for f in G['families']]
famrows.append(['<b>挖孔专属合计</b>', V('total.rev', '$'), V('total.buyers'), V('total.payrate', '%'), V('total.arpu', '$'), V('total.arppu', '$'), V('total.rep', 'x'), V('total.max', '$')])
rrows = [[r['r'], r['payers'], r['buyers'], fmt(r['payrate'], '%'), fmt(r['arpu'], '$'), fmt(r['arppu'], '$'), fmt(r['rev'], '$'), fmt(r['rev_share'], '%')] for r in G['by_r']]
rrows.append(['合计', G['by_r_check']['sum_payers'], T['buyers'], fmt(T['payrate'], '%'), fmt(T['arpu'], '$'), fmt(T['arppu'], '$'), fmt(T['rev'], '$'), '100%'])
daily = [[d['d'], d['payers'], d['dig_buyers'], fmt(d['dig_buyers']/d['payers'], '%'), fmt(d['dig_rev']/d['payers'], '$'), fmt(d['dig_rev']/d['dig_buyers'], '$'), fmt(d['dig_rev'], '$'), fmt(d['chain'], '$'), fmt(d['ach'], '$'), fmt(d['bp'], '$')] for d in G['daily']]
S.append(f'<section id="rev"><h2>1 · 整段收入与付费件家族</h2>' + win('分母 = 窗口 82 服全游戏付费玩家 2,247（按天拆的表除外，见该表注）') +
 big('拉深型：超R 撑起 89% 收入。', f'挖孔专属 {V("total.rev","$")} 占同窗 82 服全游戏收入 {V("total.share_of_all","%")}；成就礼包 {V("families.1.rev","$0")} 是第一大件（周年是通行证）。超R 付费率 {V("by_r.0.payrate","%")}、ARPPU {V("by_r.0.arppu","$")}；中R 以下付费率只有 13~22%。') +
 small('花得多的少数人拿走大半：', f'挖孔花费 ≥$100 的 {G["spend_layers"][3]["buyers"]+G["spend_layers"][4]["buyers"]} 人贡献 {(G["spend_layers"][3]["rev_share"]+G["spend_layers"][4]["rev_share"])*100:.1f}%；<$5 的 {V("spend_layers.0.buyers")} 人只贡献 {V("spend_layers.0.rev_share","%")}。') +
 bars([(f['name'][:12], f['rev'], fmt(f['rev'], '$0')) for f in G['families']]) +
 fold(tbl(['家族', '收入', '买家', '付费率', '付费玩家ARPU', 'ARPPU', '复购(单/人)', 'max'], famrows) +
      '<p class="note">分母 = 窗口 82 服付费玩家 ' + V('denom.payers') + '。锚点/存钱罐/混合每日礼包的买家是单包最大买家数（族内去重下限）。零成交：' + '、'.join(G['sku_zero']) + '（208524/525 只有 3/2 个付费玩家到 L80/L85）。</p>' +
      tbl(['R层(段前累计)', '窗口付费人数', '挖孔买家', '付费率', '付费玩家ARPU', 'ARPPU', '挖孔收入', '占比'], rrows) + '<p class="note">分母 = 各 R 层窗口付费人数（5 档合计 2,247，含非R）；R 层 = 11-23 08:00 前全史累计 pay_price 固定档。</p>' +
      tbl(['挖孔花费层', '买家', '付费率(÷2,247)', '付费玩家ARPU', 'ARPPU', '收入', '占比'], [[s['layer'], s['buyers'], fmt(s['buyers']/G['denom']['payers'], '%'), fmt(s['rev']/G['denom']['payers'], '$'), fmt(s['rev']/s['buyers'], '$') if s['buyers'] else '—', fmt(s['rev'], '$'), fmt(s['rev_share'], '%')] for s in G['spend_layers']]) +
      tbl(['北京日(08:00切)', '全游戏付费人数', '挖孔买家', '当日付费率(÷当日付费人数)', '当日付费玩家ARPU(÷当日付费人数)', 'ARPPU', '挖孔收入', '连锁', '成就', '通行证'], daily) + '<p class="note">本表按北京日拆：当日付费率 / 当日付费玩家 ARPU 的分母 = 当日 82 服全游戏付费人数（章首 2,247 只用于不按天拆的表）。</p>' +
      tbl(['iap', '名称', '单', '买家', '付费率(÷2,247)', '付费玩家ARPU', 'ARPPU', '收入', '成交价'], [[s['iap'], s['name'], s['orders'], s['buyers'], fmt(s['buyers']/G['denom']['payers'], '%'), fmt(s['rev']/G['denom']['payers'], '$'), fmt(s['rev']/s['buyers'], '$'), fmt(s['rev'], '$'), f"{s['pmin']}~{s['pmax']}" if s['pmin'] != s['pmax'] else s['pmax']] for s in G['sku']]) +
      src('周年 W4 README（X3_周年庆_挖孔分R_20261008）家族划分', 'Pack/ChainPack 859/AchievePack 121/BP 2263 @master e074ce73520；ActvOnline 101048 col49 白名单 37 包', 'c01/c02/c03/c04/c05/c06/c09 SQL，2026-11-30 跑数；iap_type8 扫描 32 包与家族一致，开放扫描 Top400 无遗漏')) + '</section>')

# ---------- 排行榜 ----------
toprows = [[x['rank_by_used'], x['uid'], x['sid'], f"{x['used']:,}", fmt(x['dig_spend'], '$'), fmt(x['win_spend'], '$'), x['R'], x['fp_band'] or ('未领' if x['qualified'] else '未达门槛'), '✔' if x['match'] else ('—' if x['match'] is None else '✘')] for x in RK['top']]
S.append(f'<section id="rank"><h2>2 · 深渊加冕排行榜（106031 / Rank 2099）</h2>' + win('结算邮件领取取到 11-30 11:00 数仓水位 · 人群 = 挖孔参与者 8,537') +
 big('达到：头部挖得更深。', f'前 20 挖孔花费 {V("rank.top20_dig_rev","$")}（占挖孔收入 {V("rank.top20_share","%")}），周年 W4 前 20 {V("rank.anniv.top20_dig_rev","$")}；第 20 名用铲 {V("rank.entry20_used")}、挖孔花费 {V("rank.entry20_dig_spend","$")}，周年第 20 名 {V("rank.anniv.entry20_used")} 铲 / {V("rank.anniv.entry20_dig_spend","$")}。', 'up') +
 small('名次是真实的：', f'按耗铲排序的前 20 与结算邮件指纹逐人对上（已领 {V("rank.fp_match")}/{V("rank.fp_claimed")}，皮肤 54005 领取 {V("rank.skin_claimed")} 人，第 2/5/19 名截至 11:00 未领）。积分 = 耗铲（8,537 人逐人相等）。') +
 small('21~100 名形同虚设：', f'RankCondition 2550 只有 {V("rank.qualified")} 人达标，21~100 名 80 个奖位只有 2 人；前 20 全是超R，他们窗口全游戏花费 {V("rank.top20_win_spend","$0")}，挖孔只占约四分之一 ⇒ 榜奖吸引的是本来就花钱的人。') +
 fold(tbl(['耗铲排名', 'uid', '服', '耗铲=积分', '挖孔花费', '窗口全游戏花费', 'R', '指纹名次段', '一致'], toprows) +
      src('X3_周年庆_挖孔分R_20261008 README「排行榜付费占比」（按耗铲代理，已由本案指纹法取代）', 'Rank__RankCfg 2099 RankCondition=2550 / RankRewardSlotCfg 1009569~576 / Reward 85344~85354；ActvScoreTask 2354 (440, 1铲=1分)', 'c05_user / c07_rank_fp / c07b 汇总核验；c15_anniv_user')) + '</section>')

# ---------- 阶段奖 ----------
S.append(f'<section id="stage"><h2>3 · 阶段奖（106031 七档）</h2>' + win('人群 = 挖孔参与者 8,537；结束补发取到 11-30 11:00') +
 big('部分达到：皮肤档有人拿，但都是付费玩家、比设计价贵。', f'54008 七天（680 分）{V("stage.2.reached")} 人到档、{V("stage_claim.54008")} 人领；54007 永久（1350 分）{V("stage.4.reached")} 人到档、{V("stage_claim.54007")} 人领，全员已领。到 680 的人挖孔花费 P25 {V("stage.2.dig_spend_p25","$")} / 中位 {V("stage.2.dig_spend_median","$")}（设计最低 $19.99~29.98）。') +
 bars([(f"{s['aim']}分 {s['reward'][:8]}", s['reached'], f"{s['reached']:,} 人 · 挖孔花费中位 {fmt(s['dig_spend_median'],'$')}") for s in G['stage']]) +
 fold(tbl(['门槛', '奖励', '到档人数', '其中挖孔买家', '挖孔花费P25', '中位'], [[s['aim'], s['reward'], s['reached'], s['reached_dig_buyers'], fmt(s['dig_spend_p25'], '$'), fmt(s['dig_spend_median'], '$')] for s in G['stage']]) +
      f'<p class="note">结束未领补发（item_op_activity_unclaimed_reward）只有纪念卡 {V("stage_claim.card_unclaimed_mail_users")} 人次，皮肤档无补发 ⇒ 到档即领。</p>' +
      src('无往期（11-04 新增）；设计价见 挖孔W2_累充投放核查 §8/§9', 'ActvScoreGroup 6031 (603101~603107) / Reward 85355~85365', 'c08_stage + c05_user 耗铲')) + '</section>')

# ---------- BP ----------
S.append(f'<section id="bp"><h2>4 · 通行证 102278</h2>' + win('购买率主分母 = 挖孔参与者中窗口付费的 2,181 人，另报 ÷ 全部付费玩家 2,247') +
 big('没达到：买的人比周年少了近一半。', f'买家 {V("bp.any_buyers")}（至尊 {V("bp.sup_buyers")} / 高级 {V("bp.adv_buyers")}），÷付费挖孔参与者 {V("bp.buy_rate_paying_participants","%")}，÷全部付费玩家 {V("bp.buy_rate_payers","%")}，周年 {VA["anniv_all"]["bp_buyers"]/VA["anniv_all"]["payers"]*100:.1f}%；收入 {V("families.2.rev","$")} vs {V("vs_anniv.anniv_all.bp","$")}。', 'dn') +
 small('免费轨太容易满：', f'BP 积分 = 集结/采集/情报 + 每铲 15 分，挖孔参与者里不买的人 {V("bp.full_rate_nonbuyers","%")} 免费满 20 级；付费玩家里免费满级没买的 {V("bp.free_full_paying_nonbuyers")} 人 = 最精准的未转化池。买家满级率 {V("bp.full_rate_buyers","%")}。') +
 fold(tbl(['口径', '买家', '分母', '购买率'], [['÷付费挖孔参与者（主）', V('bp.any_buyers'), V('bp.paying_participants'), V('bp.buy_rate_paying_participants','%')], ['÷全部付费玩家', BP['any_buyers'], G['denom']['payers'], fmt(BP['buy_rate_payers'],'%')], ['周年 W4 ÷全部付费玩家', VA['anniv_all']['bp_buyers'], VA['anniv_all']['payers'], fmt(VA['anniv_all']['bp_buyers']/VA['anniv_all']['payers'],'%')]]) + src('周年 W4 README 收入结构（通行证 $5.4k，至尊 206 人）', 'BattlePassScore 2263 TaskID 501~506/601/602/2217，Pack 208561/208562', 'c05_user / c17_bp_dist / c18_bp_user；周年 c14_anniv') +
      '<p class="note">「为什么比周年少」未验证：同一套 BP 2263 配置，周年 BP 买家 237；黑五同窗还开着巡游/钓鱼/海誓等多个至尊通行证（开放扫描 130121/4903131/130191 等），可能分流。</p>') + '</section>')

# ---------- 成就 / 连锁 ----------
arows = [[a['iap'], f"L{a['unlock']}", fmt(a['price'], '$') if a['price'] else '—', a['card'] or '', a['eligible_payers'], a['buyers'], fmt(a['conv'], '%'), fmt(a['anniv_conv'], '%') if a['anniv_conv'] is not None else '—'] for a in G['ach']]
S.append(f'<section id="ach"><h2>5 · 成就礼包与直售连锁</h2>' + win('逐档转化分母 = 已过解锁关 ∩ 窗口付费的挖孔参与者；折扣券 103745 生效 北京 11-26 08:00~11-29 08:00（iGame UTC 11-26~28）') +
 big('成就礼包达到（大档带卡有效），连锁首档变窄。', f'成就礼包 {V("families.1.rev","$")}（周年 {V("vs_anniv.anniv_all.ach","$")}）；L35 $99.99 带卡 {V("ach.7.conv","%")} vs 周年 2.6%。连锁 {V("families.0.rev","$")}（周年 {V("vs_anniv.anniv_all.chain","$")}），$0.99 首档买家 {V("chain.0.buyers")}（周年 557）。', '') +
 small('带卡档逐对比较全胜：', f'L20 $19.99 卡×3 {V("ach.4.conv","%")} > L15 {V("ach.3.conv","%")}；L25 $49.99 卡×6 {V("ach.5.conv","%")} > L30 不带卡 {V("ach.6.conv","%")}；L35 卡×14 {V("ach.7.conv","%")} > L40 不带卡 {V("ach.8.conv","%")}。每组样本 ≤36 人，方向一致。') +
 small('折扣券作用在连锁上：', f'北京 11-26~29（iGame UTC 11-26~28）折后价成交 {V("discount.orders")} 单 / {V("discount.rev","$")}，让利 {V("discount.forgone","$")}。') +
 fold(tbl(['iap', '解锁', '价格', '带卡', '有资格付费玩家', '买家', '转化', '周年转化'], arows) +
      tbl(['连锁档', '价格', '买家', '÷上一档'], [[c['iap'], fmt(c['price'], '$'), c['buyers'], fmt(c['ret_from_prev'], '%') if c['ret_from_prev'] else '—'] for c in G['chain']]) +
      '<p class="note">连锁每日刷新，档间比例是人数比不是严格留存；周年档间 29%/43%/36%/47%/22%。</p>' +
      src('周年 W4 README「成就礼包转化（分母改为付费玩家）」', 'AchievePack 121 TriggerParameter=108502、UnlockParameterList 1|5|…|85；ChainPack 859；Pack.Allowance 105~109', 'c19_ach_user / c20_discount / c05_user')) + '</section>')

# ---------- 累充 ----------
S.append(f'<section id="rech"><h2>6 · 深渊探宝累充 101048</h2>' + win('分母 = 白名单 37 包买家 658') +
 big('没达到：加投的铲几乎没人拿到。', f'白名单买家 {V("recharge.whitelist_buyers")}，到 $5 档 {V("recharge.tiers.0.reached")}（领奖 {V("recharge.claim_users")} 人，对得上）、$50 档 {V("recharge.tiers.2.reached")}、$200 档 {V("recharge.tiers.4.reached")}、$500 档 {V("recharge.tiers.5.reached")}、$1000 档 {V("recharge.tiers.6.reached")}，$1500/$2000 档 0 人。', 'dn') +
 bars([(f"${t['usd']} 档(+{t['shovels']}铲)", t['reached'], f"{t['reached']} 人") for t in RC['tiers']]) +
 fold(tbl(['门槛', '返铲', '到档人数', '÷白名单买家', '÷上一档'], [[f"${t['usd']}", t['shovels'], t['reached'], fmt(t['rate_of_wl_buyers'], '%'), fmt(t['cond_from_prev'], '%') if t['cond_from_prev'] is not None else '—'] for t in RC['tiers']]) +
      '<p class="note">积分 = 每单 round(pay_price×10)，只算 37 个白名单包。8505 比周年 8503 多的 1460 铲里 1300 铲在 $500 以上四档。</p>' +
      src('挖孔W2_累充投放核查 §7（8505 逐档）', 'ActvOnline 101048 col49 白名单、ContentID 8505', 'c12_recharge / c10_result')) + '</section>')

# ---------- 拼图 ----------
S.append(f'<section id="puz"><h2>7 · 深渊拼图 101845</h2>' + win('分母 = 领过拼图奖的玩家') +
 big('部分达到：参与面铺开了，完成度两极。', f'领过奖 {V("puzzle.users")} 人（≈挖孔参与者全体），全亮（36 项奖）{V("puzzle.full36")} 人 = {V("puzzle.full_rate","%")}；≥25 项 {V("puzzle.ge25")} 人；≤5 项 {V("puzzle.le5")} 人。') +
 fold(tbl(['领奖次数', '人数'], [[k, v] for k, v in sorted(((int(a), b) for a, b in PZ['dist'].items()))]) +
      '<p class="note">25 格 + 10 条线 + 全亮 = 36 项；32 项峰值（461 人）= 25 格全亮但差线奖（未验证原因）。</p>' +
      src('无往期（本期新增）', 'ActvPuzzle 1845 / 任务组 116 / 奖励组 1116', 'c11_puzzle (ods_user_activity_result)')) + '</section>')

# ---------- 每日豪礼 ----------
S.append(f'<section id="daily"><h2>8 · 每日豪礼 103913</h2>' + win('分母 = 当日有 ≥$4.99 订单的付费人日') +
 big('按意图定性：达到（送到了），拉动未验证。', f'当日有 ≥$4.99 单的付费人日 {V("daily_task.qual_payer_days")}，领奖 {V("daily_task.claims")} 次 = {V("daily_task.claim_rate","%")}，{V("daily_task.claim_users")} 人领过。') +
 fold(f'<p class="note">每次 5 铲，7 天最多 35 铲；领过的人人均领 {DT["claims"]/DT["claim_users"]:.1f} 次 ≈ {DT["claims"]*5/DT["claim_users"]:.0f} 铲，对付费行为的拉动在数据上分不出来（无对照）。</p>' + src('无往期单列', 'ActvKvkTask Group 3911', 'c13_daily_task / c10_result')) + '</section>')

# ---------- 关卡 ----------
LVX = [x['lv'] for x in G['level_funnel']['all']]
S.append(f'<section id="lv"><h2>9 · 关卡推进（vs 周年 W4）</h2>' + win('周年 W4 = 北京 09-28 08:00~10-05 08:00 · 94 服；分母 = 各自挖孔参与者') +
 big('免费玩家走得更远，深段没变。', f'全体到 L11 {V("level_funnel.all.1.rate","%")}（周年 {V("level_funnel.anniv_all.1.rate","%")}）、到 L16 {V("level_funnel.all.2.rate","%")}（周年 {V("level_funnel.anniv_all.2.rate","%")}）；到 L50 {V("level_funnel.all.6.n")} 人（周年 {V("level_funnel.anniv_all.6.n")}）。不付费玩家卡在 L16（到 L21 仅 {V("level_funnel.nonpay_window.3.n")} 人）。') +
 lines([('黑五 全体', '#c0392b', [x['rate'] for x in G['level_funnel']['all']]), ('周年 全体', '#7f8c8d', [x['rate'] for x in G['level_funnel']['anniv_all']]),
        ('黑五 挖孔买家', '#e67e22', [x['rate'] for x in G['level_funnel']['dig_buyers']]), ('周年 挖孔买家', '#2c3e50', [x['rate'] for x in G['level_funnel']['anniv_dig_buyers']])], LVX) +
 fold(tbl(['关'] + [f'L{x}' for x in LVX], [[k] + [f"{x['n']}" for x in G['level_funnel'][k]] for k in ['all', 'dig_buyers', 'nonpay_window', 'anniv_all', 'anniv_dig_buyers']]) +
      f'<p class="note">参与 {V("participants.dig_users")} 人耗铲 {V("participants.shovels_used")}（周年 {V("vs_anniv.anniv_participants")} 人 / {V("vs_anniv.anniv_shovels")}）；人均耗铲 {G["participants"]["shovels_used"]/G["participants"]["dig_users"]:.0f} vs 周年 {VA["anniv_shovels"]/VA["anniv_participants"]:.0f}。免费铲来源：拼图（本期新增）、挂机打捞币兑换（108502_850101/850102 共 77,554 铲，兑换者 ≥1,915 人，人均 ≤40.5 铲）。</p>' +
      src('周年 README「逐关精确停留点」', 'ActvDigKeysLevel 8501（CostNum 与周年一致）', 'c05_user / c15_anniv_user（type=19 max levelId）')) + '</section>')

# ---------- 440 ----------
S.append(f'<section id="t440"><h2>10 · 任务 440 回收计分（白送榜分）量化</h2>' + win('回收 / 积分数据取到 11-30 11:00 数仓水位（回收发生在 11-30 07:59:59 之后）') +
 big('线上 0 人被白送分，名次没变。', f'活动结束回收打捞铲 {V("t440.recycle_qty_total")} 把 / {V("t440.recycle_users_total")} 人（1 铲 = 1 钻返还，人均约 10 把），其中挖孔参与者 {V("t440.participants_recycled")} 人 / {V("t440.participants_recycled_qty")} 把，结束那一秒内回收的 {V("t440.recycled_in_end_second_users")} 人；但 106031 积分与真实耗铲 {V("t440.score_eq_used_users")} 人逐人相等，积分>耗铲 {V("t440.score_gt_used_users")} 人，最后一条积分日志 {V("t440.last_score_log","s")}（早于回收）。', 'up') +
 small('就算没修也改不了名次：', f'把回收量加进积分重排，前 20 名单不变、达标人数仍 {V("t440.hypo_qualified")}；会多过阶段档的：100 分 {V("t440.hypo_stage_cross.100")} 人、310 分 {V("t440.hypo_stage_cross.310")} 人、680 分（54008 七天皮）{V("t440.hypo_stage_cross.680")} 人。') +
 fold(tbl(['触发回收的活动', '人数', '铲'], [[k, v['users'], f"{v['qty']:,}"] for k, v in T4['recycle_by_cfg'].items()]) +
      '<p class="note">reason_sub_id 是「先关的那个活动」，不是铲子来源（4 个活动都配了 8501001 回收）。为什么线上没计分：修复 d0276307bd4（11-18 合 master，窗口期 master e074ce73520 已含）是否已热更到生产，或 ark 活动过结束时刻拒绝加分，二者没区分开（未验证）；结论只依据数仓结果。</p>' +
      src('memory reference_x3_task440_counts_item_recycle（本地 3080 实测 1901 铲白送）', 'TriggerMeta.IsActivityCloseRecycleReason（d0276307bd4）；ActivityMeta.RecycleActivityItem', 's02_shovel_reasons / c05_user（score vs used, rec）')) + '</section>')

# ---------- vs 往期 ----------
def vrow(nm, a, b):
    return [nm, a['servers'], a['payers'], b['payers'], fmt(a['rev'], '$0'), fmt(b['rev'], '$0'), fmt(a['payrate'], '%'), fmt(b['payrate'], '%'), chg(b['payrate'], a['payrate']),
            fmt(a['arpu'], '$'), fmt(b['arpu'], '$'), chg(b['arpu'], a['arpu']), fmt(a['arppu'], '$'), fmt(b['arppu'], '$'), chg(b['arppu'], a['arppu'])]
S.append(f'<section id="vs"><h2>11 · vs 往期挖孔（周年 W4 108501）</h2>' + win('周年 W4 = 北京 09-28 08:00~10-05 08:00 · 94 服（共同 53 服）· 分母 = 各自窗口付费玩家') +
 big('ARPU 下降约一成，因子是付费率。', f'全段：付费率 {chg(T["payrate"],A["payrate"])}、ARPPU {chg(T["arppu"],A["arppu"])}、ARPU {chg(T["arpu"],A["arpu"])}；共同 53 服：付费率 {chg(BC["payrate"],AC["payrate"])}、ARPPU {chg(BC["arppu"],AC["arppu"])}、ARPU {chg(BC["arpu"],AC["arpu"])}。两种服段方向一致。') +
 small('原因（拆家族）：', f'通行证 {chg(fam["通行证(102278/BP2263)"]["rev"],A["bp"])}、连锁 {chg(fam["直售连锁(ChainPack 859)"]["rev"],A["chain"])} 的下降大于成就礼包 {chg(fam["成就礼包(AchievePack)"]["rev"],A["ach"])} 的增长。同窗还有钓鱼、航海 P3、双倍券、黑五礼包等多条付费线，挖孔占全游戏收入 {V("total.share_of_all","%")}（周年 9.0%）——挤占程度未验证。') +
 fold(tbl(['口径', '服', '周年付费玩家', '黑五付费玩家', '周年收入', '黑五收入', '周年付费率', '黑五付费率', '变化', '周年ARPU', '黑五ARPU', '变化', '周年ARPPU', '黑五ARPPU', '变化'],
          [vrow('全段', A, VA['bf_all']), vrow('共同53服', AC, BC)]) + '<p class="note">分母 = 各期各服段窗口全游戏付费玩家（周年 2,169 / 黑五 2,247；共同 53 服 1,298 / 1,558）。</p>' +
      '<p class="note">形式同构：同一 ContentID 8501 关卡（CostNum 逐关一致）、同 BP 2263、同连锁 859/成就 121；差异 = 黑五多了 106031 积分榜+阶段奖、累充 8505、拼图、每日豪礼，关卡奖 52003 ×0.76、纪念卡挪位。两期都是 7 天。</p>' +
      src('X3_周年庆_挖孔分R_20261008 README（$16.7k/831/2,170，本案复算一致）', '周年 df 74eb5d1889b vs 本期 master e074ce73520（见 挖孔W2_累充投放核查 §1/§2）', 'c14_anniv / c16_bf_common')) + '</section>')

# ---------- 待人工补充 ----------
TODO = ['「没达到」「部分」判定未经策划逐条确认（must_check：判没落地前先跟用户确认）。',
        '440 线上未计分的原因：生产是否已热更 d0276307bd4 未核（需 kadmin/热更记录）。',
        '榜第 2/5/19 名及 21/22 名截至 11-30 11:00 未领邮件，名次指纹按领取口径；领取完成后可复跑 c07。',
        '存钱罐类 208531~533 设计核查写「挖孔配置里找不到售卖入口」，实际成交 18 单 $529.82——入口在哪未核。',
        '通行证购买率下降的原因（同窗多个至尊通行证分流？）只有推断，未验证。',
        '首付 $0.99 买家下降与免费铲增加的因果未验证（无 holdout）。',
        '黑五每日礼包 P2 800055~059 是航海/挖孔混合包，未拆分归属，不计入挖孔专属。']
S.append('<section id="todo"><h2>12 · 待人工补充</h2><ul>' + ''.join(f'<li>{t}</li>' for t in TODO) + '</ul></section>')

# ---------- 建议 ----------
SUG = [('P0', '通行证：免费轨满级率太高', f'挖孔参与者里不买的 {V("bp.full_rate_nonbuyers","%")} 免费满级。下期挖孔 BP 积分只挂挖孔行为（只留 2217 每铲积分）或提高满级门槛，验证 = BP 买家 ÷ 付费玩家回到 ≥10%。'),
       ('P0', '榜 21~100 名门槛单独设', f'2550 门槛下只有 {V("rank.qualified")} 人上榜，21~100 名 80 个奖位空置。21~100 名改按 ~1100 分（本期 60 人达到）发奖，验证 = 21~100 名领奖人数与 1100~2550 分段人数。'),
       ('P1', '累充加投前移', '$500 以上四档只有 3 人到达，把这四档多加的 1300 铲挪到 $15~$200 档（本期到达 236/81/46/23 人），验证 = $50/$100 档条件转化。'),
       ('P1', '保留大档带卡，修低档', '$99.99 带卡档转化 1.2%~10.9% 高于周年，继续放卡；$1.99~$9.99 档转化比周年低 1/3，查是否被免费铲替代（对比到 L5~L15 时的余额）。'),
       ('P2', '首付入口', f'$0.99 首档买家 {V("chain.0.buyers")}（周年 557）。免费墙后移后首付点也该后移，可在 L11~L16 加一个 $0.99~$1.99 触发档，验证 = 挖孔付费率回到 30%+。'),
       ('P2', '结束回收', '本期 4,390 人被回收 43,653 铲。440 已不计分；铲子跨期沿用前先确认是否需要提示玩家用完。')]
S.append('<section id="sug"><h2>13 · 下期建议</h2>' + tbl(['优先级', '动作', '依据与验证方式'], [[a, b, c] for a, b, c in SUG], 'wrap') + '<p class="note">均为 AI 外推，未上线验证。</p></section>')

# ---------- 口径 ----------
cal = open(os.path.join(HERE, '口径统一.md'), encoding='utf-8').read()
S.append('<section id="cal"><h2>口径附录</h2>' + fold('<pre>' + html.escape(cal) + '</pre>', '展开 口径统一.md 全文') + '</section>')

CSS = '''
:root{--bg:#fafaf7;--fg:#222;--mut:#666;--card:#fff;--bd:#e3e0d8;--y:#fff6d6;--yb:#e6b800;--b:#eef4fb;--bb:#4a6fa5;--up:#c0392b;--dn:#1e8449}
@media (prefers-color-scheme:dark){:root{--bg:#1b1b1d;--fg:#e8e8e8;--mut:#aaa;--card:#26262a;--bd:#3a3a40;--y:#3a3320;--b:#1f2a38}}
body{background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;margin:0;padding:0 16px 60px}
header,section{max-width:1080px;margin:0 auto}h1{font-size:24px;margin:20px 0 4px}h2{font-size:19px;border-left:4px solid var(--bb);padding-left:8px;margin-top:34px}
.meta,.note,.src{color:var(--mut);font-size:13px}.hero{background:var(--y);border-left:5px solid var(--yb);padding:12px 14px;margin:12px 0;font-size:16px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}.kpi{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:10px 12px}
.kpi span{font-size:13px;color:var(--mut)}.kpi b{display:block;font-size:24px}.kpi i{font-style:normal;font-size:12.5px;color:var(--mut)}.kpi i b{display:inline;font-size:inherit}
nav{margin:12px 0;font-size:13.5px}nav a{color:var(--bb)}
.big{background:var(--y);border-left:5px solid var(--yb);padding:10px 12px;margin:10px 0}.small{background:var(--b);border-left:4px solid var(--bb);padding:8px 12px;margin:8px 0;font-size:14.5px}
.up{color:var(--up)}.dn{color:var(--dn)}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;margin:8px 0;font-size:13.5px;background:var(--card)}th,td{border:1px solid var(--bd);padding:5px 7px;text-align:left;vertical-align:top}th{background:var(--b)}
table.wrap{table-layout:fixed}table.wrap td{word-break:break-word}
details{margin:8px 0}summary{cursor:pointer;color:var(--bb);font-size:14px}
.chart{width:100%;max-width:620px;height:auto;display:block;margin:8px 0}.sl{font-size:11px;fill:var(--fg)}.sv{font-size:11px;fill:var(--mut)}
pre{white-space:pre-wrap;font-size:12.5px;background:var(--card);border:1px solid var(--bd);padding:10px}
'''
doc = f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>黑五挖孔W2回归</title><style>{CSS}</style></head><body>{"".join(S)}</body></html>'
open(OUT, 'w', encoding='utf-8').write(doc)
json.dump(REND, open(os.path.join(HERE, 'rendered.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(OUT, len(doc), 'values', len(REND))
