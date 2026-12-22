# 12-02 追加：腰部 / 头部(去前3) / 结论改写 / 附录前3名 —— 被 render.py 调用，只读 ground_truth.json
import math


def build(G, bars, m, p, chg, NOTE_WIN):
    V = G['v2']; HO, BO = G['hw']['overall'], G['bf']['overall']
    PH, PB = HO['payers'], BO['payers']
    seg = {lb: {r['seg']: r for r in V['seg'][lb]} for lb in ('hw', 'bf')}
    WS = ['$1–20', '$20–100', '$100–400']
    wf = V['waist_flow']; DH = G['did_head_body']; DX = V['did_head_ex_top3']; HD = V['head']; HP = V['head_paired']; HC = V['head_decomp']
    pw = V['paired'][0]; ph = V['paired'][1]; pc = V['paired'][2]; pa = V['paired'][3]
    fw = V['fate_hw_in_bf']['腰部']; fh = V['fate_hw_in_bf']['头部']; fa = V['fate_hw_in_bf']['全部付费玩家']
    ow = V['origin_bf_in_hw']['腰部']; kept = V['hw_waist_kept']; pnb = V['hw_waist_paid_no_box_bf_modules']
    wb = V['waist_behavior']; ki = V['key_income']; st = V['stops']; w23 = V['bf_w23_in_window']
    w_rate_h, w_rate_b = 100 * wf['hw_waist_n'] / PH, 100 * wf['bf_waist_n'] / PB
    w_arppu_h, w_arppu_b = wf['hw_waist_rev'] / wf['hw_waist_n'], wf['bf_waist_rev'] / wf['bf_waist_n']
    kih = {r['reason']: r for r in ki['hw']['rows']}; kib = {r['reason']: r for r in ki['bf']['rows']}
    gh = lambda k: kih.get(k, {'keys': 0, 'users': 0}); gb = lambda k: kib.get(k, {'keys': 0, 'users': 0})
    lay = {lb: {r['seg']: r for r in HD[lb]['layers']} for lb in ('hw', 'bf')}
    L815h, L815b = lay['hw']['$800–1500'], lay['bf']['$800–1500']
    s47h = st['hw']['4000–4499']['n'] + st['hw']['4500–6999']['n']; s47b = st['bf']['4000–4499']['n'] + st['bf']['4500–6999']['n']
    drop_game_chg = 100 * (HP['drop_bf_game'] / HP['drop_hw_game'] - 1)
    out = {}

    out['top'] = f'''<div class="bigcon"><b>总结论（12-02 按追问改写，前 3 名不再作为结论依据）：</b>
去掉前 3 名后，头部（福箱花费 ≥$400）每付费玩家收入 {DX['head_ex3_chg']:+.1f}%，腰部（&lt;$400）{DX['body_chg']:+.1f}%，跌幅差不多（DID {DX['did_logpts']:+.1f} 点）⇒ <b>没看到砍本服榜带来明显的额外损失，也没看到收益</b>；腰部主要是少了人，头部是「人少了」和「每人花少了」各占一半。<br>
<b>腰部主因：买福箱的人少了，买的人没少花。</b>三段付费率都降了 30–45%，每段人均花费基本不变；同一批万圣腰部玩家在黑五的全游戏付费反而 {chg(pw['game_bf'], pw['game_hw'])}，只是只有 {p(pw['box_buy_rate_bf'])} 还买福箱，钱流向常规礼包和黑五新模块（集卡册/至尊直购、省省卡、双倍券）。另外万圣有两路免费钥匙黑五没有（拜访门头兑换 {gh('item_op_activity_visit_pack_exchange_gain')['keys']:,} 把、igame 发放 {gh('igame')['keys']:,} 把），开到 50 次的玩家 {wb['hw']['reach_all']['50']:,}→{wb['bf']['reach_all']['50']:,}（免费钥匙和入口变少的因果未验证，igame 这一路的性质未核）。福箱每美元价值两期一样。<br>
<b>头部主因：$800–1500 这一层从 {L815h['n']} 人降到 {L815b['n']} 人。</b>万圣头部（去前 3）{HP['hw_rest_n']} 人里有 {HP['drop_n']} 人到黑五没再花到 $400，这 {HP['drop_n']} 人的全游戏付费也 {drop_game_chg:+.0f}% ⇒ 主要是这批人整体少花了，不只是福箱。设计上能看到的是 4000 次保底成了停手点：4000–6999 次 {s47h}→{s47b} 人，7000 次以上 {st['hw']['≥7000']['n']}→{st['bf']['≥7000']['n']} 人。
<a href="#c7">→ 结论与改法</a></div>'''

    out['kpis'] = f'''<div class="kpis">
<div class="kpi"><span>腰部（福箱 $1–399）付费率</span><b>{p(w_rate_h)} → {p(w_rate_b)}</b><span>人均 {m(w_arppu_h, 2)} → {m(w_arppu_b, 2)}：掉的是人数 · <a href="#w">腰部</a></span></div>
<div class="kpi"><span>同一批万圣腰部玩家 {pw['n']} 人</span><b>福箱 {m(pw['box_hw'], 2)} → {m(pw['box_bf'], 2)}</b><span>全游戏付费 {m(pw['game_hw'])} → {m(pw['game_bf'])}（{chg(pw['game_bf'], pw['game_hw'])}）· <a href="#w2">钱去哪了</a></span></div>
<div class="kpi"><span>头部去前 3，每付费玩家福箱收入</span><b>{m(HD['hw']['rest_arpu'], 2)} → {m(HD['bf']['rest_arpu'], 2)}</b><span>{DX['head_ex3_chg']:+.1f}%；$800–1500 层 {L815h['n']}→{L815b['n']} 人 · <a href="#h">头部</a></span></div>
<div class="kpi"><span>福箱付费玩家 ARPU（整体）</span><b>{m(HO['arpc'], 2)} → {m(BO['arpc'], 2)}</b><span>{chg(BO['arpc'], HO['arpc'])}；付费率 {p(HO['payrate'])}→{p(BO['payrate'])} · <a href="#c2">整体</a></span></div>
</div>'''

    # ---------- 腰部 ----------
    seg_rows = ''.join(
        f"<tr><td>{s}</td><td>{seg['hw'][s]['n']} → {seg['bf'][s]['n']}</td><td>{p(seg['hw'][s]['payrate'], 2)} → {p(seg['bf'][s]['payrate'], 2)} {chg(seg['bf'][s]['payrate'], seg['hw'][s]['payrate'])}</td>"
        f"<td>{m(seg['hw'][s]['arpu'], 2)} → {m(seg['bf'][s]['arpu'], 2)}</td><td>{m(seg['hw'][s]['arppu'], 2)} → {m(seg['bf'][s]['arppu'], 2)}</td>"
        f"<td>{m(seg['hw'][s]['rev'])} → {m(seg['bf'][s]['rev'])}</td><td>{seg['hw'][s]['opens_median']:.0f} → {seg['bf'][s]['opens_median']:.0f}</td></tr>" for s in WS)
    seg_rows += (f"<tr><td><b>腰部合计</b></td><td>{wf['hw_waist_n']} → {wf['bf_waist_n']}</td><td>{p(w_rate_h, 2)} → {p(w_rate_b, 2)} {chg(w_rate_b, w_rate_h)}</td>"
                 f"<td>{m(wf['hw_waist_rev'] / PH, 2)} → {m(wf['bf_waist_rev'] / PB, 2)}</td><td>{m(w_arppu_h, 2)} → {m(w_arppu_b, 2)}</td><td>{m(wf['hw_waist_rev'])} → {m(wf['bf_waist_rev'])}</td><td>—</td></tr>")
    chart_seg = bars(WS + ['腰部合计'], [seg['hw'][s]['payrate'] for s in WS] + [w_rate_h], [seg['bf'][s]['payrate'] for s in WS] + [w_rate_b], lambda v: f'{v:.1f}%')
    trs = ''
    for tr in ('超R', '大R', '中R', '小R'):
        a, b = V['seg_tier']['hw'][tr], V['seg_tier']['bf'][tr]
        trs += f"<tr><td>{tr}</td><td>{a['payers']} / {b['payers']}</td>" + ''.join(
            f"<td>{p(a[s]['payrate'])} → {p(b[s]['payrate'])}<br><span class='note'>ARPU {m(a[s]['arpu'], 2)}→{m(b[s]['arpu'], 2)} · ARPPU {m(a[s]['arppu'])}→{m(b[s]['arppu'])}</span></td>" for s in WS) + \
            f"<td>{p(a['waist']['payrate'])} → {p(b['waist']['payrate'])}</td></tr>"
    # 钱流向
    mods = []
    for k in list(pw['mod_hw']) + list(pw['mod_bf']):
        if k not in mods:
            mods.append(k)
    mod_rows = ''.join(f"<tr><td>{k}</td><td>{m(pw['mod_hw'].get(k, 0), 2)}</td><td>{m(pw['mod_bf'].get(k, 0), 2)}</td><td>{pw['mod_bf'].get(k, 0) - pw['mod_hw'].get(k, 0):+.2f}</td>"
                       f"<td>{m(pc['mod_hw'].get(k, 0), 2)} → {m(pc['mod_bf'].get(k, 0), 2)}</td></tr>" for k in mods)
    pnb_rows = ''.join(f"<tr><td>{k}</td><td>{m(v, 2)}</td></tr>" for k, v in list(pnb['per_user'].items())[:8])
    # 行为
    dist_h = {r['bin']: r['n'] for r in wb['hw']['dist']}; dist_b = {r['bin']: r['n'] for r in wb['bf']['dist']}
    bins = [r['bin'] for r in wb['hw']['dist']]
    beh_rows = ''.join(f"<tr><td>{b}</td><td>{dist_h.get(b, 0)} ({p(100 * dist_h.get(b, 0) / wb['hw']['n'])})</td><td>{dist_b.get(b, 0)} ({p(100 * dist_b.get(b, 0) / wb['bf']['n'])})</td></tr>" for b in bins)
    reach_rows = ''.join(f"<tr><td>≥{s} 次</td><td>{p(wb['hw']['reach_pct'][str(s)])}</td><td>{p(wb['bf']['reach_pct'][str(s)])}</td></tr>" for s in (150, 500, 1000, 1500, 2400))
    reach_all_rows = ''.join(f"<tr><td>≥{s} 次</td><td>{wb['hw']['reach_all'][str(s)]:,}</td><td>{wb['bf']['reach_all'][str(s)]:,}</td><td>{chg(wb['bf']['reach_all'][str(s)], wb['hw']['reach_all'][str(s)])}</td></tr>" for s in (50, 500, 1000, 1500, 2400, 2500, 4000))
    reasons = []
    for r in ki['hw']['rows'] + ki['bf']['rows']:
        if r['reason'] not in reasons:
            reasons.append(r['reason'])
    RN = {'activity_reward': '活动/任务奖励', 'buy_gift': '礼包（万圣含免费礼包）', 'buy_free_gift': '免费礼包', 'activity_battle_pass_score_reward': '福箱 BP 奖励',
          'item_op_activity_visit_pack_exchange_gain': '拜访门头兑换', 'igame': 'igame 后台发放', 'activity_progress_pack_final_reward': '进度礼包终档',
          'item_op_activity_wishing_pool_reward': '许愿池', 'item_op_activity_unclaimed_reward': '未领取补发', 'activity_exchange': '集市兑换'}
    key_rows = ''.join(f"<tr><td>{RN.get(r, r)}<br><span class='note'>{r}</span></td><td>{gh(r)['keys']:,} / {gh(r)['users']:,} / {(gh(r)['keys'] / gh(r)['users']) if gh(r)['users'] else 0:.1f}</td><td>{gb(r)['keys']:,} / {gb(r)['users']:,} / {(gb(r)['keys'] / gb(r)['users']) if gb(r)['users'] else 0:.1f}</td></tr>" for r in reasons)

    out['waist'] = f'''<h2 id="w">4. 腰部（福箱花费 $1–399）：每付费玩家 {DH['body_per_payer_chg']:+.1f}% 是怎么来的</h2>
<div class="bigcon bad">腰部掉的是<b>买的人数</b>：付费率 {p(w_rate_h)} → {p(w_rate_b)}（{chg(w_rate_b, w_rate_h)}），三段各降 30–45%；每段人均花费几乎不变（$1–20 段 {m(seg['hw']['$1–20']['arppu'], 2)}→{m(seg['bf']['$1–20']['arppu'], 2)}，$20–100 段 {m(seg['hw']['$20–100']['arppu'], 2)}→{m(seg['bf']['$20–100']['arppu'], 2)}）。按 R 级看，大R 腰部付费率 {p(V['seg_tier']['hw']['大R']['waist']['payrate'])}→{p(V['seg_tier']['bf']['大R']['waist']['payrate'])}，中R {p(V['seg_tier']['hw']['中R']['waist']['payrate'])}→{p(V['seg_tier']['bf']['中R']['waist']['payrate'])}，掉得最多。 <a href="#w2">→ 钱去哪了</a></div>
<div class="vc">各段付费率（该段买家 ÷ 窗口付费玩家）：四组柱子都是黑五比万圣矮，降幅接近。</div>
{chart_seg}
<div class="tw"><table><tr><th>腰部分段（福箱花费）</th><th>人数 万圣→黑五</th><th>付费玩家付费率</th><th>付费玩家 ARPU</th><th>ARPPU</th><th>福箱收入（规模）</th><th>开箱次数中位</th></tr>{seg_rows}</table></div>
<p class="note">分段切点：$20 ≈ 一张福箱 BP（$9.99/$19.99）或 1–3 个最低档钥匙包，以下基本是「顺手买」；$100 ≈ 一个 $99.99 档或 400 把钥匙，$100–400 是真在追阶段奖（开箱中位约 1,750–1,950 次）的人；$400 是上一份报告的头部线（往期「本服前 3≈$400」）。分母=窗口付费人数（万圣 {PH} / 黑五 {PB}）。{NOTE_WIN} 来源：③data/*_payments、*_opens（12-02）。</p>
<div class="vc">分 R 级 × 腰部分段：超R 腰部付费率降 10pp，大R 降 10pp、中R 降 7pp；超R、大R 在 $1–20 和 $20–100 两段都掉了。</div>
<div class="tw"><table><tr><th>R级</th><th>付费玩家 万圣/黑五</th><th>$1–20 付费率</th><th>$20–100 付费率</th><th>$100–400 付费率</th><th>腰部合计付费率</th></tr>{trs}</table></div>
<p class="note">R级=段前全历史累计 pay_price 固定档（同第 3 章）；分母=该档窗口付费人数；格内 ARPU=该段收入÷该档付费人数，ARPPU=该段收入÷该段买家。{NOTE_WIN}</p>

<h3 id="w2">4.1 钱去哪了：同一批人对齐</h3>
<div class="bigcon">两期都在本服段付费的 {V['paired_n']:,} 人里，万圣腰部 {pw['n']} 人：福箱人均 {m(pw['box_hw'], 2)} → {m(pw['box_bf'], 2)}，但福箱以外 {m(pw['nonbox_hw'], 2)} → {m(pw['nonbox_bf'], 2)}（{chg(pw['nonbox_bf'], pw['nonbox_hw'])}），全游戏 {chg(pw['game_bf'], pw['game_hw'])}。他们<b>没有少花钱，只是不买福箱了</b>（福箱购买率 100% → {p(pw['box_buy_rate_bf'])}）。增加的钱主要去了：常规礼包 {pw['mod_bf']['非节日/常规礼包'] - pw['mod_hw']['非节日/常规礼包']:+.1f}、集卡册/至尊直购 +{pw['mod_bf'].get('集卡册/至尊直购', 0):.1f}（万圣没有）、省省卡 +{pw['mod_bf'].get('省省卡', 0):.1f}、双倍券礼包 +{pw['mod_bf'].get('双倍券礼包(折扣券期)', 0):.1f}；大富翁 {pw['mod_bf']['大富翁(航海之路+巡航BP)'] - pw['mod_hw']['大富翁(航海之路+巡航BP)']:+.1f}。 <a href="#w3">→ 行为</a></div>
<div class="tw"><table><tr><th>玩法线（人均，美元）</th><th>万圣腰部 {pw['n']} 人：万圣窗口</th><th>同一批人：黑五窗口</th><th>变化</th><th>对照：万圣没买福箱的大R/中R {pc['n']} 人</th></tr>{mod_rows}
<tr><td><b>全游戏</b></td><td>{m(pw['game_hw'], 2)}</td><td>{m(pw['game_bf'], 2)}</td><td>{pw['game_bf'] - pw['game_hw']:+.2f}</td><td>{m(pc['game_hw'], 2)} → {m(pc['game_bf'], 2)}</td></tr>
<tr><td>福箱购买率（付费率）</td><td>{p(pw['box_buy_rate_hw'])}</td><td>{p(pw['box_buy_rate_bf'])}</td><td>—</td><td>{p(pc['box_buy_rate_hw'])} → {p(pc['box_buy_rate_bf'])}</td></tr></table></div>
<p class="note">人群=两期都在各自服段付费的玩家（同 user_id），按万圣福箱花费归组；人均=组内总花费÷组内人数（即该组 ARPU，组内付费率=100%）。玩法线按节日日报 `x3_blackfriday_daily.py` 的 BF_OVERRIDE / _HW_PACK_MODULE 逐包归类，没进这两张表的包都算「非节日/常规礼包」（含常规每日/月卡等，<b>没再细拆：未核</b>）。挖孔、星璃老虎机、3735 黑五特惠在第一轮窗口内收入为 0（{m(w23['挖孔(深渊探宝)'])} / {m(w23['星璃老虎机'])} / {m(w23['3735黑五特惠'])}，W2/W3 才开），不是腰部流失的去处；双倍券礼包窗口内 {m(w23['双倍券礼包'])}。{NOTE_WIN} 来源：③data/*_user_iap.json（12-02，与 game_rev 合计逐分对上）②日报脚本模块映射。</p>
<div class="vc">万圣腰部 {fw['n']} 人到黑五窗口去哪了：{fw['bought_box']} 人还买福箱（{p(100 * fw['bought_box'] / fw['n'])}），{fw['paid_no_box']} 人<b>付费但不买福箱</b>（{p(100 * fw['paid_no_box'] / fw['n'])}，黑五合计付费 {m(pnb['rev_total_any_server'])}），{fw['login_no_pay']} 人登录没付费，{fw['no_login']} 人没登录。还买福箱的 {kept['n']} 人福箱花费 {m(kept['box_hw'])} → {m(kept['box_bf'])}（{chg(kept['box_bf'], kept['box_hw'])}）。</div>
<div class="tw"><table><tr><th>万圣人群 → 黑五窗口</th><th>人数</th><th>还买福箱</th><th>付费但不买福箱</th><th>登录没付费</th><th>没登录</th></tr>
<tr><td>万圣腰部</td><td>{fw['n']}</td><td>{fw['bought_box']}（{p(100 * fw['bought_box'] / fw['n'])}）</td><td>{fw['paid_no_box']}（{p(100 * fw['paid_no_box'] / fw['n'])}）</td><td>{fw['login_no_pay']}</td><td>{fw['no_login']}</td></tr>
<tr><td>万圣头部（≥$400，含前 3）</td><td>{fh['n']}</td><td>{fh['bought_box']}</td><td>{fh['paid_no_box']}</td><td>{fh['login_no_pay']}</td><td>{fh['no_login']}</td></tr>
<tr><td>万圣全部付费玩家（对照）</td><td>{fa['n']}</td><td>{fa['bought_box']}（{p(100 * fa['bought_box'] / fa['n'])}）</td><td>{fa['paid_no_box']}（{p(100 * fa['paid_no_box'] / fa['n'])}）</td><td>{fa['login_no_pay']}</td><td>{fa['no_login']}</td></tr></table>
<table><tr><th>「付费但不买福箱」的万圣腰部 {pnb['n']} 人，黑五人均花在（分母={pnb['n']} 人，组内付费率 100%，福箱购买率 0%）</th><th>人均 = 组内 ARPU（美元）</th></tr>{pnb_rows}</table></div>
<p class="note">「黑五窗口」= 11-13 08:00～11-23 08:00，付费和登录<b>不限服</b>（防换服误判流失）；「还买福箱」= 买过黑五福箱核心线 SKU。分母=该人群人数。反过来看，黑五腰部 {ow['n']} 人里 {wf['bf_waist_also_bought_hw']} 人万圣也买过福箱，{wf['bf_waist_new']} 人是万圣没买福箱的「新腰部」（贡献 {m(wf['bf_waist_new_rev'])}）；其中万圣窗口没登录 {ow['no_login']} 人。来源：③data/xp_hw_in_bf.json、xp_bf_in_hw.json（12-02）。</p>

<h3 id="w3">4.2 腰部行为：开到哪一档就停</h3>
<div class="bigcon">买了福箱的腰部玩家，开箱深度没变浅：到 1000 次的比例 {p(wb['hw']['reach_pct']['1000'])}→{p(wb['bf']['reach_pct']['1000'])}，到 1500 次 {p(wb['hw']['reach_pct']['1500'])}→{p(wb['bf']['reach_pct']['1500'])}，开箱中位 {wb['hw']['opens_median']:.0f}→{wb['bf']['opens_median']:.0f} 次。50–2400 次的 13 档阶段奖两期完全一样，2500 次本服榜 / 4000 次保底对腰部都够不着（腰部 2500 次以上 {dist_h.get('2500–3999', 0)}→{dist_b.get('2500–3999', 0) + dist_b.get('≥4000', 0)} 人）。⇒ <b>没有「中间档够不到所以放弃」的迹象</b>，腰部是在<b>入口</b>就少了人。入口变少有一个可见差异：免费钥匙。万圣有「拜访门头兑换」{gh('item_op_activity_visit_pack_exchange_gain')['keys']:,} 把（{gh('item_op_activity_visit_pack_exchange_gain')['users']:,} 人，人均 {gh('item_op_activity_visit_pack_exchange_gain')['keys'] / gh('item_op_activity_visit_pack_exchange_gain')['users']:.1f} 把）和「igame 发放」{gh('igame')['keys']:,} 把（{gh('igame')['users']:,} 人，人均 {gh('igame')['keys'] / gh('igame')['users']:.1f} 把），黑五窗口内都没有；拿到活动奖励钥匙的人 {gh('activity_reward')['users']:,}→{gb('activity_reward')['users']:,}。全服开到 50 次的人 {wb['hw']['reach_all']['50']:,}→{wb['bf']['reach_all']['50']:,}（{chg(wb['bf']['reach_all']['50'], wb['hw']['reach_all']['50'])}）。 <a href="#w4">→ 价值感</a></div>
<div class="tw"><table><tr><th>腰部买家停在哪个阶段奖区间（开箱次数）</th><th>万圣 {wb['hw']['n']} 人</th><th>黑五 {wb['bf']['n']} 人</th></tr>{beh_rows}</table>
<table><tr><th>腰部买家到达阶段（占腰部买家）</th><th>万圣</th><th>黑五</th></tr>{reach_rows}</table>
<table><tr><th>全部开箱玩家到达（人数，含零付费）</th><th>万圣</th><th>黑五</th><th>变化</th></tr>{reach_all_rows}</table>
<table><tr><th>钥匙来源（change_type=1）</th><th>万圣 钥匙 / 人数 / 人均</th><th>黑五 钥匙 / 人数 / 人均</th></tr>{key_rows}</table></div>
<p class="note">阶段奖 NeedTime：50/150/200/300/400/500/750/800/1000/1200/1500/1800/2400（组 1019 与 1020 逐行一致），黑五多一档 4000。分母：区间分布=腰部买家人数；「全部开箱玩家」为人数不做比率（付费率、ARPU 见第 2 章）。钥匙来源按 ods_user_asset reason_id 汇总；万圣的 buy_gift 含免费礼包（黑五拆成 buy_free_gift），所以万圣付费钥匙和免费钥匙分不开。「拜访门头兑换」「igame 发放」这两路的触发机制（是否为补偿）<b>未核</b>；免费钥匙减少和腰部入口变少是同期现象，因果<b>未验证</b>。{NOTE_WIN} 来源：③data/*_opens、*_key_income（12-02）②ActvCraftingOtherReward。</p>

<h3 id="w4">4.3 价值感：每美元能拿到的东西</h3>
<div class="bigcon ok">两期福箱<b>每美元价值一样</b>：奖池 119 vs 120 的 10 个格子数量、权重逐行一致（只换了勋章 ID 和核心大奖皮肤），钥匙礼包都是 4 把/美元，13 档阶段奖内容一致，勋章集市 13 档一致、黑五还多 2 档（感恩鉴赏宝箱）。⇒ 腰部能拿到的价值没有变低，腰部下滑不是价值感造成的；核心大奖皮肤本身（艾琳娜 vs 夜玫瑰）的吸引力差异没法量化（未核）。 <a href="#h">→ 头部</a></div>
<div class="tw"><table><tr><th>奖池格子（ActvCraftingReward）</th><th>数量</th><th>权重</th><th>万圣 119</th><th>黑五 120</th></tr>
<tr><td>勋章 ×500（大奖）</td><td>500</td><td>500</td><td>万圣勋章 1235</td><td>黑五勋章 1243</td></tr>
<tr><td>勋章 ×10</td><td>10</td><td>11111</td><td>1235</td><td>1243</td></tr>
<tr><td>传奇技能书 / 神秘金属 / 1h 加速 / 史诗技能书</td><td>1</td><td>4000 / 5000 / 7000 / 7000</td><td colspan="2">一致</td></tr>
<tr><td>30 分钟加速 / 祝福银币×2 / 5 分钟加速×2</td><td>1 / 2 / 2</td><td>15000 / 25000 / 36500</td><td colspan="2">一致</td></tr>
<tr><td>核心大奖皮肤</td><td>1</td><td>1</td><td>血月伪装·夜玫瑰 5304202</td><td>月下猎手·艾琳娜 5304702</td></tr>
<tr><td>钥匙礼包（连锁 / 锚点）</td><td colspan="2">$4.99→20 把 … $99.99→400 把 + 钻石 + VIP</td><td colspan="2">逐档一致（4 把/美元）</td></tr>
<tr><td>阶段奖 50–2400 次</td><td colspan="2">勋章 50–3000 / 万能传奇信物 5–15</td><td colspan="2">逐档一致</td></tr>
<tr><td>勋章集市 ActvExchange</td><td colspan="2">1352 vs 1357</td><td>13 档</td><td>同 13 档 + 感恩鉴赏宝箱 2 档</td></tr></table></div>
<p class="note">配置 @ 黑五收尾 master e074ce735204（万圣行在同一提交里仍存在）：ActvCrafting__ActvCraftingReward 组 119/120、Pack 212002–012 / 212140–150 / 130086–090 / 130109–113 的 Content、Reward 66001–66013 / 67001–67013、ActvExchange 1352/1357。价格档 PackPrice 105/107/111/116/115 = $4.99/9.99/19.99/49.99/99.99。福箱 BP（130084/085 vs 130114/115）的轨道奖励<b>未逐档核</b>。本节不涉及数仓，无付费率/ARPU 分母。</p>'''

    # ---------- 头部 ----------
    lay_rows = ''
    for s in ('$400–800', '$800–1500', '≥$1500'):
        a, b = lay['hw'][s], lay['bf'][s]
        lay_rows += (f"<tr><td>{s}</td><td>{a['n']} → {b['n']}</td><td>{p(a['payrate'], 2)} → {p(b['payrate'], 2)}</td><td>{m(a['arpu'], 2)} → {m(b['arpu'], 2)}</td>"
                     f"<td>{m(a['arppu'])} → {m(b['arppu'])}</td><td>{m(a['rev'])} → {m(b['rev'])}</td><td>{a['opens_median']:.0f} → {b['opens_median']:.0f}</td><td>{b['arpu'] - a['arpu']:+.2f}</td></tr>")
    lay_rows += (f"<tr><td><b>头部去前 3 合计</b></td><td>{HD['hw']['rest_n']} → {HD['bf']['rest_n']}</td><td>{p(100 * HD['hw']['rest_n'] / PH, 2)} → {p(100 * HD['bf']['rest_n'] / PB, 2)}</td>"
                 f"<td>{m(HD['hw']['rest_arpu'], 2)} → {m(HD['bf']['rest_arpu'], 2)}</td><td>{m(HD['hw']['rest_arppu'])} → {m(HD['bf']['rest_arppu'])}</td><td>{m(HD['hw']['rest_rev'])} → {m(HD['bf']['rest_rev'])}</td><td>—</td><td>{HD['bf']['rest_arpu'] - HD['hw']['rest_arpu']:+.2f}</td></tr>")
    chart_lay = bars(['$400–800', '$800–1500', '≥$1500（去前3）'], [lay['hw'][s]['n'] for s in ('$400–800', '$800–1500', '≥$1500')],
                     [lay['bf'][s]['n'] for s in ('$400–800', '$800–1500', '≥$1500')], lambda v: f'{v:.0f}人')
    stop_rows = ''.join(f"<tr><td>{k}</td><td>{st['hw'][k]['n']} → {st['bf'][k]['n']}</td><td>{st['hw'][k]['buyers']} → {st['bf'][k]['buyers']}（{p(100 * st['hw'][k]['buyers'] / PH, 2)} → {p(100 * st['bf'][k]['buyers'] / PB, 2)}）</td>"
                        f"<td>{m(st['hw'][k]['box'] / PH, 2)} → {m(st['bf'][k]['box'] / PB, 2)}</td><td>{m(st['hw'][k]['box'] / max(1, st['hw'][k]['buyers']))} → {m(st['bf'][k]['box'] / max(1, st['bf'][k]['buyers']))}</td></tr>"
                        for k in ('2500–2999', '3000–3999', '4000–4499', '4500–6999', '≥7000'))
    dl = HP['drop_list']
    n_hi = sum(1 for d in dl if d['hw_opens'] >= 7000)
    out['head'] = f'''<h2 id="h">5. 头部（福箱花费 ≥$400，去掉前 3 名）</h2>
<div class="bigcon bad">去掉前 3 名后，头部每付费玩家福箱收入 {m(HD['hw']['rest_arpu'], 2)} → {m(HD['bf']['rest_arpu'], 2)}（{DX['head_ex3_chg']:+.1f}%），比含前 3 的 {DH['head_per_payer_chg']:+.1f}% 跌得多；跌幅几乎全在 <b>$800–1500 层</b>：{L815h['n']} → {L815b['n']} 人，每付费玩家 {m(L815h['arpu'], 2)} → {m(L815b['arpu'], 2)}，人均也从 {m(L815h['arppu'])} 降到 {m(L815b['arppu'])}；$400–800 层反而 {lay['hw']['$400–800']['n']} → {lay['bf']['$400–800']['n']} 人。按对数分解，{HC['total_logpts']:+.1f} 点里「人少了」{HC['people_logpts']:+.1f}、「每人花少了」{HC['per_person_logpts']:+.1f}，大约各一半。 <a href="#h2">→ 同人对齐</a></div>
<div class="vc">头部（去前 3）各层人数：$800–1500 层明显变少，$400–800 层变多。</div>
{chart_lay}
<div class="tw"><table><tr><th>头部分层（去前 3）</th><th>人数</th><th>付费玩家付费率</th><th>付费玩家 ARPU</th><th>ARPPU</th><th>福箱收入（规模）</th><th>开箱中位</th><th>ARPU 变化（贡献）</th></tr>{lay_rows}</table></div>
<p class="note">分层切点：$800 = 两期都有的 $800 累充私密皮线（玩家会对着它充）；$1500 = 往期「超高头部」线。原需求里的 $1000/$3000 切点下，去掉前 3 后 &gt;$3000 层两期都是 0 人，没有信息量，所以改用 $800/$1500。前 3 名：万圣 {m(HD['hw']['top3_rev'])}、黑五 {m(HD['bf']['top3_rev'])}，见附录 A。分母=窗口付费人数（{PH} / {PB}）。{NOTE_WIN} 来源：③data/*_payments、*_opens。</p>

<h3 id="h2">5.1 同一批人：人少了，还是每人花少了</h3>
<div class="bigcon">万圣头部（去前 3）{HP['hw_rest_n']} 人：<b>{HP['stay_n']} 人</b>在黑五仍在「头部去前 3」里，福箱合计 {m(HP['stay_hw'])} → {m(HP['stay_bf'])}（{chg(HP['stay_bf'], HP['stay_hw'])}），每人略少花；另有 {HP['to_top3_n']} 人升进了黑五前 3（{m(HP['to_top3_hw'])} → {m(HP['to_top3_bf'])}，归附录 A，不计入本节结论）；<b>{HP['drop_n']} 人</b>掉到 $400 以下，福箱 {m(HP['drop_hw'])} → {m(HP['drop_bf'])}，他们里面 {HP['drop_bf_paid']} 人在黑五仍有付费、只有 {HP['drop_no_login']} 人没登录，但<b>全游戏付费 {m(HP['drop_hw_game'])} → {m(HP['drop_bf_game'])}（{drop_game_chg:+.0f}%）</b>，同期全部同人玩家全游戏 {chg(pa['game_bf'], pa['game_hw'])} ⇒ 这 {HP['drop_n']} 人是整体缩减了预算，不只是不买福箱。黑五新进头部 {HP['new_n']} 人补回 {m(HP['new_bf'])}。{HP['drop_n']} 人里 {n_hi} 人在万圣开到 7000 次以上（冲跨服前 20 + 本服前 3 的那批）。 <a href="#h3">→ 卡点</a></div>
<div class="tw"><table><tr><th>万圣头部（去前 3）在黑五</th><th>人数</th><th>万圣福箱</th><th>黑五福箱</th><th>人均 万圣→黑五（ARPPU）</th><th>占窗口付费玩家（付费率）</th><th>ARPU 贡献 万圣→黑五</th></tr>
<tr><td>仍在头部去前 3（留下）</td><td>{HP['stay_n']}</td><td>{m(HP['stay_hw'])}</td><td>{m(HP['stay_bf'])}</td><td>{m(HP['stay_hw'] / max(1, HP['stay_n']))} → {m(HP['stay_bf'] / max(1, HP['stay_n']))}</td><td>{p(100 * HP['stay_n'] / PH, 2)}</td><td>{m(HP['stay_hw'] / PH, 2)} → {m(HP['stay_bf'] / PB, 2)}</td></tr>
<tr><td>升进黑五前 3（附录 A，仅列出）</td><td>{HP['to_top3_n']}</td><td>{m(HP['to_top3_hw'])}</td><td>{m(HP['to_top3_bf'])}</td><td>{m(HP['to_top3_hw'] / max(1, HP['to_top3_n']))} → {m(HP['to_top3_bf'] / max(1, HP['to_top3_n']))}</td><td>{p(100 * HP['to_top3_n'] / PH, 2)}</td><td>{m(HP['to_top3_hw'] / PH, 2)} → {m(HP['to_top3_bf'] / PB, 2)}</td></tr>
<tr><td>掉到 &lt;$400（流出）</td><td>{HP['drop_n']}</td><td>{m(HP['drop_hw'])}</td><td>{m(HP['drop_bf'])}</td><td>{m(HP['drop_hw'] / max(1, HP['drop_n']))} → {m(HP['drop_bf'] / max(1, HP['drop_n']))}</td><td>{p(100 * HP['drop_n'] / PH, 2)}</td><td>{m(HP['drop_hw'] / PH, 2)} → {m(HP['drop_bf'] / PB, 2)}</td></tr>
<tr><td>黑五新进头部（万圣 &lt;$400）</td><td>{HP['new_n']}</td><td>{m(HP['new_hw_box'])}</td><td>{m(HP['new_bf'])}</td><td>{m(HP['new_hw_box'] / max(1, HP['new_n']))} → {m(HP['new_bf'] / max(1, HP['new_n']))}</td><td>{p(100 * HP['new_n'] / PB, 2)}</td><td>{m(HP['new_hw_box'] / PH, 2)} → {m(HP['new_bf'] / PB, 2)}</td></tr></table></div>
<p class="note">同人对齐按 user_id；黑五侧的福箱和全游戏付费<b>不限服</b>。黑五侧同样去掉黑五前 3：留下=黑五也在「≥$400 且非前 3」；升进前 3 单列；流出=黑五福箱 &lt;$400（不限服）。11+3+20=34，黑五头部去前 3 的 30 人=留下 11 + 新进 19。付费率分母=窗口付费人数（{PH} / {PB}）；流出 20 人的逐人表（万圣/黑五福箱、全游戏、开箱、黑五登录天数）在 ground_truth.json → v2.head_paired.drop_list。{NOTE_WIN} 来源：③data/xp_hw_in_bf.json、xp_bf_in_hw.json。流出原因（预算、对艾琳娜没兴趣、其他游戏）<b>未核</b>。</p>

<h3 id="h3">5.2 头部卡点：2500 次、4000 次、保底之后</h3>
<div class="bigcon">黑五在 4000 次处形成停手点：4000–4499 次 {st['hw']['4000–4499']['n']} → {st['bf']['4000–4499']['n']} 人（人均 {m(st['bf']['4000–4499']['box_mean'])}），4500–6999 次 {st['hw']['4500–6999']['n']} → {st['bf']['4500–6999']['n']} 人；而 7000 次以上（跨服前 20 的区间）{st['hw']['≥7000']['n']} → {st['bf']['≥7000']['n']} 人。万圣停在 2500–2999 次的 {st['hw']['2500–2999']['n']} 人（人均 {m(st['hw']['2500–2999']['box_mean'])}，本服前 3 拿皮）在黑五没有对应目标，这一档只剩 {st['bf']['2500–2999']['n']} 人、人均 {m(st['bf']['2500–2999']['box_mean'])}（多靠免费钥匙）。⇒ <b>保底替代了一部分人的冲榜上限</b>：拿到 4000 次皮肤后，继续冲到跨服前 20 的人变少，第 20 名门槛从 {G['hw']['opens_rank']['rank20_opens']} 次降到 {G['bf']['opens_rank']['rank20_opens']} 次。 <a href="#c4">→ 本服第一名层</a></div>
<div class="tw"><table><tr><th>开箱次数（卡点）</th><th>人数 万圣→黑五</th><th>福箱买家（付费率=买家÷付费玩家）</th><th>付费玩家 ARPU 贡献</th><th>ARPPU（福箱花费÷买家）</th></tr>{stop_rows}</table></div>
<p class="note">开箱次数=榜积分（totalCount），含免费钥匙。分母=窗口付费人数（{PH} / {PB}）。「拿到保底后少冲」只能从分布推断，没有逐人「过 4000 次时间点之后的付费」，<b>未验证</b>。{NOTE_WIN} 来源：③data/*_opens、*_payments ②OtherReward 10359、RankCfg 2034。</p>'''

    # ---------- 结论 ----------
    out['concl'] = f'''<h2 id="c7">9. 结论与改法</h2>
<div class="bigcon"><b>腰部（{DH['body_per_payer_chg']:+.1f}%）：入口少了人，不是买的人少花、也不是福箱变不值。</b>同一批万圣腰部玩家黑五全游戏多花了 {chg(pw['game_bf'], pw['game_hw'])}，但只有 {p(pw['box_buy_rate_bf'])} 还买福箱，钱去了常规礼包和黑五新上的集卡册/至尊直购、省省卡、双倍券；同时万圣独有的两路免费钥匙（拜访门头兑换、igame）在黑五不存在，开到 50 次的人少了 {abs(100 * (wb['bf']['reach_all']['50'] / wb['hw']['reach_all']['50'] - 1)):.0f}%。和砍本服榜无关。<br>
<b>头部去前 3（{DX['head_ex3_chg']:+.1f}%）：$800–1500 层从 {L815h['n']} 人降到 {L815b['n']} 人。</b>流出的 {HP['drop_n']} 人全游戏付费也降了 {abs(drop_game_chg):.0f}%，主因是这批人整体少花；留下的 {HP['stay_n']} 人福箱 {chg(HP['stay_bf'], HP['stay_hw'])}；设计上能看到 4000 次保底变成停手点、7000 次以上冲跨服前 20 的人 {st['hw']['≥7000']['n']}→{st['bf']['≥7000']['n']}。砍本服榜的净效应：头部去前 3 与腰部的差中差只有 {DX['did_logpts']:+.1f} 点，<b>看不出明显的赚或亏</b>（未验证）。 <a href="#c8">→ 设计对账</a></div>
<div class="tw"><table><tr><th>对比</th><th>每付费玩家福箱收入（ARPU）变化</th><th>对照组变化</th><th>DID（对数点）</th><th>说明</th></tr>
<tr><td><b>头部去前 3 vs 腰部</b>（每付费玩家）</td><td>{DX['head_ex3_chg']:+.1f}%</td><td>{DX['body_chg']:+.1f}%（腰部）</td><td><b>{DX['did_logpts']:+.1f}</b></td><td>受本服榜/4000 次影响的头部，与不受影响的腰部跌得差不多</td></tr>
<tr><td>头部含前 3 vs 腰部（旧口径，作废为结论依据）</td><td>{DH['head_per_payer_chg']:+.1f}%</td><td>{DH['body_per_payer_chg']:+.1f}%</td><td>{DH['did_logpts']:+.1f}</td><td>26 点几乎全由前 3 名多花 {m(G['bf']['head_spend']['top3'] - G['hw']['head_spend']['top3'])} 撑起，单人样本，降级到附录</td></tr>
<tr><td>福箱 vs 非福箱，黑五 vs 万圣（全服段）</td><td>{G['did'][0]['box_arpc_chg']:+.1f}%</td><td>{G['did'][0]['nonbox_arpc_chg']:+.1f}%</td><td>{G['did'][0]['did_logpts']:+.1f}</td><td>福箱相对大盘变弱</td></tr>
<tr><td>同上（共同 70 服）</td><td>{G['did'][1]['box_arpc_chg']:+.1f}%</td><td>{G['did'][1]['nonbox_arpc_chg']:+.1f}%</td><td>{G['did'][1]['did_logpts']:+.1f}</td><td>服段一致后结论不变</td></tr>
<tr><td>万圣 vs 周年池1（加本服榜那次，参考）</td><td>{G['did'][2]['box_arpc_chg']:+.1f}%</td><td>{G['did'][2]['nonbox_arpc_chg']:+.1f}%</td><td>{G['did'][2]['did_logpts']:+.1f}</td><td>加榜那次也相对大盘跌，福箱连续两期走弱</td></tr></table></div>
<p class="note">DID 分母=各窗各服段全游戏付费人数（{PH} / {PB}）；付费率见第 2 章。头部/腰部按结果花费分组，人群不固定；非福箱含其他节日模块。没有同期对照组，均<b>未验证</b>因果。{NOTE_WIN}</p>
<div class="vc"><b>改法（只谈设计，不谈排期）</b>：针对腰部入口和头部 $800–1500 层。</div>
<div class="tw"><table><tr><th>#</th><th>改法</th><th>针对的数据</th></tr>
<tr><td>1</td><td><b>保住免费钥匙入口</b>：福箱开期内保留一条大面积免费钥匙来源（类似万圣的拜访门头兑换，或开期首日全服发放），让零付费/小R 先开起来，再接 $4.99/$9.99 入门档。</td><td>万圣两路免费钥匙 {gh('item_op_activity_visit_pack_exchange_gain')['keys'] + gh('igame')['keys']:,} 把黑五没有；开到 50 次的人 {wb['hw']['reach_all']['50']:,}→{wb['bf']['reach_all']['50']:,}；$1–20 段付费率 {p(seg['hw']['$1–20']['payrate'])}→{p(seg['bf']['$1–20']['payrate'])}</td></tr>
<tr><td>2</td><td><b>4000 次保底之后再加一档</b>：在 4000 次和跨服前 20（约 7000 次）之间加一个确定性目标（如 6000–7000 次给至尊套装组件或额外互动层道具），把「拿到保底就停」的人往上接。</td><td>4000–6999 次 {s47h}→{s47b} 人、人均 {m(st['bf']['4000–4499']['box_mean'])}–{m(st['bf']['4500–6999']['box_mean'])}；7000 次以上 {st['hw']['≥7000']['n']}→{st['bf']['≥7000']['n']} 人；$800–1500 层 {L815h['n']}→{L815b['n']}</td></tr>
<tr><td>3</td><td><b>和同窗新模块错开腰部价位</b>：集卡册/至尊直购、省省卡、双倍券与福箱 $20–100 腰部同窗上线时，给福箱腰部一个专属入口价位（如 $19.99 钥匙+阶段奖加速包），或避免同一周叠加多个 $20–100 新付费点。</td><td>万圣腰部同人福箱购买率 100%→{p(pw['box_buy_rate_bf'])}，福箱以外 {chg(pw['nonbox_bf'], pw['nonbox_hw'])}（集卡册 +{pw['mod_bf'].get('集卡册/至尊直购', 0):.1f}、省省卡 +{pw['mod_bf'].get('省省卡', 0):.1f}、双倍券 +{pw['mod_bf'].get('双倍券礼包(折扣券期)', 0):.1f}）</td></tr></table></div>
<p class="note">改法是根据本页数据给的设计方向，效果<b>未验证</b>；2500 次这档（万圣本服前 3 区）在黑五几乎空了（{st['hw']['2500–2999']['n']}→{st['bf']['2500–2999']['n']} 人），但这批人万圣人均只有 {m(st['hw']['2500–2999']['box_mean'])}，补回它对收入影响小，没有列为首要改法。</p>'''

    out['appendix'] = f'''<h2 id="appx">附录 A：前 3 名（不作为结论依据）</h2>
<div class="vc">按福箱花费排序的前 N 名合计：第 1 名 {m(G['hw']['head_spend']['top1'])} → {m(G['bf']['head_spend']['top1'])}，前 3 名 {m(G['hw']['head_spend']['top3'])} → {m(G['bf']['head_spend']['top3'])}，前 20 名 {m(G['hw']['head_spend']['top20'])} → {m(G['bf']['head_spend']['top20'])}。前 3 名是单人级样本，用户 12-02 判断「前三名应该没关系」，本页结论不再引用。</div>
'''
    out['unverified'] = f'''<tr><td>②代码 / 配置（12-02 追加）</td><td>已核：奖池 ActvCraftingReward 119 vs 120 逐行一致、钥匙礼包 Content 逐档一致（4 把/美元）、阶段奖 66001–013 vs 67001–013 一致、勋章集市 1352 vs 1357（黑五 +2 档）。<b>未核</b>：福箱 BP 轨道奖励逐档；核心大奖皮肤吸引力</td></tr>
<tr><td>③数仓（12-02 追加）</td><td>已核：每人×iap 付费（与 game_rev 合计逐分一致）、跨期付费/登录（不限服）、钥匙来源。<b>未核</b>：「非节日/常规礼包」再细拆；拜访门头兑换、igame 两路免费钥匙的触发机制；头部流出 {HP['drop_n']} 人的流出原因；保底后是否少冲（无逐人时间序列）</td></tr>'''
    return out
