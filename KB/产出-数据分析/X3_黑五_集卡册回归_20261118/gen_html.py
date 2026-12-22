# 只读 gt.json 渲染报告 HTML（单文件、无外链、无图片）
import json, html, os
from pathlib import Path
P = Path(__file__).resolve().parent
g = json.load(open(P / 'gt.json', encoding='utf-8'))
RS = ['1超R', '2大R', '3中R', '4小R', '5非R', '合计']
RN = lambda r: r[1:] if r[0].isdigit() else r
pct = lambda x: '—' if x is None else f'{x*100:.1f}%'
usd = lambda x: '—' if x is None else f'${x:,.2f}'
n = lambda x: f'{x:,}' if isinstance(x, int) else (f'{x:,.0f}' if isinstance(x, float) and x == int(x) else str(x))
E = html.escape

def table(head, rows, cls=''):
    h = ''.join(f'<th>{E(str(c))}</th>' for c in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

def note(t): return f'<p class="note">{t}</p>'
def big(lead, t, links=''): return f'<div class="bigcon"><b class="lead">{lead}</b> {t}{links}</div>'
def vc(lead, t): return f'<div class="vc"><b class="lead">{lead}</b> {t}</div>'
def fold(inner, label='展开详细数据'): return f'<details><summary>{label}</summary>{inner}</details>'

def bars(items, unit='', hi=None, w=640, bh=18, vmax=None):
    """items=[(label,value)] 横向条形 SVG；hi=需要高亮的 label 集合"""
    vmax = vmax or max(v for _, v in items) or 1
    lw = 150; H = bh * len(items) + 8
    out = [f'<svg class="chart" viewBox="0 0 {w} {H}" role="img" width="100%">']
    for i, (lab, v) in enumerate(items):
        y = 4 + i * bh; bw = (w - lw - 90) * v / vmax
        c = 'var(--hi)' if hi and lab in hi else 'var(--bar)'
        out.append(f'<text x="{lw-6}" y="{y+bh*0.7}" text-anchor="end" class="t">{E(lab)}</text>'
                   f'<rect x="{lw}" y="{y+2}" width="{bw:.1f}" height="{bh-5}" rx="2" fill="{c}"/>'
                   f'<text x="{lw+bw+4:.1f}" y="{y+bh*0.7}" class="t">{E(str(v))}{unit}</text>')
    out.append('</svg>')
    return ''.join(out)

M = g['meta']; den = g['denominator']; pen = g['penetration']; cc = g['pay_cardbook_cash']; ck = g['pay_incl_skin']
dia = g['diamond']; col = g['collect']; ch = g['chapters']; opt = g['optional']; soc = g['social']; dvp = g['done_vs_path']
WINM = f"主窗 {M['window_main_utc']}"
WINC = f"收集口径 2026-11-13 00:00 ~ 2026-11-19 00:00 UTC（含预热段兑换箱）"
SVR = '服段＝全服（v1090 生产服，106113 覆盖 93 服），不剔服'
SRC_HIST = '①历史：KB X3_黑五集卡册_集齐玩家核查_20261116、X3_玩家2234406_集卡核查_20261116、X3_集卡册大收藏家_线上表现_20261019、产出-数值设计\\X3_节日集卡册搬运\\（设计/验收/集齐过快修复）'
SRC_CFG = '②配置/代码：origin/dev_festival@8e4837512ab（ActvOnline 106113/106911/106153、Pack 2081001-7、Pack__ChainPack 920、Shop 1602/1603、CardGallary*、CustomCard、ActvExchange 1357-1361/103791/8502、ActvFlashSale 8210/8212）；UICardBookDailyPack.cs RefreshBuyAll/OnBtnBuyAllTrigger'
SRC_DW = '③数仓：Datain TRINO_HF v1090.ods_user_order / ods_user_asset / ods_user_login / ods_pb_user_event / dl_user_pay_info / dl_active_user_asset_balance_d，2026-11-19 跑数，SQL 见 sql/'

tot = cc['合计']; totk = ck['合计']
one = (f"<b class='up'>钻石消耗很好、头部玩家买得动</b>，<b class='dn'>现金一般、大众收集偏浅</b>："
       f"主窗 72 小时卡册现金 {usd(tot['rev'])}（付费玩家付费率 {pct(tot['pay_rate'])}，ARPU {usd(tot['arpu_payer'])}），"
       f"钻石货架消耗 {dia['合计']['gems']/1e6:.1f}M 钻（≈${dia['合计']['usd_eq']:,.0f} 等值，{dia['合计']['users_distinct']:,} 人）；"
       f"{dvp['done']} 人已集齐（鉴赏证买家 {pct(dvp['done_rate_pass'])} 已毕业），但持卡人中位只有 {col['median_cards']:.0f}/54 张。"
       f"剩下 17 天（到 12-06）该补的是中低 R 的卡箱供给和后段补缺，不是给头部加量。 <a href='#s2'>→付费</a> <a href='#s3'>→卡点</a> <a href='#s6'>→建议</a>")

kpi = f'''<div class="kpis">
<div class="kpi"><div class="kv">{usd(tot['rev'])}</div><div class="kl">卡册现金（2081001-006）<br>付费率 {pct(tot['pay_rate'])} · ARPU {usd(tot['arpu_payer'])} · ARPPU {usd(tot['arppu'])}</div></div>
<div class="kpi"><div class="kv">{dia['合计']['gems']/1e6:.1f}M 钻</div><div class="kl">钻石货架 1602/1603 消耗<br>≈${dia['合计']['usd_eq']:,.0f} 等值 · {dia['合计']['users_distinct']:,} 人</div></div>
<div class="kpi"><div class="kv">{pct(pen['合计']['open_rate_active'])}</div><div class="kl">主窗活跃打开节日册<br>付费玩家 {pct(pen['合计']['open_rate_payer'])}</div></div>
<div class="kpi"><div class="kv">{dvp['done']} 人</div><div class="kl">已集齐 54/54<br>持卡 {col['holders']:,} 人，中位 {col['median_cards']:.0f} 张</div></div>
</div>'''

# ---------- §1 渗透 ----------
s1_rows = [[RN(r), n(pen[r]['actives']), n(pen[r]['openers']), pct(pen[r]['open_rate_active']), n(pen[r]['payers']), n(pen[r]['payer_openers']),
            pct(pen[r]['open_rate_payer']), n(pen[r]['holders']), pct(pen[r]['holder_rate_active'])] for r in RS]
s1_daily = [[d['d'], n(d['dau']), n(d['festival_ui']), pct(d['festival_ui_dau']), n(d['handbook']), n(d['dailypack_ui']), n(d['packshop_ui']), n(d['old_entrance_ui'])] for d in g['daily']]
ch_rows = [[c['name'], '/'.join(f"{k}★×{v}" for k, v in sorted(c['stars'].items())), n(c['done']), pct(c['done_rate_holder']), pct(c['done_rate_opener']), n(c['near8']),
            f"{c['min_card']}（{c['min_card_star']}★，{n(c['min_owners'])} 人）"] for c in ch]
dist_order = ['1-8', '9-17', '18-35', '36-44', '45-53', '54（全齐）']
crc = g['chapter_reward_claims']
# ---------- 分 R 卡池完成率（11-18 用户要） ----------
_cu = json.load(open(P / 'data' / 'q_card_user.json', encoding='utf-8'))
def _q(xs, p):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))]
rc = {}
for r in RS:
    us = [u for u in _cu if r == '合计' or u['r'] == r]; k = len(us); ns = [u['n'] for u in us]
    rc[r] = dict(holders=k, avg=sum(ns) / k / 54, med=sorted(ns)[k // 2] if k % 2 else (sorted(ns)[k // 2 - 1] + sorted(ns)[k // 2]) / 2, p75=_q(ns, .75),
                 ch=[sum(1 for u in us if u[f'g{i}'] == 9) / k for i in range(1, 7)], ge45=sum(1 for x in ns if x >= 45) / k, full=sum(1 for x in ns if x == 54))
rc_rows = [[RN(r), n(rc[r]['holders']), pct(rc[r]['avg']), f"{rc[r]['med']:g}", n(rc[r]['p75'])] + [pct(c) for c in rc[r]['ch']] + [pct(rc[r]['ge45']), n(rc[r]['full'])] for r in RS]

s1 = f'''<section id="s1"><h2>1. 渗透：谁打开了、走到哪一章</h2>
{note(f"窗口：打开率用 {WINM}；章节/收集用 {WINC}。{SVR}。")}
{big("打开面不错，收集面很浅。", f"主窗活跃 {pen['合计']['actives']:,} 人里 {pen['合计']['openers']:,} 人打开过节日册（{pct(pen['合计']['open_rate_active'])}），付费玩家 {pct(pen['合计']['open_rate_payer'])}、超R {pct(pen['1超R']['open_rate_payer'])}；但持卡 {col['holders']:,} 人里只有 {col['any_chapter']} 人集齐过任意一章，第 1 章完成率 {pct(ch[0]['done_rate_holder'])}（占持卡人）。打开的 {pen['合计']['openers']:,} 人里至少 {pen['合计']['openers']-pen['合计']['holders']:,} 人（{pct((pen['合计']['openers']-pen['合计']['holders'])/pen['合计']['openers'])}）手上一张卡都没有。", ' <a href="#s3">→卡点见第 3 章</a>')}
{vc("打开率随付费层级单调升。", f"超R {pct(pen['1超R']['open_rate_active'])} → 非R {pct(pen['5非R']['open_rate_active'])}（占各层主窗活跃）；非R 是人数大头（{pen['5非R']['actives']:,} 人）但只有 {pct(pen['5非R']['holder_rate_active'])} 手上有卡。")}
{bars([(RN(r), round(pen[r]['open_rate_active']*100, 1)) for r in RS[:-1]], unit='%')}
{fold(table(['R级', '主窗活跃', '打开节日册', '打开率(÷活跃)', '主窗付费人数', '其中打开', '付费玩家打开率', '持卡人', '持卡率(÷活跃)'], s1_rows)
      + note(f"表注：分母①=该 R 级主窗活跃（ods_user_login 去重）；分母②=该 R 级主窗总付费人数（合计 N={pen['合计']['payers']:,}，此表只数主窗登录过的付费者）；持卡人也只数主窗登录过的（合计 {pen['合计']['holders']:,}，全量持卡人 {col['holders']:,} 见第 3 节）。打开=ui_win 的 win=UICardBookFestival；UITape 覆盖主窗活跃 {pct(pen['合计']['ui_cov']/pen['合计']['actives'])}。R 级为自定义（见口径附录）。")
      + table(['北京日', 'DAU', '打开节日册', '÷DAU', '鉴赏家手册', '每日礼包页', '卡包商店页', '旧册入口'], s1_daily)
      + note('表注：分母=当日 DAU（ods_user_login）；11-13~15 节日册界面还没上（只能从旧册入口看到节日册，见 memory reference_x3_festival_cardbook_in_ordinary_ui）；11-16 从 08:00 起算；11-19 只到 08:00 北京。'))}
{vc("章节完成率逐章往下掉，第 5、6 章被 6★ 卡住。", f"第 1–4 章（全 3/4★）完成 {ch[0]['done']}→{ch[3]['done']} 人，差别很小；第 5 章（含 1 张 6★）掉到 {ch[4]['done']}，第 6 章（含 2 张 6★）{ch[5]['done']}。")}
{bars([(c['name'], c['done']) for c in ch], unit=' 人', hi={ch[4]['name'], ch[5]['name']})}
{fold(table(['章节', '星级构成', '集齐人数', '÷持卡人', '÷打开节日册', '差 1 张', '拥有人数最少的卡'], ch_rows)
      + note(f"表注：分母①=持卡人 {col['holders']:,}（11-13 起拿到过≥1 张本册卡）；分母②=主窗打开节日册 {pen['合计']['openers']:,} 人。集齐按卡首得计（回收/送出不扣）。交叉核对：第 1–4 章按卡算完成 {crc['expected_ch1to4_from_cards']:,} 次，章奖自选实际领取 {crc['230014_rows_ch1to4']:,} 次；第 6 章 {crc['expected_ch6_from_cards']} vs 领信物 {crc['ch6_52003_users']}；全齐 {col['full54']} vs 领册奖 {crc['book_82050_users']}，差额＝集齐后还没点领取。")
      + table(['持卡张数', '人数'], [[k, n(col['dist'].get(k, 0))] for k in dist_order])
      + note(f"表注：分母=持卡人 {col['holders']:,}；中位 {col['median_cards']:.0f} 张、P75 {col['p75']} 张。"))}
<h3 id="s1r">分 R 级卡池完成率</h3>
{vc("只有超R 在真收集；大R 往下都卡在前几章。", f"超R 平均集了 {pct(rc['1超R']['avg'])}（中位 {rc['1超R']['med']:g} 张），全齐 {rc['1超R']['full']} 人占全服全齐的 {pct(rc['1超R']['full']/rc['合计']['full'])}；大R 到非R 平均只有 {pct(rc['5非R']['avg'])}~{pct(rc['2大R']['avg'])}，第 1 章完成率 {pct(min(rc[r]['ch'][0] for r in RS[1:-1]))}~{pct(max(rc[r]['ch'][0] for r in RS[1:-1]))}（超R {pct(rc['1超R']['ch'][0])}）。大R 和非R 只差 {(rc['2大R']['avg']-rc['5非R']['avg'])*100:.0f} 个点＝花钱买不到明显更快的收集，超R 以下都卡在免费卡箱供给。")}
{bars([(RN(r), round(rc[r]['avg']*100, 1)) for r in RS[:-1]], unit='%')}
{table(['R级', '持卡人', '平均完成率(张÷54)', '中位张数', 'P75 张数', '第1章完成', '第2章', '第3章', '第4章', '第5章', '第6章', '≥45 张', '全齐'], rc_rows)}
{note("表注：分母=该 R 级持卡人（11-13 起拿到过≥1 张本册卡）；章完成=该章 9 张都有；数据同水位 11-19 00:00 UTC（18 号全天），源 data/q_card_user.json。R 级为自定义（累计付费分档），不能与往期报告直接比。")}
</section>'''

# ---------- §2 付费 ----------
iap_rows = []
for x in g['iap']:
    pr = x['buyers'] / den['合计']['payers']
    iap_rows.append([x['iap'], E(x['name']), n(x['orders']), n(x['buyers']), pct(pr), usd(x['rev']), usd(round(x['rev'] / den['合计']['payers'], 2)),
                     usd(round(x['rev'] / x['buyers'], 2)) if x['buyers'] else '—', (x['first_at'] or '0 单')[:16]])
def rtab(t, extra):
    rows = []
    for r in RS:
        a = t[r]
        rows.append([RN(r), n(a['payers']), n(a['buyers']), pct(a['pay_rate']), usd(a['rev']), usd(a['arpu_payer']), usd(a['arppu']), usd(a['max']), pct(a['share_of_window_rev'])] + [n(a[k]) for k in extra])
    return rows
tr = g['trend_utc']
tr_rows = [[t['d_utc'], n(t['all_payers']), n(t['cash_buyers']), pct(t['pay_rate']), usd(t['cash_cb']), usd(t['arpu_payer']), usd(t['arppu']),
            n(t['pass_orders']), n(t['daily_orders']), f"{t['gems']/1e6:.2f}M", n(t['gem_users'])] for t in tr]
dia_rows = [[RN(r), n(den[r]['actives']), n(dia[r]['users_1603']), pct(dia[r]['users_1603'] / den[r]['actives']), f"{dia[r]['gems_1603']/1e6:.2f}M", f"{dia[r]['gems_1602']/1e6:.2f}M",
             f"${dia[r]['usd_eq']:,.0f}", n(round(dia[r]['gems'] / den[r]['actives']))] for r in RS]
_os = {}
for _k, _v in g['box_sources'].items():
    if '自选' in _v: _os[_k.split('|')[0]] = _os.get(_k.split('|')[0], 0) + _v['自选']
_optsrc = ' + '.join(f"{k.replace('章节奖励', '章奖').replace('皮肤礼包2081007', '皮肤礼包').replace('鉴赏星商品(Shop1603·星币)', '鉴赏星商店').replace('iGame补发', 'iGame')} {v:,}" for k, v in sorted(_os.items(), key=lambda x: -x[1]))
_bxr = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'q_box_src.json'), encoding='utf-8'))
_bx = lambda sub, ph: next(r for r in _bxr if r['asset_id'] == 'Item_230012' and r['reason_sub_id'] == sub and r['ph'] == ph)
_bal = {b['asset_id']: b['bal'] for b in g['box_balance_1118']}
dsr = g['diamond_share_r']
dsr_rows = [[RN(r), n(dsr[r]['u_all']), f"{dsr[r]['gems_all']/1e6:.2f}M", f"{dsr[r]['gems_cb']/1e6:.2f}M", pct(dsr[r]['share']), n(dsr[r]['u_cb']), pct(dsr[r]['u_cb'] / dsr[r]['u_all'])] for r in RS]
d0, d1, d2 = tr[0], tr[1], tr[2]
s2 = f'''<section id="s2"><h2>2. 付费：卖了多少、谁在买</h2>
{note(f"窗口：{WINM}（所有卡册 SKU 首单都在 11-16 08:00 北京之后）。{SVR}。")}
{big("现金一般、钻石很好，且几乎全靠超R。", f"卡册现金 {usd(tot['rev'])}（占主窗全游戏收入 {pct(tot['share_of_window_rev'])}），含皮肤礼包 {usd(totk['rev'])}；超R 贡献现金线 {pct(cc['1超R']['rev']/tot['rev'])}、付费率 {pct(cc['1超R']['pay_rate'])}，中R 以下付费率 ≤{pct(cc['3中R']['pay_rate'])}。钻石货架 {dia['合计']['gems']/1e6:.1f}M 钻、非R 也花了 {dia['5非R']['gems']/1e6:.1f}M——「主要消耗钻石」这个目标做到了。", ' <a href="#s5">→设计对账</a>')}
{vc("卡册现金按 R 级：超R 撑起七成多。", f"超R ARPU {usd(cc['1超R']['arpu_payer'])} / ARPPU {usd(cc['1超R']['arppu'])}；大R {usd(cc['2大R']['arpu_payer'])} / {usd(cc['2大R']['arppu'])}；中R {usd(cc['3中R']['arpu_payer'])} / {usd(cc['3中R']['arppu'])}。")}
{bars([(RN(r), cc[r]['rev']) for r in RS[:-1]], unit=' $')}
{fold(table(['R级', '主窗总付费人数', '卡册买家', '付费玩家付费率', '收入', 'ARPU(÷付费人数)', 'ARPPU', '单人最高', '占该层主窗收入', '买过每日礼包', '两天以上买每日', '鉴赏证'], rtab(cc, ['daily_buyers', 'daily_repeat_2days', 'pass_buyers']))
      + note(f"表注：卡册现金线 = 2081001-2081006（不含皮肤礼包）。分母 = 该 R 级主窗总付费人数（合计 N={den['合计']['payers']:,}，ods_user_order pay_status=1 且 actual_charge>0）。")
      + table(['R级', '主窗总付费人数', '买家', '付费玩家付费率', '收入', 'ARPU(÷付费人数)', 'ARPPU', '单人最高', '占该层主窗收入', '皮肤礼包买家'], rtab(ck, ['skin_buyers']))
      + note(f"表注：含皮肤礼包口径 = 2081001-2081007；2081007 主商品是哈妮黑金皮肤，附 5 橙箱 + 1 自选，不全算卡册的功劳。分母同上 N={den['合计']['payers']:,}。"))}
{vc("分 SKU：鉴赏证和 $4.99 每日礼包是现金主力；普通价一键全买已按设计砍掉。", f"鉴赏证 {g['iap'][5]['buyers']} 人 {usd(g['iap'][5]['rev'])}；2081004 普通价一键全买按设计已砍掉，只保留鉴赏家折扣版（用户 11-18 确认），0 单是预期：没持证的玩家点「一键全买」会被带去鉴赏证页（UICardBookDailyPack.OnBtnBuyAllTrigger）。")}
{bars([(x['name'][:14], x['rev']) for x in g['iap']], unit=' $', hi={g['iap'][3]['name'][:14]})}
{fold(table(['SKU', '名称', '订单', '买家', '付费玩家付费率', '收入', 'ARPU(÷付费人数)', 'ARPPU', '首单（北京）'], iap_rows)
      + note(f"表注：分母 = 主窗总付费人数 N={den['合计']['payers']:,}；卡册 SKU 订单 actual_charge=0 的 0 单。"))}
{vc(f"现金逐日走低（D0→D2 {100*(d2['cash_cb']/d0['cash_cb']-1):+.0f}%）：鉴赏证一次性买完，每日礼包单也在减；当日付费率基本稳住。", f"D0 {usd(d0['cash_cb'])} → D1 {usd(d1['cash_cb'])} → D2 {usd(d2['cash_cb'])}；鉴赏证 {d0['pass_orders']}→{d1['pass_orders']}→{d2['pass_orders']} 单，每日礼包 {d0['daily_orders']}→{d1['daily_orders']}→{d2['daily_orders']} 单；当日卡册付费率 {pct(d0['pay_rate'])}→{pct(d1['pay_rate'])}→{pct(d2['pay_rate'])}，ARPPU {usd(d0['arppu'])}→{usd(d1['arppu'])}→{usd(d2['arppu'])}。钻石 {d0['gems']/1e6:.2f}M→{d1['gems']/1e6:.2f}M。")}
{bars([(t['d_utc'][5:], t['cash_cb']) for t in tr], unit=' $')}
{fold(table(['UTC 日', '当日总付费人数', '卡册买家', '付费玩家付费率', '卡册现金', 'ARPU(÷付费人数)', 'ARPPU', '鉴赏证单', '每日礼包单', '钻石消耗', '钻石人数'], tr_rows)
      + note('表注：分母 = 当日（UTC）全游戏付费人数。三天都是 UTC 全天。每日礼包单 = 2081001/2/3/5。'))}
{vc("钻石货架：非R 花得最多，超R 包揽 5 折货架。", f"1603 普通货架 {dia['合计']['users_1603']:,} 人用过，占主窗活跃 {pct(dia['合计']['users_1603']/den['合计']['actives'])}；1602 鉴赏家 5 折货架 {dia['合计']['gems_1602']/1e6:.2f}M 钻里超R 占 {pct(dia['1超R']['gems_1602']/dia['合计']['gems_1602'])}。")}
{bars([(RN(r), round(dia[r]['gems']/1e6, 2)) for r in RS[:-1]], unit='M 钻')}
{fold(table(['R级', '主窗活跃', '1603 使用人数', '÷活跃', '1603 钻石', '1602 钻石', '钻石等值(500钻=$1)', '人均钻(÷活跃)'], dia_rows)
      + note('表注：分母 = 该 R 级主窗活跃。钻石来自 ods_user_asset Item_1002 change_type=2 reason=shopitem_buy_item、reason_sub_id 1602_*/1603_*；钻石等值不是现金收入，钻石里有多少是免费钻未拆（未核）。'))}
{vc(f"卡册钻石占全部钻石消耗 {pct(dsr['合计']['share'])}；按 R 级 " + "、".join(f"{RN(r)} {pct(dsr[r]['share'])}" for r in RS[:-1]) + "。", f"同窗口全游戏钻石消耗 {dsr['合计']['gems_all']/1e6:.1f}M（{dsr['合计']['u_all']:,} 人），其中卡册货架 1602/1603 {dsr['合计']['gems_cb']/1e6:.1f}M。占比最高的是{RN(max(RS[:-1], key=lambda r: dsr[r]['share']))}（{pct(max(dsr[r]['share'] for r in RS[:-1]))}），最低的是{RN(min(RS[:-1], key=lambda r: dsr[r]['share']))}（{pct(min(dsr[r]['share'] for r in RS[:-1]))}）。")}
{bars([(RN(r), round(100 * dsr[r]['share'], 1)) for r in RS[:-1]], unit='%')}
{fold(table(['R级', '花钻人数', '全部钻石消耗', '卡册钻石', '卡册占全部钻石', '卡册花钻人数', '卡册花钻人数占花钻人数'], dsr_rows)
      + note('表注：全部钻石消耗 = 同窗口 ods_user_asset Item_1002 change_type=2 的所有 reason（加速、商店、抽奖等都算）；卡册钻石 = 其中 reason=shopitem_buy_item 且 reason_sub_id 1602_*/1603_*，与上表同口径（已逐档对账）。免费钻 / 充值钻未拆。11-19 用户要。'))}
</section>'''

