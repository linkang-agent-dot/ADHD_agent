"""gt.json -> ../X3_黑五_折扣券一期回归_FINAL.html（只读 gt.json；图全部内联 SVG，单文件自包含）。"""
import json, os, html, re
H = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(H, '..', 'gt.json'), encoding='utf-8'))
O, F, R, CV, UO, D = G['overall'], G['funnel'], G['roi'], G['cov'], G['user_origin'], G['did']
e = html.escape


def m(x, d=0):
    return f"${x:,.{d}f}"


def pct(x, d=1):
    return f"{x * 100:.{d}f}%"


def rel(a, b):
    return f"{(a / b - 1) * 100:+.0f}%"


def big(lead, t, link=None):
    a = f' <a class="cl" href="#{link[0]}">→{link[1]}</a>' if link else ''
    return f'<div class="bigcon"><b class="lead">{lead}</b> {t}{a}</div>'


def small(lead, t):
    return f'<div class="smcon"><b>{lead}</b> {t}</div>'


def note(t):
    return f'<p class="note">{t}</p>'


def table(head, rows, cls=''):
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def fold(t, inner):
    return f'<details><summary>{t}</summary>{inner}</details>'


def chips(gid, views):
    bt = ''.join(f'<button class="chip{" on" if i == 0 else ""}" data-g="{gid}" data-v="{i}">{e(n)}</button>' for i, (n, _) in enumerate(views))
    def lead_first(c):
        mm = re.search(r'<div class="smcon">.*?</div>', c, re.S)
        return (mm.group(0) + c[:mm.start()] + c[mm.end():]) if mm else c
    vs = ''.join(f'<div class="view{" on" if i == 0 else ""}" data-g="{gid}" data-v="{i}">{lead_first(c)}</div>' for i, (_, c) in enumerate(views))
    return f'<div class="chips">{bt}</div>{vs}'


def bars(items, w=640, h=220, fmt=lambda v: f'{v:,.0f}', hl=None, series=None):
    """items: [(label, v1[, v2])]；series=两组名时画分组柱。"""
    n = len(items); k = len(items[0]) - 1
    mx = max(max(it[1:]) for it in items) or 1
    pl, pb, pt = 8, 34, 18
    bw = (w - pl * 2) / n
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for i, it in enumerate(items):
        x0 = pl + i * bw
        if hl and hl(it[0]):
            out.append(f'<rect x="{x0:.1f}" y="0" width="{bw:.1f}" height="{h - pb + 4}" class="hlbg"/>')
        for j in range(k):
            v = it[1 + j]; bh = (h - pb - pt) * v / mx
            bx = x0 + bw * 0.15 + j * bw * 0.7 / k; bwj = bw * 0.7 / k - 1
            out.append(f'<rect x="{bx:.1f}" y="{h - pb - bh:.1f}" width="{bwj:.1f}" height="{bh:.1f}" class="s{j}"><title>{e(str(it[0]))}: {fmt(v)}</title></rect>')
            out.append(f'<text x="{bx + bwj / 2:.1f}" y="{h - pb - bh - 3:.1f}" class="vl">{fmt(v)}</text>')
        out.append(f'<text x="{x0 + bw / 2:.1f}" y="{h - pb + 16}" class="xl">{e(str(it[0]))}</text>')
    if series:
        out.append(''.join(f'<rect x="{w - 170 + j * 85}" y="2" width="10" height="10" class="s{j}"/><text x="{w - 156 + j * 85}" y="11" class="lg">{e(s)}</text>' for j, s in enumerate(series)))
    out.append('</svg>')
    return ''.join(out)


# ---------- 数字 ----------
def conv(fam, i, k):
    st = G['chain_steps'][fam]; return pct(st[i + 1][k] / st[i][k], 0)
LUO, WA = '航海罗盘连锁 2071xx', '挖孔打捞铲连锁 2085xx'
STEPTXT = (f"航海罗盘 $4.99→$9.99 {conv(LUO,0,'win_buyers')} vs {conv(LUO,0,'pre_buyers')}、$9.99→$19.99 {conv(LUO,1,'win_buyers')} vs {conv(LUO,1,'pre_buyers')}；"
           f"挖孔 $9.99→$19.99 {conv(WA,1,'win_buyers')} vs {conv(WA,1,'pre_buyers')}")
NHELD = G['full_price_orders']['by_reason'].get('持券原价：没用券（取消勾选或金砖不足弹窗走原价，分不出，未验证）', 0)
cov_pr_w, cov_pr_p = R['cov_payrate_win'], R['cov_payrate_pre']
HWT = G['halloween']['lift_total_new']; HW8 = G['halloween']['lift_like8_full']
VR = G['halloween']['verdict_range']; SEN = G['halloween']['sensitivity']
_cw = G['cov']['win_rev']; _L = G['halloween']['like8']; _bw = _L['bf_win|bf82']
_b_hi = _cw - SEN[2]['total_lift']; _b_lo = _cw - SEN[0]['total_lift']
_pr_lo = _L['bf_pre|bf82']['payrate'] * (_L['hw_win|hw102']['payrate'] / _L['hw_pre|hw102']['payrate']); _pr_hi = _L['bf_pre|bf82']['payrate']
plain_tbl = ('<div class="hero" style="margin-top:10px"><b>付费效果提升了多少（大白话）</b>'
  '<table><tr><th>看什么</th><th>有券（黑五 11-26~28）</th><th>没券本来会卖（万圣同时段推算）</th><th>提升</th></tr>'
  f'<tr><td>13 个挂券礼包 3 天收入</td><td>${_cw:,.0f}</td><td>${_b_lo:,.0f}~{_b_hi:,.0f}</td><td><b>+{(_cw/_b_hi-1)*100:.0f}%~+{(_cw/_b_lo-1)*100:.0f}%</b>，多收 ${SEN[2]["total_lift"]:,.0f}~{SEN[0]["total_lift"]:,.0f}</td></tr>'
  f'<tr><td>付费玩家里买这批包的比例（8 个可比包）</td><td>{_bw["payrate"]*100:.1f}%</td><td>{_pr_lo*100:.1f}%~{_pr_hi*100:.1f}%</td><td><b>约 ×{_bw["payrate"]/_pr_hi:.1f}~×{_bw["payrate"]/_pr_lo:.1f}</b></td></tr>'
  f'<tr><td>全游戏 3 天总收入（82 服 ${_bw["rev_total"]:,.0f}）</td><td colspan="2">多收部分占总收入</td><td><b>约 +{SEN[2]["total_lift"]/_bw["rev_total"]*100:.1f}%~+{SEN[0]["total_lift"]/_bw["rev_total"]*100:.1f}%</b></td></tr>'
  f'<tr><td>付费人数</td><td>{G["halloween"]["like8"]["bf_win|bf82"]["payers"]:,}</td><td>—</td><td><b>没变</b>（同服开场前 3 天 1,573）</td></tr></table>'
  '<div style="font-size:12px;opacity:.75">区间来自万圣基线的三档假设（大富翁换期，见 3b）。分母：购买率 ÷ 黑五 82 服窗口付费玩家 1,559；基线购买率 = 黑五窗前购买率 × 万圣同周期购买率倍数（取「掉」与「不掉」两端）。让利 $1,483，扣掉仍净赚。</div></div>')
headline = (f'<b class="up">折扣券有效果：拿万圣同一时段（不发券）当基线，每让出 $1 换回约 ${VR["low"]:.1f}~{VR["high"]:.1f}（保守法 ${VR["conservative"]:.2f}），3 天多卖约 {m(SEN[2]["total_lift"])}~{m(SEN[0]["total_lift"])}，让利 {m(F["give"])}。</b> '
            f'但多出来的钱几乎全来自老付费玩家多买几次挂券礼包（主要是超R），82 服付费人数 {O["payers_win"]:,} vs 开场前 {O["payers_pre"]:,} 没变，没拉来新付费。'
            f'区间来源：万圣同期这批大富翁礼包不发券会往下掉（×{HW8["hw_trend"]:.2f}，其中一部分是大富翁换期），换期对齐后 ×{SEN[1]["hw_trend"]:.2f}、假设完全不掉 ×1.00；黑五用券后 ×{HW8["bf_trend"]:.2f}。'
            f'第 2 期照现配置开，靶定「挂券礼包复购」，别指望拉新。'
            f' <a class="cl" href="#c3h">→万圣基线与区间</a> <a class="cl" href="#c2">→谁在用券</a> <a class="cl" href="#c1">→拉宽拉深</a>')

kpis = [('挂券礼包收入（3 天）', m(CV['win_rev']), f'开场前 3 天 {m(CV["pre_rev"])}，{rel(CV["win_rev"], CV["pre_rev"])}', 'up'),
        ('挂券礼包购买率（÷付费玩家）', pct(cov_pr_w), f'开场前 {pct(cov_pr_p)}，{rel(cov_pr_w, cov_pr_p)}', 'up'),
        ('增量 / 让利（万圣无券基线）', f'{m(HWT["total_lift"])} / {m(F["give"])}', f'每让 $1 换回 ${VR["low"]:.2f}~{VR["high"]:.2f}（保守 ×1.25 法 ${R["lift_per_give_adj"]:.2f}）', 'up'),
        ('82 服付费人数', f'{O["payers_win"]:,}', f'开场前 3 天 {O["payers_pre"]:,}，{rel(O["payers_win"], O["payers_pre"])}', '')]
kpi_html = ''.join(f'<div class="kpi"><div class="kt">{a}</div><div class="kv {c}">{b}</div><div class="ks">{s}</div></div>' for a, b, s, c in kpis)

SRC = ('来源：①往期 未核：X3 首次上线「折扣券」，无同形式先例回归；口径沿用姊妹案 X3_黑五_双倍券回归_20261130\\口径统一.md、黑五福箱 11-23 口径统一.md '
       '②ActvOnline/Pack/PackAllowance/ActvTask/Reward@origin/master 5eb3d0f2c07 + GiftMeta.cs HandleGiftReward / GiftMeta.CouponRebate.cs '
       '③sql\\q1~q5_fetch.py（TRINO_HF v1090，2026-11-30 跑数）')

# ---------- 章注 ----------
def scope(den):
    return note(f'<b>窗口</b>：用券 3 天 = 北京 11-26 08:00~11-29 08:00；开场前 3 天 = 11-23 08:00~11-26 08:00 · <b>服段</b>：82 服（窗口内有领券记录的服）· <b>分母</b>：{den}')


# ---------- 章 1：拉宽还是拉深 ----------
daily = [d for d in G['daily'] if d['gd'] >= '2026-11-16']
ch1_views = [
    ('挂券礼包逐日', bars([(d['gd'][5:], d.get('cov', {}).get('rev', 0)) for d in daily], fmt=lambda v: f'{v:,.0f}',
                     hl=lambda x: x in ('11-26', '11-27', '11-28')) +
     small('开券 3 天明显高一截。', f'挂券礼包日收入 11-26~28 为 {", ".join(m(d["cov"]["rev"]) for d in daily if d["gd"] in ("2026-11-26", "2026-11-27", "2026-11-28"))}，开场前 3 天日均 {m(CV["pre_rev"] / 3)}；'
           f'券收回后的 11-29（航海 P3/挖孔最后一天，原价）{m(R["post_day_1129"]["rev"])} / {R["post_day_1129"]["u"]} 人，买家回到开场前水平。') +
     note('浅色底 = 用券窗口。北京 08:00 切日；82 服。11-16~22 挖孔未开，只有航海两族在卖。')),
    ('买家与付费人数', bars([(d['gd'][5:], d.get('cov', {}).get('u', 0)) for d in daily], hl=lambda x: x in ('11-26', '11-27', '11-28')) +
     small('挂券礼包买家翻倍，大盘付费人数不动。', f'挂券礼包 3 天去重买家 {CV["win_buyers"]} vs {CV["pre_buyers"]}（{rel(CV["win_buyers"], CV["pre_buyers"])}）；同期 82 服付费玩家 {O["payers_win"]:,} vs {O["payers_pre"]:,}，'
           f'活跃 {O["active_win"]:,} vs {O["active_pre"]:,}，付费率 {pct(O["payrate_win"])} vs {pct(O["payrate_pre"])}。用券人 {UO["used_total"]} 个里 {UO["used_pre_payer"]} 个开场前 3 天就付过费，开场前累计付费为 0 的 {UO["used_ltv0"]} 人。') +
     note('柱 = 当日挂券礼包去重买家。付费率 = 付费人数 ÷ 同窗活跃。')),
    ('价位结构', bars([(k, CV['tier_pre'].get(k, 0), CV['tier_win'][k]) for k in CV['tier_win']], series=['开场前3天', '用券3天']) +
     small('没有往高价位走。', f'挂券礼包按原价位的单量分布两窗几乎同形，平均原价 ${CV["avg_list_win"]} vs ${CV["avg_list_pre"]}；$49.99/$99.99 两档合计 {CV["tier_win"]["49.99"] + CV["tier_win"]["99.99"]} 单 vs {CV["tier_pre"]["49.99"] + CV["tier_pre"]["99.99"]} 单。'
           f'人均单数 {CV["orders_per_buyer_win"]} vs {CV["orders_per_buyer_pre"]}——多出来的是「同档多买几次」，不是「买更贵的」。') +
     note('按原价位归档（用券单按其原价位计）。')),
    ('档间转化', table(['族', '价位', '买家 用券3天', '买家 开场前3天', '下一档转化 用券', '下一档转化 开场前'],
                    [[fam if i == 0 else '', f'${s["price"]}', s['win_buyers'], s['pre_buyers'],
                      (pct(st[i + 1]['win_buyers'] / s['win_buyers'], 0) if i + 1 < len(st) and s['win_buyers'] else '—'),
                      (pct(st[i + 1]['pre_buyers'] / s['pre_buyers'], 0) if i + 1 < len(st) and s['pre_buyers'] else '—')]
                     for fam, st in G['chain_steps'].items() for i, s in enumerate(st)]) +
     small('档间转化大体没变，变的是入口档人数。', STEPTXT + ' 有改善但样本小（n&lt;15 波动大）。设计「券目标盯档间转化」：只在挖孔一档看到，未验证。') +
     note('连锁严格逐档买；同一人跨天可在同档重复买（每日刷新）。买家按窗口去重。')),
]
ch1 = (f'<h2 id="c1">1 · 拉宽还是拉深</h2>' +
       big('挂券礼包上是拉宽（买家翻倍），整体既没拉宽也没拉深。',
           f'挂券礼包购买率 {pct(cov_pr_p)} → {pct(cov_pr_w)}、付费玩家 ARPU ${R["cov_arpu_payer_pre"]:.2f} → ${R["cov_arpu_payer_win"]:.2f}；但大盘付费人数 {rel(O["payers_win"], O["payers_pre"])}、价位结构不变。'
           f'拆开看：付费玩家 ARPU ×{R["cov_arpu_payer_win"] / R["cov_arpu_payer_pre"]:.2f} = 购买率 ×{cov_pr_w / cov_pr_p:.2f} × ARPPU ×{R["cov_arppu_win"] / R["cov_arppu_pre"]:.2f}（${R["cov_arppu_pre"]}→${R["cov_arppu_win"]}）；'
           f'ARPPU 里人均单数 ×{CV["orders_per_buyer_win"] / CV["orders_per_buyer_pre"]:.2f}、实付客单 ${R["paid_ticket_pre"]}→${R["paid_ticket_win"]}（{rel(R["paid_ticket_win"], R["paid_ticket_pre"])}，折扣造成），原价客单 ${CV["avg_list_pre"]}→${CV["avg_list_win"]} 没动。', ('c1v', '看逐日与价位')) +
       scope('付费率 = 付费人数 ÷ 同窗 82 服活跃；挂券礼包购买率 / 付费玩家 ARPU = 挂券礼包买家 / 收入 ÷ 同窗 82 服全部付费玩家（1,559；开场前 1,573）；ARPPU = 收入 ÷ 挂券礼包买家') +
       '<span id="c1v"></span>' + chips('c1', ch1_views) + note(SRC))