# ---------- §3 卡片 ----------
own = g['card_own']
own_rows = [[o['card'], E(o['name']), f"{o['star']}★", o['grp'][-1:] if False else ch[[c['grp'] for c in ch].index(o['grp'])]['name'][:3], n(o['owners']), pct(o['own_rate'])] for o in own]
bs = g['box_sources']
box_rows = []
for k, v in sorted(bs.items(), key=lambda kv: -sum(kv[1].values())):
    chn, ph = k.split('|')
    box_rows.append([E(chn), '预热段' if ph == 'pre' else '主窗', n(v.get('蓝', 0)), n(v.get('紫', 0)), n(v.get('橙', 0)), n(v.get('红', 0)), n(v.get('自选', 0))])
bo = g['box_opened']
s6 = g['six_star_sources']
star_shop_names = {'1603_1603001': '紫箱（30 星）', '1603_1603002': '橙箱（120 星）', '1603_1603003': '红箱（200 星，整期 2）', '1603_1603004': '自选（300 星）'}
ss_rows = [[star_shop_names[k], n(v['n']), n(v['u']), n(v['stars'])] for k, v in soc['star_shop'].items()]
low6 = sorted([o for o in own if o['star'] == 6], key=lambda o: o['owners'])
s3 = f'''<section id="s3"><h2>3. 卡片：卡点卡、自选、互赠回收、卡箱从哪来</h2>
{note(f"窗口：{WINC}；卡箱来源拆 预热段（11-13~11-16 UTC 00:00）/ 主窗。{SVR}。")}
{big("卡点只在 6★；大众卡在「张数不够」，不是卡在某张卡。", f"3★/4★ 每张拥有率都在 {pct(min(o['own_rate'] for o in own if o['star']<=4))}~{pct(max(o['own_rate'] for o in own if o['star']<=4))}，很平均；5★ 约 {pct(sum(o['own_rate'] for o in own if o['star']==5)/6)}；三张 6★ 只有 {pct(low6[0]['own_rate'])}~{pct(low6[-1]['own_rate'])}（{low6[0]['name']} 最少，{low6[0]['owners']} 人）。6★ 获得里自选占 {s6['optional']} 张、随机箱 {s6['random_box']} 张（含重复）。", ' <a href="#s6">→建议</a>')}
{vc("三张 6★ 是唯一明显低的卡。", f"{'、'.join(f'{o['name']} {o['owners']} 人' for o in low6)}，对应第 5 章（王冠）和第 6 章（竖琴、吊灯）完成率掉档。")}
{bars([(f"{o['name']}({o['star']}★)", o['owners']) for o in sorted(own, key=lambda o: o['owners'])[:12]], unit=' 人', hi={f"{o['name']}(6★)" for o in low6})}
{fold(table(['卡ID', '卡名', '星级', '章', '拥有人数', '拥有率'], own_rows) + note(f"表注：拥有率分母 = 持卡人 {col['holders']:,}（11-13 起拿到过≥1 张本册卡）；拥有 = 曾经入账过（回收/送出不扣）。只有 {col['stuck_only_6star']} 人是「只差 6★、其余 51 张都齐」，{col['have_all_5star_not_all_6']} 人 5★ 全齐但 6★ 不齐。"))}
{vc(f"自选宝箱：大多数用掉了，但还有 {opt['unused_total']} 个没用。", f"共拿到 {opt['got']:,} 个（{opt['got_users']} 人），真正选了卡 {opt['cards_picked']:,} 张；没用 {opt['unused_total']} 个 / {opt['unused_users']} 人，其中 {opt['unused_ge2_users']} 人手上压着 ≥2 个；{opt['unused_users']-opt['unused_recent_24h']} 人最近一次拿到已超过 24 小时。选卡时 6★ 占 {pct(int(opt['pick_by_star']['6'])/opt['cards_picked'])}。")}
{bars([(f"{k}★", int(v)) for k, v in sorted(opt['pick_by_star'].items())], unit=' 张', hi={'6★'})}
{fold(table(['指标', '数'], [['拿到自选（个）', n(opt['got'])], ['拿到的人', n(opt['got_users'])], ['选出的卡（张）', n(opt['cards_picked'])], ['未用（个）', n(opt['unused_total'])], ['未用的人', n(opt['unused_users'])], ['其中≥2 个未用', n(opt['unused_ge2_users'])], ['未用里 11-14 前拿到的（按旧 24h 规则可能已作废）', n(opt['unused_from_early_1113'])], ['未用且最近 24h 才拿到的人', n(opt['unused_recent_24h'])]])
      + note(f'表注：拿到 = Item_230014 change_type=1（{_optsrc}）；230014 的 use_item 是到手自动转限时自选，不算使用；选卡 = 卡 reason=card_gallary_limit_time_use。未用 = 拿到 − 选卡，人均以人计；分母是自选持有人。有效期修复（11-13 !5571/!5572：卡图可点 + 延到卡册截止）是否已热更/发 DLC 未核。'))}
{vc(f"互赠和回收都有人用，回收的星花掉了 {pct(soc['stars_spent']/soc['stars_earned'])}。", f"互赠 {soc['donate_total']:,} 张（{soc['donate_givers']} 人送 → {soc['donate_receivers']:,} 人收，人均每个送卡人送 {soc['donate_total']/soc['donate_givers']:.1f} 张），其中 6★ {soc['donate_cards_by_star'].get('6',0)} 张；回收 {soc['recycle_total']:,} 张 / {soc['recycle_users']} 人（人均 {soc['recycle_total']/soc['recycle_users']:.1f} 张）→ 鉴赏星 {soc['stars_earned']:,}，已花 {soc['stars_spent']:,}。")}
{bars([('互赠 3★', soc['donate_cards_by_star'].get('3',0)), ('互赠 4★', soc['donate_cards_by_star'].get('4',0)), ('互赠 5★', soc['donate_cards_by_star'].get('5',0)), ('互赠 6★', soc['donate_cards_by_star'].get('6',0)), ('回收 3★', soc['recycle_cards_by_star'].get('3',0)), ('回收 4★', soc['recycle_cards_by_star'].get('4',0)), ('回收 5★', soc['recycle_cards_by_star'].get('5',0)), ('回收 6★', soc['recycle_cards_by_star'].get('6',0))], unit=' 张')}
{fold(table(['鉴赏星商店商品', '购买次数', '人数', '花掉的星'], ss_rows) + note(f"表注：分母=回收过卡的 {soc['recycle_users']} 人；随机箱一共开出 {soc['random_cards_total']:,} 张卡（含重复），回收 {soc['recycle_total']:,} 张。"))}
{vc("卡箱来源：钻石货架和福箱勋章集市最大；免费渠道人均量少。", f"（图为蓝紫橙红合计；Shop 1603 里 1603001-004 用鉴赏星、1603005-007 用钻石，分开列）主窗蓝箱：1603 钻石货架 {n(bs['普通钻石货架1603|main']['蓝'])}、巡游集市 {n(bs['大富翁航海币→巡游集市101358|main']['蓝'])}、勋章集市 {n(bs['福箱勋章→黑五珍宝集市101357|main']['蓝'])}（预热段另有 {n(bs['福箱勋章→黑五珍宝集市101357|pre']['蓝'])}）。限时抢购 101049/101051、命运轮兑换 103793、鱼币兑换 10072108 都配了卡箱，但截至水位没有一张入账。")}
{bars([(k.split('|')[0].replace('每日礼包920(','920·').replace(')','').replace('→',' ')[-14:] + ('·预热' if k.endswith('pre') else ''), sum(v.values())) for k, v in sorted(bs.items(), key=lambda kv: -sum(kv[1].values()))], unit=' 个')}
{fold(table(['来源', '段', '蓝', '紫', '橙', '红', '自选'], box_rows)
      + note(f"表注：来源 = 卡箱道具 change_type=1 的 reason_id + reason_sub_id（开放式全扫）。开箱：蓝 {bo['蓝'].get('main',0)+bo['蓝'].get('pre',0):,}、紫 {bo['紫'].get('main',0)+bo['紫'].get('pre',0):,}、橙 {bo['橙'].get('main',0):,}、红 {bo['红'].get('main',0):,}；11-18 余额快照只剩蓝 {_bal.get('Item_230012', 0):,} / 紫 {_bal.get('Item_230013', 0):,} / 橙 {_bal.get('Item_230016', 0):,} / 红 {_bal.get('Item_230017', 0):,} 个，基本拿到就开。兑换集市人均（按入账行人数）：勋章集市预热段 {_bx('101357_135714','pre')['u']:,} 人人均蓝 {_bx('101357_135714','pre')['c']/_bx('101357_135714','pre')['u']:.1f} 个；巡游集市主窗 {_bx('101358_135813','main')['u']:,} 人人均蓝 {_bx('101358_135813','main')['c']/_bx('101358_135813','main')['u']:.1f} 个。"))}
</section>'''

# ---------- §4 对比 ----------
s4 = f'''<section id="s4"><h2>4. 对比：没有可比的上一期节日册</h2>
{note('窗口：本期主窗 72 小时；参照物窗口各自不同，见表。服段：本期全服；大收藏家为全服 10-18 快照。')}
{big("X3 这是第一本节日集卡册，万圣 / 周年都没有，不能做同天数对比。", "已核：万圣整体回归 FINAL、周年庆整体回归 FINAL 的 README 里没有集卡册模块；数值设计入口 README_留底 写明「X3 线上从没开过第二本册」。下面只给两个非同构参照，<b>仅参考</b>。", ' <a href="#s5">→设计对账</a>')}
{vc("和常驻册「大收藏家」比：节日册接触面更窄，但付费占比高得多。", f"大收藏家（144 张、卡包 99.2% 非付费来源）WAU 有卡率 27.7%、卡包里付费来的只占 0.8%；本期主窗活跃持卡率 {pct(pen['合计']['holder_rate_active'])}（11-13~11-18 共 6 天），但每日礼包/皮肤包/货架直接卖箱。形式不同构（常驻 vs 21 天、免费 vs 卖箱），只看方向。")}
{bars([('大收藏家 WAU有卡率', 27.7), ('节日册 主窗活跃持卡率', round(pen['合计']['holder_rate_active']*100, 1))], unit='%')}
{fold(table(['参照', '窗口', '口径', '本期', '参照值', '警示'], [
    ['大收藏家常驻册', '10-12~10-18 快照', '有卡率', pct(pen['合计']['holder_rate_active']) + '（÷主窗活跃）', '27.7%（÷WAU）', '分母不同（活跃 72h vs WAU 7 天），仅参考'],
    ['大收藏家常驻册', '06-08~10-18', '卡包付费来源占比', f"主窗卡箱 {pct(g['box_share_main']['cash_share'])} 来自现金礼包、{pct(g['box_share_main']['gem_share'])} 来自钻石货架", '0.8%', '常驻册不卖箱，仅方向'],
    ['数值模型（集齐过快修复 sim_fastest_v2）', '模拟 21 天', '重付费路径修复后', f"鉴赏证买家 {pct(dvp['done_rate_pass'])} 已齐（≤2.2 天）", '修复后 D1 集齐 23%，中位 D2', '模拟 vs 实测；人群不同'],
]) + note('表注：本表不含付费率/ARPU；跨窗对比全部只作方向参考。'))}
</section>'''