# ---------- 章 2：发券 / 用券 / 返券 ----------
br = G['by_r']
fun_items = [('领券人', O['claimers']), ('其中窗内付费', O['payers_win_claimed']), ('用过券', F['use_users']),
             ('用≥2次', sum(v for k, v in F['uses_hist'].items() if int(k) >= 2)), ('用≥4次', sum(v for k, v in F['uses_hist'].items() if int(k) >= 4)), ('返券触顶', F['capped_users'])]
rrows = [[x['tier'], f'{x["claimers"]:,}', f'{x["payers_win"]:,}', f'{x["claimed_payers"]:,}', x['use_users'], pct(x['use_rate_claimers']) if x['use_rate_claimers'] is not None else '—',
          pct(x['use_rate_payers']) if x['use_rate_payers'] is not None else '—', x['disc_orders'], x['rebate'], x['capped'],
          m(x['cov_rev']), x['cov_buyers'], pct(x['cov_payrate']) if x['cov_payrate'] is not None else '—',
          f'${x["cov_arpu_payer"]:.2f}' if x['cov_arpu_payer'] is not None else '—', f'${x["cov_arppu"]:.2f}', m(x['cov_rev_pre']), m(x['give']),
          f'${x["give"] / x["use_users"]:.2f}' if x['use_users'] else '—'] for x in br]
ch2_views = [
    ('漏斗', bars(fun_items) + small('领券的人很多，用券的人很少。', f'活跃 {O["active_win"]:,} 人里 {O["claimers"]:,} 人领了券（{pct(O["claim_rate_active"])}），用过券的 {F["use_users"]} 人 = 领券人的 {pct(F["use_rate_claimers"])}、领券付费玩家的 {pct(F["use_rate_claimed_payers"])}。'
                                            f'按张数：发出 {2 * F["claim_each"]:,} 张 + 返券 {F["rebate"]} 张，用掉 {F["use_total"]} 张（{pct(F["coupon_use_rate"])}），期末回收 {F["recycled_both"]:,} 张。') +
     note('领券 = Item_1278/1279 activity_reward（一人各 1 张）；用券 = buy_gift 扣券；返券 = coupon_rebate；回收 = item_op_activity_close_item_recycle|103745。')),
    ('分 R 级', table(['R 级', '领券人', '窗内付费', '其中领券', '用券人', '用券率 ÷领券人', '用券率 ÷领券付费', '用券单', '返券', '触顶', '挂券礼包收入', '买家', '购买率 ÷窗内付费', '付费玩家ARPU', 'ARPPU', '开场前3天收入', '让利', '人均让利'], rrows) +
     small('用券几乎只有超R。', f'超R 用券率 {pct(br[0]["use_rate_payers"])}（÷领券付费）、大R {pct(br[1]["use_rate_payers"])}、中R {pct(br[2]["use_rate_payers"])}、小R {pct(br[3]["use_rate_payers"])}；非R 领券 {br[4]["claimers"]:,} 人、用券 0。'
           f'超R 拿走让利 {m(br[0]["give"])}（{br[0]["give"] / F["give"] * 100:.0f}%）。中小R 样本 n&lt;15，波动大。') +
     note('分母：用券率 ÷领券人 = 该档领券人；用券率 ÷领券付费 = 该档窗内付费且领了券的人（合计 1,508）；购买率 / 付费玩家ARPU ÷ 该档窗内全部付费玩家（合计 1,559）；ARPPU ÷ 该档挂券礼包买家；人均让利 ÷ 该档用券人。R 级 = 开场前累计付费固定档（官方 R 级表当天无权限），不可与往期官方 R 级直比。5 档合计已校验 = 合计行。')),
    ('返券次数', bars([(k, v) for k, v in F['uses_hist'].items()]) +
     small('上限 10 次几乎碰不到。', f'用券次数分布：1 次 {F["uses_hist"].get("1", 0)} 人、2~3 次 {F["uses_hist"].get("2", 0) + F["uses_hist"].get("3", 0)} 人、≥4 次 {sum(v for k, v in F["uses_hist"].items() if int(k) >= 4)} 人；用满 12 次（返券触顶）{F["capped_users"]} 人，全是超R。'
           f'人均让利 ${R["give_per_user"]}/用券人，单人最多 {m(R["max_give_user"])}，远低于设计最坏 $277/人/期。触顶后 3 人又按原价买了 {G["full_price_orders"]["by_reason"].get("返券触顶后手里已无券", 0)} 单——上限没挡住他们继续买。') +
     note('横轴 = 每人本期用券次数（含初始 2 张）；返券 = 用券次数 − 触顶后不返。')),
]
ch2 = (f'<h2 id="c2">2 · 发券、用券、返券（分 R 级）</h2>' +
       big('用券率远低于设计假设，返券上限不是瓶颈。', f'设计按「使用率 50%」倒推张数，实际领券人用券率 {pct(F["use_rate_claimers"])}、领券付费玩家 {pct(F["use_rate_claimed_payers"])}；'
           f'返券让一半用券人买了 2 次以上（{sum(v for k, v in F["uses_hist"].items() if int(k) >= 2)}/{F["use_users"]}），这是复购的主要来源；上限 10 只卡到 {F["capped_users"]} 人；人均让利 ${R["give_per_user"]}。', ('c2v', '看分 R 级')) +
       scope('用券率 ÷ 领券人（7,563）与 ÷ 领券的窗内付费玩家（1,508）两口径；张数用券率 ÷（发券 2×领券人 + 返券）；分 R 表各列分母见表注') +
       '<span id="c2v"></span>' + chips('c2', ch2_views) + note(SRC))