# ---------- §5 设计对账 ----------
UP = lambda t: f'<b class="up">{t}</b>'; DN = lambda t: f'<b class="dn">{t}</b>'; MID = lambda t: f'<b>{t}</b>'
dz = [
    ['主要消耗钻石（10-26 用户定）', '钻石货架有量', f"{dia['合计']['gems']/1e6:.1f}M 钻 / {dia['合计']['users_distinct']:,} 人 / 72h", UP('✔ 达到'), '继续观察是否挤占其他钻石消耗（未核）'],
    ['付费玩家在卡册上约 $30~40（全期，含钻石）', '全期人均 $30~40', f"72h 现金 ARPPU {usd(tot['arppu'])}；超R {usd(cc['1超R']['arppu'])}", MID('期中，未到判定时点'), f'期末按 21 天复跑；现金 D0→D2 {100*(d2["cash_cb"]/d0["cash_cb"]-1):+.0f}%，主要是鉴赏证一次性'],
    ['通行证为主付费（$19.99；v2 曾提 $29.99，用户 11-18 定维持 $19.99）', '鉴赏证是现金主力', f"{g['iap'][5]['buyers']} 人 {usd(g['iap'][5]['rev'])}，占现金线 {pct(g['iap'][5]['rev']/tot['rev'])}；中R 以下 1 人", MID('部分'), '只卖动超R；价格维持 $19.99 不算问题'],
    ['每日小额复购（三档 + 一键全买）', '每日有人复购', f"买过每日 {tot['daily_buyers']} 人，两天以上 {tot['daily_repeat_2days']} 人；当日付费率 {pct(d0['pay_rate'])}→{pct(d1['pay_rate'])}", MID('部分'), '复购在，但基本是超R/大R'],
    ['把免费/中低 R「养到差几张」', '中位玩家接近集齐前几章', f"持卡中位 {col['median_cards']:.0f}/54；第 1 章完成 {pct(ch[0]['done_rate_holder'])}；非R 持卡中位 {col['by_r']['5非R']['median']:.0f}", DN('✘ 没达到'), '免费卡箱供给少，后续活动卡箱未开出'],
    ['修复后重付费最快约 D2 集齐（11-16 sim）', '不出现上线即齐', f"全齐 {dvp['done']} 人，最近一个完整日 {crc['book_done_by_day'][-2]['d'][5:]} 仍有 {crc['book_done_by_day'][-2]['u']} 人/天；鉴赏证买家 {pct(dvp['done_rate_pass'])} 已齐", MID('和模型一致'), '后果：头部已没东西可买'],
    ['重复卡出路：回收→鉴赏星商店', '回收有人用', f"{soc['recycle_users']} 人回收 {soc['recycle_total']:,} 张，星花掉 {pct(soc['stars_spent']/soc['stars_earned'])}", UP('✔ 达到'), '—'],
    ['尾段 $9.99 冲刺（10-30 v2 计划）', '后段补高星', '现配置里没有', MID('待确认'), '设计文档写过，是否还做需用户确认，暂不判「没落地」'],
]
s5 = f'''<section id="s5"><h2>5. 设计对账：设计 vs 实际</h2>
{note(f"窗口：{WINM}；收集类用 {WINC}。{SVR}。设计来源：产出-数值设计\\X3_节日集卡册搬运\\README_留底.md 决策表（10-26）、验收_20261030\\修订v2_业务目标与阅读顺序.md、集齐过快修复_20261116\\README.md。")}
{big("8 条里 2 条达到、1 条没达到、4 条部分/期中、1 条待确认（普通价一键全买已按设计砍掉，不计）。", "做到的是钻石消耗和回收出口；没做到的是让中低 R 收集起来。这个模块现在是「头部 + 钻石」型，不是拉宽型。", ' <a href="#s6">→建议</a>')}
{table(['设计动作', '设计预期', '实际（72h）', '达到了吗', '为什么 / 下一步'], dz, 'wrap dz')}
{note('判定规则：有数字目标的按数字判；没有数字目标的按设计意图定性判；全期目标在期中只标「期中」。配色：好=红，坏=绿，中性=黑。')}
</section>'''

# ---------- §6 建议 ----------
s6h = f'''<section id="s6"><h2>6. 剩下时间（到 12-06）的建议</h2>
{note(f"依据窗口：{WINM}；剩余约 17 天（到 12-06）。{SVR}。")}
{big("不给头部加量，补中低 R 的卡箱，后段发补缺。", f"头部（{dvp['done']} 人全齐，超R 占 {col['by_r']['1超R']['full54']}）已经没有收集目标；中低 R 卡在张数（中位 {col['median_cards']:.0f} 张），而不是某张卡。", ' <a href="#s3">→卡点</a>')}
<ol class="recs">
<li><b>P0 让已配的卡箱渠道按时开出来</b>：巡游集市 P2–P4（101359–101361，每期蓝 8 / 紫 3）、限时抢购 101049 / 101051 的阶段奖（蓝紫各 1）、命运轮兑换 103793（蓝 5 币×30 / 紫 20 币×10）都已配卡箱，截至水位都没入账。先核 iGame 排期，确认它们在 12-06 前会开。</li>
<li><b>P0 最后一周发组定向补缺包</b>（Reward 类型 7，代码现成）：大收藏家已验证「补缺包发早了白发、发在后段才有用」。对象 = 已集 1–4 章但没齐的人（第 1 章差 1 张 {ch[0]['near8']} 人，第 5 章差 1 张 {ch[4]['near8']} 人）。</li>
<li><b>P0 处理 {opt['unused_total']} 个没用的自选</b>：{opt['unused_users']} 人未用、{opt['unused_ge2_users']} 人压着 ≥2 个。先核 !5571（卡图可点，客户端 DLC）和有效期延到卡册截止（服务端）是否已上线；再发一次提示（红点/邮件）。</li>

<li><b>P1 不再放宽自选、不再加红箱</b>：6★ 获得里自选已占 {s6['optional']} 张（随机箱 {s6['random_box']}），再放宽只会让头部更快毕业。</li>
<li><b>P2 期末复跑</b>：按 21 天看 $30~40 目标、鉴赏证买家后续是否还买每日礼包；钻石是否挤占其他钻石消耗（本次未核）。</li>
</ol>
</section>'''