# ---------- 章 3：让利成本 vs 增量 ----------
GWD = G['grp_window']


def gwrow(k):
    a, b = GWD.get('pre_' + k), GWD.get('win_' + k)
    f = lambda x, fn: fn(x) if x else '—'
    return [f(a, lambda x: m(x['rev'])), f(b, lambda x: m(x['rev'])), f(a, lambda x: x['u']), f(b, lambda x: x['u']),
            f(a, lambda x: pct(x['payrate'])), f(b, lambda x: pct(x['payrate'])), f(a, lambda x: f'${x["arpu"]:.2f}'), f(b, lambda x: f'${x["arpu"]:.2f}'),
            f(a, lambda x: f'${x["arppu"]:.2f}'), f(b, lambda x: f'${x["arppu"]:.2f}')]

roi_items = [('开场前3天', R['cov_rev_pre']), ('按大盘抬升应有', R['adj_expected']), ('用券3天实际', R['cov_rev_win']), ('让利', R['give'])]
did_rows = [['用券人', D['users']['n'], m(D['users']['pre']), m(D['users']['win']), f"{m(D['users']['pre']/D['users']['n'],2)} / {m(D['users']['win']/D['users']['n'],2)}", f'×{D["users"]["ratio"]}', f'×{D["users"]["ratio_noncov"]}'],
            ['领券没用的人', D['nonusers_claimed']['n'], m(D['nonusers_claimed']['pre']), m(D['nonusers_claimed']['win']), f"{m(D['nonusers_claimed']['pre']/D['nonusers_claimed']['n'],2)} / {m(D['nonusers_claimed']['win']/D['nonusers_claimed']['n'],2)}", f'×{D["nonusers_claimed"]["ratio"]}', f'×{D["nonusers_claimed"]["ratio_noncov"]}']]
for t in ['超R', '大R']:
    a, b = D['users_by_r'][t], D['nonusers_by_r'][t]
    did_rows.append([f'{t} 用券 / 没用', f'{a["n"]} / {b["n"]}', f'{m(a["pre"])} / {m(b["pre"])}', f'{m(a["win"])} / {m(b["win"])}', f'{m(a["pre"]/a["n"],2)}→{m(a["win"]/a["n"],2)} / {m(b["pre"]/b["n"],2)}→{m(b["win"]/b["n"],2)}', f'×{a["ratio"]} / ×{b["ratio"]}', f'×{a["ratio_noncov"]} / ×{b["ratio_noncov"]}'])
ch3_views = [
    ('增量对让利', bars(roi_items, fmt=lambda v: f'${v:,.0f}') +
     small('净增量略高于让利。', f'粗增量 {m(R["raw_lift"])}（A 法 {m(R["a_method_lift"])}）；按同窗「其他付费」×{R["other_uplift"]:.2f} 扣掉黑五/感恩节整体抬升后 {m(R["adj_lift"])}，让利 {m(F["give"])}（折扣率 {pct(F["give_rate"])}），'
           f'比值 {R["lift_per_give_adj"]:.2f}。增量订单约 {R["incr_orders"]:.0f} 单 = 用券单的 {pct(R["incr_share_of_coupon_orders"], 0)}（设计假设增量率 50%，量级相符，依赖未验证的抬升倍数）。') +
     note('应有 = 开场前 3 天挂券礼包收入 × 同 82 服其他付费本窗/前窗倍数。「其他」不含挂券礼包、双倍券专区、3735。抬升倍数混入了 3735 外的感恩节/黑五效应，调整增量只作量级，数值未验证。')),
    ('有没有挤掉别处', table(['人群（两窗都付过费）', '人数', '开场前3天花费', '用券3天花费', '人均花费 前 / 窗（=该人群付费玩家 ARPU）', '倍数', '扣掉挂券礼包后倍数'], did_rows) +
     small('没看到挤占。', f'用券人扣掉挂券礼包后的其他花费 ×{D["users"]["ratio_noncov"]}，高于领了券没用的人 ×{D["nonusers_claimed"]["ratio_noncov"]}；超R 内比较同方向。'
           '两组是自选的（愿意用券的人本来就更活跃），只能说「没有挤掉别处」，不能说「券带动了别处」，未验证。') +
     note('人群限定为两窗都付过费的人，付费率按定义恒为 100%，故不列；人均花费即该人群付费玩家 ARPU（分母 = 该行人数）。must_check 10-22 规则：用「两段窗都付过费」的人比，避免把窗内不付费的人混进对照。')),
    ('收入构成', table(['口径', '收入 前', '收入 券', '买家 前', '买家 券', '购买率 前', '购买率 券', 'ARPU 前', 'ARPU 券', 'ARPPU 前', 'ARPPU 券'],
        [[nm] + gwrow(k) for nm, k in [('挂券礼包', 'cov'), ('双倍券专区 3740001~019', 'x2'), ('黑五礼包 3735（前窗未开）', 'bf3735'), ('其他全部付费', 'other')]] +
        [['82 服合计', m(O['rev_pre']), m(O['rev_win']), f'{O["payers_pre"]:,}', f'{O["payers_win"]:,}', '100%', '100%', f'${O["arppu_pre"]:.2f}', f'${O["arppu_win"]:.2f}', f'${O["arppu_pre"]:.2f}', f'${O["arppu_win"]:.2f}']]) +
     small('券类收入拆清：折扣券和双倍券不重叠。', f'两类券挂的礼包无交集（一单最多扣一种券）；双倍券专区本窗 {m(R["x2_rev_win"])} 比前窗 {m(R["x2_rev_pre"])} 低，是专区每 SKU 限购 1 的自然衰减，不归折扣券。3735 本窗 {m(R["bf3735_rev_win"])} 不挂券、不计入。') +
     note('82 服合计本窗 +25%，主要来自「其他」（感恩节/黑五），不是券。')),
]
ch3 = (f'<h2 id="c3">3 · 让利成本 vs 增量收入</h2>' +
       big('达到目的：挂券礼包净增覆盖了让利，没挤占别处花费（本章是保守口径，主口径万圣无券基线见 3b）。', f'净增 {m(R["adj_lift"])} vs 让利 {m(F["give"])}，每 $1 让利换回 ${R["lift_per_give_adj"]:.2f}；体量占 82 服同窗收入 {CV["win_rev"] / O["rev_win"] * 100:.1f}%，是小件。', ('c3v', '看增量与挤占')) +
       scope('增量为挂券礼包族收入差；调整倍数 = 同 82 服「其他付费」本窗 ÷ 开场前 3 天；收入构成表购买率 / ARPU ÷ 同窗 82 服全部付费玩家（1,559 / 1,573），ARPPU ÷ 该组买家') +
       '<span id="c3v"></span>' + chips('c3', ch3_views) + note(SRC))

# ---------- 章 3b：对比万圣同周期（无券基线）----------
HW = G['halloween']; LK = HW['like8']; NL, NC, NT = HW['lift_like8_full'], HW['lift_like8_common'], HW['lift_total_new']


def lk(k):
    return LK[k]


cmp_rows = []
for lab, ss_b, ss_h in [('各自全服段（黑五 82 / 万圣 102）', 'bf82', 'hw102'), (f'共同服段（{HW["align"]["servers"]["common"]} 服）', 'common', 'common')]:
    for wl, wb, wh in [('D13~D15（用券窗口）', 'bf_win', 'hw_win'), ('D10~D12（窗前）', 'bf_pre', 'hw_pre')]:
        b, h = lk(f'{wb}|{ss_b}'), lk(f'{wh}|{ss_h}')
        cmp_rows.append([lab if wl.startswith('D13') else '', wl, f'{b["payers"]:,} / {h["payers"]:,}', f'{b["buyers"]} / {h["buyers"]}', f'{m(b["rev"])} / {m(h["rev"])}',
                         f'{pct(b["payrate"])} / {pct(h["payrate"])}', f'${b["arpu"]:.2f} / ${h["arpu"]:.2f}',
                         f'${b["arppu"]:.2f} / ${h["arppu"]:.2f}', f'{pct(b["share"])} / {pct(h["share"])}'])
bw, hwn, bp, hp = lk('bf_win|bf82'), lk('hw_win|hw102'), lk('bf_pre|bf82'), lk('hw_pre|hw102')
map_rows = [[s['bf'], f'${s["price"]}', s['hw'], s['hw_proxy'] or '—'] for s in HW['sku_map']]
bwc, bpc, hwc, hpc = lk('bf_win|common'), lk('bf_pre|common'), lk('hw_win|common'), lk('hw_pre|common')


def base_pr(b_pre, h_win, h_pre):
    return b_pre['payrate'] * h_win['payrate'] / h_pre['payrate']


lift_rows = [['8 个同 ID 包 · 各自全服段', pct(bw['payrate']), pct(base_pr(bp, hwn, hp)), f'${bw["arpu"]:.2f}', f'${NL["expected"] / bw["payers"]:.2f}',
              m(NL['actual']), m(NL['old_method_expected']), m(NL['old_method_lift']), f'{NL["old_method_per_give"]:.2f}',
              m(NL['expected']), m(NL['lift']), f'{NL["per_give"]:.2f}', m(NL['give'])],
             [f'8 个同 ID 包 · 共同 {HW["align"]["servers"]["common"]} 服', pct(bwc['payrate']), pct(base_pr(bpc, hwc, hpc)), f'${bwc["arpu"]:.2f}', f'${NC["expected"] / bwc["payers"]:.2f}',
              m(NC['actual']), m(NC['old_method_expected']), m(NC['old_method_lift']), f'{NC["old_method_per_give"]:.2f}',
              m(NC['expected']), m(NC['lift']), f'{NC["per_give"]:.2f}', m(NC['give'])],
             ['13 包合计（挖孔 5 包仍用 ×1.25）', pct(cov_pr_w), '—', f'${R["cov_arpu_payer_win"]:.2f}', '—', m(CV['win_rev']), m(R['adj_expected']), m(R['adj_lift']), f'{R["lift_per_give_adj"]:.2f}',
              '—', m(NT['total_lift']), f'{NT["per_give"]:.2f}', m(NT['give'])]]
_L8 = LK
_PA = HW['phase_aligned']
_pr_ratio = [_L8['hw_win|hw102']['payrate'] / _L8['hw_pre|hw102']['payrate'],
             (_PA['win']['buyers'] / _PA['win']['payers']) / (_PA['pre']['buyers'] / _PA['pre']['payers']), 1.0]