# ---------- §7 未核 ----------
s7 = f'''<section id="s7"><h2>7. 待人工补充 / 未核</h2>
{note('窗口：同上。以下各项本次无法用数据或配置钉死。')}
<ul>
<li>官方 R 级表 dl_user_rlevel_all_info 本次 Access Denied，改用累计付费自定义 R 级，与往期报告 R 级不可直接比。</li>
<li>结束时间 12-06 来自用户；iGame 部署单（106113 / 106911 / 106153 的 endTime）未核。</li>
<li>11-16 抽卡改独立抽（df !5629）的热更生效时刻未核；自选修复 !5571/!5572 是否已发 DLC/热更未核。</li>
<li>AI-44605 单内容未读，只按「自选宝箱大量未用」这一现象核了数据。</li>
<li>限时抢购 / 命运轮 / 鱼币兑换 / 巡游集市 P2–P4 的上线排期未核（只确认截至水位没有卡箱入账）。</li>
<li>钻石消耗里免费钻 vs 充值钻的比例、是否挤占其他钻石消耗，未核。</li>
<li>没有往期节日册，同天数对比无法做（见第 4 章）。</li>
</ul></section>'''

# ---------- §8 口径 ----------
s8 = f'''<section id="s8"><h2>8. 口径附录</h2>
<ul class="small">
<li>数据截止：{M['watermark_utc']}（北京 {M['watermark_bj']}）。</li>
<li>主窗：{M['window_main_utc']}；预热段：{M['window_pre_bj']}。</li>
<li>{M['r_level']}。</li>
<li>收入 = sum(pay_price)，pay_status=1；总付费人数另加 actual_charge&gt;0（剔测试单）。钻石等值 500 钻 = $1，不是现金。</li>
<li>打开节日册 = ods_pb_user_event ui_win 的 win=UICardBookFestival。</li>
<li>来源：{SRC_HIST}；{SRC_CFG}；{SRC_DW}。</li>
<li>本案口径文档：口径统一.md；数字真源：gt.json（compute.py 生成）；本页由 gen_html.py 渲染，audit.py 校验。</li>
</ul></section>'''