sens_rows = [[x['label'], f'×{x["hw_trend"]:.2f}', pct(bw['payrate']), pct(_L8['bf_pre|bf82']['payrate'] * _pr_ratio[i]), f'${bw["arpu"]:.2f}', f'${x["expected"] / bw["payers"]:.2f}', m(x['like8_lift']), f'{x["like8_per_give"]:.2f}', m(x['total_lift']), f'{x["total_per_give"]:.2f}'] for i, x in enumerate(HW['sensitivity'])]
tl_rows = [[x['fest'], x['days'], x['items']] for x in HW['phase_timeline']]
PA = HW['phase_aligned']
ch3h_views = [
    ('同周期关键数', table(['服段', '对齐天', '付费玩家 黑五/万圣', '买家', '收入', '购买率', '付费玩家ARPU', 'ARPPU', '占同窗全游戏收入'], cmp_rows) +
     small('同样这几个包，黑五用券窗口的购买率是万圣同周期的 2 倍。',
           f'8 个同 ID 包：购买率 {pct(bw["payrate"])} vs {pct(hwn["payrate"])}、付费玩家 ARPU ${bw["arpu"]:.2f} vs ${hwn["arpu"]:.2f}（{rel(bw["arpu"], hwn["arpu"])}）、'
           f'ARPPU ${bw["arppu"]:.2f} vs ${hwn["arppu"]:.2f}（{rel(bw["arppu"], hwn["arppu"])}，折扣 + 小额买家变多）、收入占同窗全游戏 {pct(bw["share"])} vs {pct(hwn["share"])}。'
           f'共同 {HW["align"]["servers"]["common"]} 服同方向。') +
     note('表内每格 = 黑五 / 万圣。分母：购买率、付费玩家 ARPU ÷ 同窗该服段全部付费玩家；ARPPU ÷ 该组买家；占比 ÷ 同窗该服段全游戏收入。')),
    ('节日内走势', bars([('黑五 D10~12', bp['arpu']), ('黑五 D13~15', bw['arpu']), ('万圣 D10~12', hp['arpu']), ('万圣 D13~15', hwn['arpu'])], fmt=lambda v: f'${v:.2f}') +
     small('不发券时这几个包到 D13~15 是往下走的。',
           f'万圣同周期付费玩家 ARPU 从 D10~12 到 D13~15 ×{NL["hw_trend"]:.2f}（同期万圣全游戏收入 ×{HW["festival_uplift_hw"]:.2f}，节日在涨、这几个包在掉）；黑五用券后 ×{NL["bf_trend"]:.2f}。'
           '⇒ 原来「跟着节日整体 ×1.25 涨」的假设对这几个包偏高，原增量偏保守。') +
     note('柱 = 8 个同 ID 包的付费玩家 ARPU（各自全服段）。')),
    ('增量重算', table(['口径', '购买率 本窗', '购买率 基线', '付费玩家ARPU 本窗', '付费玩家ARPU 基线', '实际收入', '原法应有（×1.25）', '原法增量', '原法每$1', '万圣基线应有', '新增量', '新每$1', '让利'], lift_rows, 'wrap') +
     small(f'结论更稳：换万圣无券基线后，每 $1 让利换回 ${NT["per_give"]:.2f}（原法 ${R["lift_per_give_adj"]:.2f}）。',
           f'8 个同 ID 包单看：原法只有 {NL["old_method_per_give"]:.2f}（不到打平），万圣基线下 {NL["per_give"]:.2f}；共同服段 {NC["per_give"]:.2f}，稳。'
           f'13 包合计新增量 {m(NT["total_lift"])} vs 原 {m(R["adj_lift"])}。考虑大富翁换期后区间 ${HW["verdict_range"]["low"]:.2f}~${HW["verdict_range"]["high"]:.2f}，保守法 ${R["lift_per_give_adj"]:.2f} 也不亏。') +
     note('分母：购买率、付费玩家 ARPU ÷ 同窗该服段全部付费玩家（黑五 82 服 1,559 / 共同 61 服 1,221）。基线购买率 = 黑五窗前购买率 × 万圣同周期购买率倍数；基线 ARPU = 黑五窗前 ARPU × 万圣同周期 ARPU 倍数；万圣基线应有 = 基线 ARPU × 黑五窗内付费人数。挖孔 5 包万圣同周期没开、无基线，仍用 ×1.25。区间见下一页签「换期核查与敏感性」。')),
    ('换期核查与敏感性', table(['节日', '天', '在开 / 换期'], tl_rows, 'wrap') +
     small(f'×{NL["hw_trend"]:.2f} 里有一部分是大富翁换期，按区间报：每 $1 换回 ${HW["verdict_range"]["low"]:.2f}~${HW["verdict_range"]["high"]:.2f}。',
           f'{HW["eight_pack_relation"]}。万圣 D13 恰好是大富翁 P3 首日，黑五 P3 首日在窗前 D12，相位差 1 天。把万圣窗口后移 1 天对齐相位（窗前 {PA["pre"]["win"]} / 窗口 {PA["win"]["win"]}）后，这 8 包仍 ×{HW["sensitivity"][1]["hw_trend"]:.2f}；极端假设万圣不掉（×1.00）也有 ${HW["verdict_range"]["low"]:.2f}。') +
     table(['基线假设', '万圣倍数', '购买率 本窗', '购买率 基线', '付费玩家ARPU 本窗', '付费玩家ARPU 基线', '8 包增量', '8 包每$1', '13 包合计增量', '13 包每$1'], sens_rows, 'wrap') +
     note(f'8 个同 ID 包全是大富翁线（罗盘连锁、珍宝罐）；大富翁 P3 首日：万圣 = 节日第 13 天（落在对齐窗口首日），黑五 = 第 12 天（落在窗前末日），相位差 1 天，所以按三档基线报区间。分母：购买率、付费玩家 ARPU ÷ 黑五 82 服窗口付费玩家 1,559；基线购买率 = 黑五窗前 8 包购买率 × 万圣对应情景的购买率倍数。服段核查：{HW["server_check"]["verdict"]}（无登录服：{", ".join(HW["server_check"]["no_login"])}）。在开活动按数仓 ods_user_activity 首末参与时刻 + 万圣回归口径统一 §2 大富翁分期。')),
    ('SKU 映射与万圣券核查', table(['黑五挂券包', '价位', '万圣同周期', '代理（不进主口径）'], map_rows, 'wrap') +
     small('万圣没有礼包券，以下为无券基线。', HW['coupon_check']['note'] + ' ' + HW['coupon_check']['allowance_at_hw'] + '。') +
     note(f'代理参考：万圣弹弹乐同价连锁 212102~110 在 D13~15 内（实际只有 D15 一天在卖）{HW["proxy_dig"]["hw_win|hw102"]["buyers"]} 人 / {m(HW["proxy_dig"]["hw_win|hw102"]["rev"])}，开卖首日爆发，不当挖孔基线。')),
]
ch3h = (f'<h2 id="c3h">3b · 以万圣同周期为无券基线：折扣券带来多少增量（主口径）</h2>' +
        big(f'效果好：以万圣同周期（不发券）为基线，每让出 $1 换回约 ${HW["verdict_range"]["low"]:.1f}~{HW["verdict_range"]["high"]:.1f}（保守法 ${HW["verdict_range"]["conservative"]:.2f}），主口径 3 天多带来 {m(NT["total_lift"])}。挂券包在黑五同周期卖得是万圣的约 {bw["arpu"] / hwn["arpu"]:.1f} 倍（按付费玩家 ARPU）。',
            f'万圣同周期没有任何礼包券；同样 8 个包不发券时 D13~15 比 D10~12 掉到 ×{NL["hw_trend"]:.2f}，黑五用券后是 ×{NL["bf_trend"]:.2f}。其中一部分是大富翁换期（换期对齐后 ×{HW["sensitivity"][1]["hw_trend"]:.2f}）。判词从「基本打平略赚」上调为「每让 $1 换回约 $1.6~2.0」。', ('c3hv', '看对比与重算')) +
        note(f'<b>对齐</b>：{HW["align"]["rule"]}；{HW["align"]["bf_win"]} ↔ {HW["align"]["hw_win"]}，窗前 {HW["align"]["bf_pre"]} ↔ {HW["align"]["hw_pre"]}。{HW["align"]["phase_note"]} '
             f'<b>服段</b>：黑五 {HW["align"]["servers"]["bf"]} 服 / 万圣 {HW["align"]["servers"]["hw"]} 服清单，服数不同只比率；共同 {HW["align"]["servers"]["common"]} 服做稳健性。<b>分母</b>：同窗该服段全部付费玩家。') +
        '<span id="c3hv"></span>' + chips('c3h', ch3h_views) +
        note('来源：①X3_万圣_整体回归_20261109\\口径统一.md（节日窗 10-16 起、102 服清单 = x3_halloween_daily.SERVER_FILTER）②PackAllowance/Pack/ActvOnline@origin/master 2aec2d2c689（万圣 D13 前）③sql\\q6_fetch.py / q7_fetch.py（TRINO_HF，2026-11-30 跑数）'))

# ---------- 章 4：线上问题痕迹 ----------
fp = G['full_price_orders']
fp_rows = [[x['t'], x['user'], x['pack'], f'${x["price"]}', x['cur'], 'iOS' if x['ios'] else '安卓', '有' if x['held'] else '无', x['reason']] for x in fp['rows']]
P1 = G['p1_traces']
ch4 = (f'<h2 id="c4">4 · 11-24 三个 P1 在数据里的痕迹</h2>' +
       big('缺券拒发货：数据里没有；其他两个查不到。', f'{P1["coupon_missing"]["evidence"]}。挂券礼包本窗原价单 {CV["win_full"]} 笔，其中「持券却原价」{fp["by_reason"].get("持券原价：没用券（取消勾选或金砖不足弹窗走原价，分不出，未验证）", 0)} 笔是疑似痕迹。', ('c4t', '看逐单')) +
       scope('原价单 = 用券 3 天内挂券礼包 pay_price ≥ 原价的单；「下单时有券」= 按该玩家券流水累加到下单时刻 &gt; 0') +
       table(['问题', '判定', '依据'], [['到账缺券拒发货但提示成功', P1['coupon_missing']['verdict'], P1['coupon_missing']['evidence']],
                                     ['团购计分 5 秒重试无告警', P1['groupbuy_retry']['verdict'], P1['groupbuy_retry']['evidence']],
                                     ['金砖不足弹窗勾选框价不符', P1['toggle_price']['verdict'], P1['toggle_price']['evidence']],
                                     ['（11-26）领券页「无可用礼包」', P1['page_empty_bug']['verdict'], P1['page_empty_bug']['evidence']]], 'wrap') +
       '<span id="c4t"></span>' + fold(f'展开：本窗挂券礼包原价单 {len(fp["rows"])} 笔逐单（按券流水还原下单时手里有没有券）',
            table(['北京时间', '玩家', '礼包', '实付', '币种', '平台', '下单时有券', '归类'], fp_rows) +
            note('归类计数：' + '；'.join(f'{k} {v}' for k, v in fp['by_reason'].items()))) + note(SRC))

# ---------- 设计回溯 ----------
def leaf(name, badge, cls, t):
    return f'<div class="leaf"><b>{name}</b> <span class="badge {cls}">{badge}</span><div>{t}</div></div>'


mind = f'''<div class="mm">
<div class="mmcol"><h4>礼包设计</h4>
{leaf('挂哪些包（罗盘/挖孔/珍宝罐整块挂）', '生效', 'ok', f'三族买家都翻倍左右：罗盘 {CV["by_family"]["航海罗盘连锁 2071xx"]["win"]} vs {CV["by_family"]["航海罗盘连锁 2071xx"]["pre"]} 单、挖孔 {CV["by_family"]["挖孔打捞铲连锁 2085xx"]["win"]} vs {CV["by_family"]["挖孔打捞铲连锁 2085xx"]["pre"]}、珍宝罐 {CV["by_family"]["航海珍宝罐 2800xx"]["win"]} vs {CV["by_family"]["航海珍宝罐 2800xx"]["pre"]} →1·价位结构')}
{leaf('折扣阶梯 20%/25%/30%', '部分', 'mid', '入口档最受用；$49.99/$99.99 只多了十几单，iOS 这两档不能用券 →1·价位结构')}
{leaf('3735 不挂券', '生效', 'ok', '两类券礼包无交集，数据未见冲突 →3·收入构成')}
</div>
<div class="mmcol"><h4>流程体验</h4>
{leaf('登录领券（每期 1 初级 + 1 高级）', '生效', 'ok', f'领券 {O["claimers"]:,} 人 = 活跃 {pct(O["claim_rate_active"])} →2·漏斗')}
{leaf('勾选框默认勾上', '部分', 'mid', f'持券原价 {fp["by_reason"].get("持券原价：没用券（取消勾选或金砖不足弹窗走原价，分不出，未验证）", 0)} 单，分不出是主动取消还是弹窗 BUG →4')}
{leaf('领券页列可用礼包', '未核', 'na', '11-26 查实客户端 BUG 会显示 0 个可用礼包，无曝光打点 →4')}
</div>
<div class="mmcol"><h4>数值设计</h4>
{leaf('使用率 50% 假设', '证伪', 'bad', f'实际 {pct(F["use_rate_claimers"])}（领券人）/ {pct(F["use_rate_claimed_payers"])}（领券付费玩家） →2·漏斗')}
{leaf('增量率 50% 假设', '量级相符·未验证', 'mid', f'调整后增量单 ≈ 用券单的 {pct(R["incr_share_of_coupon_orders"], 0)}（未验证） →3·增量对让利')}
{leaf('返券上限 10 次', '生效', 'ok', f'触顶 {F["capped_users"]} 人，单人最多让利 {m(R["max_give_user"])} →2·返券次数')}
</div></div>'''
design_rows = [
    ['靠券拉节日礼包复购', '挂券礼包人均单数、买家数上升', f'人均 {CV["orders_per_buyer_pre"]}→{CV["orders_per_buyer_win"]} 单，买家 {CV["pre_buyers"]}→{CV["win_buyers"]}', '<span class="up">✔ 达到</span>', '返券是复购来源；第 2 期保留返券'],
    ['券目标盯档间转化', '连锁下一档转化率上升', STEPTXT + '（挖孔小样本）', '<b>部分</b>', '入口档人数涨、档间比例基本不变'],
    ['使用率 50%', '用券人 ÷ 领券人 ≈ 50%', f'{pct(F["use_rate_claimers"])}（÷领券付费 {pct(F["use_rate_claimed_payers"])}）', '<span class="dn">✘ 没达到</span>', '券发给了所有登录的人，99% 非R/中小R 不买 $4.99+ 礼包；张数按付费玩家估'],
    ['增量覆盖让利', '净增 ≥ 让利', f'{m(G["halloween"]["lift_total_new"]["total_lift"])}（万圣无券基线）/ {m(R["adj_lift"])}（保守 ×1.25 法）vs 让利 {m(F["give"])}', '<span class="up">✔ 达到</span>', '两种基线都不亏，见 3b'],
    ['不拉新（未明说，反推）', '—', f'用券人开场前累计 0 付费 {UO["used_ltv0"]} 人', '<b>按意图定性</b>', '想拉宽要挂 $0.99~$2.99 档，当前口径「$4.99 以下不折」与此冲突'],
]
design = (f'<h2 id="c5">5 · 设计回溯</h2>' +
          big('5 条里 2 条达到、1 条部分、1 条没达到、1 条按意图定性。', f'对在「返券带复购」「增量覆盖让利」；没做到的共性是「券发给了全体登录玩家，但挂券礼包只有付费玩家买」，使用率假设偏高约 {0.5 / F["use_rate_claimers"]:.0f} 倍。', ('c2', '看用券漏斗')) +
          scope('设计预期按 11-13 用户定的意图反推；实际值口径同各章') +
          table(['改动/意图', '设计预期（怎么判）', '实际', '达到了吗', '为什么 / 下期怎么办'], design_rows, 'wrap dz') +
          note('设计侧无收入/人数定量目标，预期按 `X3_月卡会员化_券载体_20261113\\README.md` 11-13 意图反推；判定：靶动了=达到，没动=没达到。') + mind)

# ---------- 待人工补充 / 建议 / 附录 ----------
todo = ('<h2 id="c6">6 · 待人工补充</h2><ul>'
        '<li>金砖不足弹窗、团购 5 秒重试的发生次数：要服务端生产日志（Loki）按 `HandleGiftReward` / 团购计分事务查，本案没跑。</li>'
        '<li>领券页「无可用礼包」BUG 影响多少人：无界面曝光打点；修复 !6237/!6238/!6239 是否已进 12-02 前的 DLC：本案只读未核。</li>'
        '<li>「持券原价」' + str(NHELD) + ' 单是玩家主动取消勾选还是弹窗 BUG：订单没有 useDiscount 字段，要客户端埋点或服务端日志。</li>'
        '<li>增量里感恩节/黑五效应扣得准不准：只有一个对照窗 + 同窗其他付费倍数，未做中断时间序列。</li>'
        '<li>R 级用的是自定义累计付费档，官方 R 级表权限恢复后可复核。</li></ul>')
sugg = ('<h2 id="c7">7 · 给第 2 期（103746，12-02~04）的建议</h2>' +
        table(['优先级', '建议', '依据', '怎么验证'], [
            ['P0', '开期前确认领券页修复（!6237~6239）和金砖不足勾选行修复已在线上 DLC；否则老虎机连锁首档免费档会让领券页显示 0 个礼包', '4 · 痕迹', '第 2 期首日领券人 ÷ 用券人与本期比'],
            ['P0', '配置不动：返券 1,10、折扣阶梯、3735 不挂都保留；老虎机 3791101~105 自动生效、挖孔空挂无影响', f'触顶 {F["capped_users"]} 人、单人最多让利 {m(R["max_give_user"])}', '复跑本案脚本：触顶人数、单人最大让利'],
            ['P1', f'把靶定成「挂券礼包复购」：预期按本期量级，3 天约 {F["use_users"]} 用券人、让利约 {m(F["give"])}、每 $1 让利换回约 $1.6~2.0（保守法 $1.15）；别用 50% 使用率估', '2、3 章', '同口径比：挂券礼包购买率、人均单数、净增/让利'],
            ['P1', '12-02~04 是 W3 付费低谷（周三~周五），对照窗用 11-29 08:00~12-02 08:00；老虎机 11-30 开场有爆发，要剔开场日或用 12-05~06 原价日做后对照', '口径统一 §2', '对照窗选择写进第 2 期口径统一'],
            ['P2', 'Apple 审过 $34.99/$74.99 后清空 IosPendingDiscountPriceIds，iOS 才能在 $49.99/$99.99 用券（本期 iOS 原价 5 单）', '4 · 原价单', 'iOS 高价位用券单数'],
            ['P2', '下一轮（圣诞）想拉宽就得让券覆盖 $0.99~$2.99 或给非付费玩家单独设计；当前「$4.99 以下不折」与拉宽目标冲突，需用户定', f'非R 领券 {br[4]["claimers"]:,} 人、用券 0', '非R/小R 用券率'],
            ['P2', '订单 BI 补 useDiscount 字段，区分主动不用券和弹窗走原价', '4', '—']], 'wrap dz'))