CSS = '''
:root{--bg:#fff;--fg:#1d1d1f;--mut:#6b6b70;--line:#e3e3e8;--card:#f6f6f8;--bar:#8a94a6;--hi:#c0392b;--up:#c62828;--dn:#2e7d32;--y:#fff6d6;--yb:#e0b100;--b:#eaf2ff;--bb:#3b73c4}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#151517;--fg:#ececf0;--mut:#a0a0a8;--line:#2c2c31;--card:#1e1e22;--bar:#6f7a8c;--hi:#ef6b5b;--up:#ef6b5b;--dn:#66bb6a;--y:#3a3218;--yb:#c99a00;--b:#17253a;--bb:#5b8fd8}}
:root[data-theme="dark"]{--bg:#151517;--fg:#ececf0;--mut:#a0a0a8;--line:#2c2c31;--card:#1e1e22;--bar:#6f7a8c;--hi:#ef6b5b;--up:#ef6b5b;--dn:#66bb6a;--y:#3a3218;--yb:#c99a00;--b:#17253a;--bb:#5b8fd8}
body{background:var(--bg);color:var(--fg);font:15px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;margin:0;padding:0 16px}
main{max-width:1040px;margin:0 auto;padding:24px 0 60px}
h1{font-size:24px;margin:8px 0}h2{font-size:19px;margin:36px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.sub{color:var(--mut);font-size:13px}.one{background:var(--y);border-left:4px solid var(--yb);padding:12px 14px;margin:14px 0;font-size:16px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:14px 0}
.kpi{background:var(--card);border-radius:8px;padding:12px}.kv{font-size:22px;font-weight:700}.kl{font-size:12.5px;color:var(--mut)}
.bigcon{background:var(--y);border-left:4px solid var(--yb);padding:10px 12px;margin:10px 0}
.vc{background:var(--b);border-left:4px solid var(--bb);padding:8px 12px;margin:14px 0 6px}
.lead{margin-right:4px}.up{color:var(--up)}.dn{color:var(--dn)}
.note{color:var(--mut);font-size:12.5px;margin:4px 0}
.tw{overflow-x:auto;margin:6px 0}table{border-collapse:collapse;font-size:13px;min-width:100%}
th,td{border:1px solid var(--line);padding:4px 7px;text-align:right;white-space:nowrap}th{background:var(--card)}
td:first-child,th:first-child{text-align:left}
table.wrap td,table.wrap th{white-space:normal;text-align:left}table.dz td:nth-child(1){width:22%}table.dz td:nth-child(4){width:12%}
details{margin:6px 0 14px}summary{cursor:pointer;color:var(--bb);font-size:13px}
svg.chart{max-width:100%;height:auto}svg .t{font-size:11px;fill:var(--fg)}
.small{font-size:12.5px;color:var(--mut)}.recs li{margin:6px 0}
'''
page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五集卡册回归</title><style>{CSS}</style></head><body><main>
<h1>X3 黑五节日集卡册「金秋黑金鉴藏册」期中回归</h1>
<div class="sub">AO 106113 · ChainPack 920 · 册 1081002 ｜ 数据截止 {M['watermark_utc']}（北京 11-19 08:00 前）｜ 主窗 72 小时 ｜ 只读，未改配置/代码</div>
<div class="one">{one}</div>
{kpi}
<p class="small">目录：<a href="#s1">1 渗透</a> · <a href="#s2">2 付费</a> · <a href="#s3">3 卡片</a> · <a href="#s4">4 对比</a> · <a href="#s5">5 设计对账</a> · <a href="#s6">6 建议</a> · <a href="#s7">7 未核</a> · <a href="#s8">8 口径</a></p>
{s1}{s2}{s3}{s4}{s5}{s6h}{s7}{s8}
</main></body></html>'''
out = P / 'X3_黑五集卡册回归_FINAL.html'
out.write_text(page, encoding='utf-8')
print(out, len(page))