appx = ('<h2 id="c8">附录 · 口径</h2>' + fold('展开口径', '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in [
    f'窗口：北京 {G["meta"]["window_bj"]}；对照 {G["meta"]["pre_window_bj"]}（等长 3 天）。',
    f'服段：{G["meta"]["servers"]} 服（窗口内有领券记录的服）。',
    '收入 = sum(pay_price)，pay_status=1 且 actual_charge>0；TOKEN 不用 actual_charge。用券单 = 挂券 SKU 且 pay_price < 原价−0.01（订单 discount 列恒为 1，不可用）。',
    '分母：付费玩家 = 同窗同 82 服全部付费玩家；付费率 = 付费人数 ÷ 同窗活跃。',
    f'R 级：{G["meta"]["rlevel"]}。',
    f'配置：{G["meta"]["config_commit"]}；{G["meta"]["rebate_cfg"]}。',
    '日切：北京 08:00。增量调整倍数 = 同 82 服「其他付费」本窗 ÷ 对照窗。']) + '</ul>' +
    table(['礼包', '原价', '折后', '券'], [[s['pack'], f'${s["list"]}', f'${s["disc"]}', s['coupon']] for s in G['meta']['sku']])))

CSS = '''
:root{--bg:#fff;--fg:#1d1d1f;--mut:#666;--card:#f6f7f9;--line:#e3e5e8;--up:#d62728;--dn:#2a9d4b;--hl:#fff4cc;--bl:#e8f1fb;--s0:#9aa7b8;--s1:#d9534f;--hb:#fff3e0}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#141518;--fg:#e8e8ea;--mut:#a0a3a8;--card:#1f2125;--line:#33363b;--up:#ff6b6b;--dn:#5ccf7a;--hl:#3a3220;--bl:#1d2a3a;--s0:#6b7686;--s1:#ff6b6b;--hb:#2b2418}}
:root[data-theme="dark"]{--bg:#141518;--fg:#e8e8ea;--mut:#a0a3a8;--card:#1f2125;--line:#33363b;--up:#ff6b6b;--dn:#5ccf7a;--hl:#3a3220;--bl:#1d2a3a;--s0:#6b7686;--s1:#ff6b6b;--hb:#2b2418}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1080px;margin:0 auto;padding:16px}
h1{font-size:22px;margin:8px 0}h2{font-size:18px;margin:28px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.hero a.cl{margin-left:6px;color:#3b7dd8;white-space:nowrap}
.hero{background:var(--card);border-radius:8px;padding:12px 14px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:12px 0}
.kpi{background:var(--card);border-radius:8px;padding:10px}.kt{color:var(--mut);font-size:13px}.kv{font-size:22px;font-weight:600}.ks{font-size:12px;color:var(--mut)}
.up{color:var(--up)}.dn{color:var(--dn)}
.bigcon a.cl{margin-left:6px;color:#3b7dd8;white-space:nowrap}
.bigcon{background:var(--hl);border-left:4px solid #e0a800;padding:8px 12px;margin:8px 0;border-radius:4px}
.smcon{background:var(--bl);border-left:4px solid #3b7dd8;padding:6px 10px;margin:6px 0;border-radius:4px}
.note{color:var(--mut);font-size:12px;margin:4px 0}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.chip{border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:14px;padding:3px 12px;cursor:pointer;font-size:13px}
.chip.on{background:#3b7dd8;color:#fff;border-color:#3b7dd8}.view{display:none}.view.on{display:block}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;margin:6px 0}th,td{border:1px solid var(--line);padding:4px 6px;text-align:right}th{background:var(--card)}
td:first-child,th:first-child{text-align:left}table.wrap td,table.wrap th{text-align:left;white-space:normal}table.dz{table-layout:fixed}
.chart{width:100%;height:auto;max-width:720px}.chart .s0{fill:var(--s0)}.chart .s1{fill:var(--s1)}.chart .hlbg{fill:var(--hb)}
.chart .vl{font-size:10px;text-anchor:middle;fill:var(--fg)}.chart .xl{font-size:10px;text-anchor:middle;fill:var(--mut)}.chart .lg{font-size:11px;fill:var(--fg)}
details{margin:8px 0}summary{cursor:pointer;color:#3b7dd8}
.mm{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin:10px 0}.mmcol{background:var(--card);border-radius:8px;padding:8px}
.mmcol h4{margin:4px 0 8px}.leaf{border-left:3px solid var(--line);padding:4px 8px;margin:6px 0;font-size:13px}
.badge{font-size:11px;padding:0 6px;border-radius:8px;color:#fff}.badge.ok{background:var(--up)}.badge.bad{background:var(--dn)}.badge.mid{background:#888}.badge.na{background:#aaa}
nav{font-size:13px;margin:8px 0}nav a{margin-right:10px;color:#3b7dd8}
'''
JS = '''document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{const g=b.dataset.g,v=b.dataset.v;
document.querySelectorAll('[data-g="'+g+'"]').forEach(x=>x.classList.toggle('on',x.dataset.v===v));});'''
page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五折扣券一期回归</title><style>{CSS}</style></head><body><main>
<h1>X3 黑五折扣券第 1 期（AO 103745）回归 <small class="note">FINAL · 2026-11-30 · 82 服 · 北京 11-26 08:00 ~ 11-29 08:00</small></h1>
<div class="hero">{headline}</div>{plain_tbl}
<div class="kpis">{kpi_html}</div>
<nav><a href="#c1">拉宽拉深</a><a href="#c2">发券用券返券</a><a href="#c3">成本vs增量</a><a href="#c3h">对比万圣</a><a href="#c4">线上问题痕迹</a><a href="#c5">设计回溯</a><a href="#c6">待人工补充</a><a href="#c7">第2期建议</a><a href="#c8">口径</a></nav>
{ch1}{ch2}{ch3}{ch3h}{ch4}{design}{todo}{sugg}{appx}
<p class="note">判断配色：好 = 红、坏 = 绿。数字全部来自 gt.json（sql\\compute.py）；未实证的推断标「未验证」。</p>
</main><script>{JS}</script></body></html>'''
out = os.path.join(H, '..', 'X3_黑五_折扣券一期回归_FINAL.html')
open(out, 'w', encoding='utf-8').write(page)
print(out, len(page))
