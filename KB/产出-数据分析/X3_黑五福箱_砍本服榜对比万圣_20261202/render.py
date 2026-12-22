# python -X utf8 render.py → 福箱砍本服榜对比.html（只读 ground_truth.json，数字不手填）
import json
from pathlib import Path
R = Path(__file__).parent
G = json.loads((R / 'ground_truth.json').read_text(encoding='utf-8'))
B, H, BC, HC, A = G['bf'], G['hw'], G['bf_common'], G['hw_common'], G['ann1']
BO, HO = B['overall'], H['overall']


def m(x, d=0):
    return f"${x:,.{d}f}"


def p(x, d=1):
    return f"{x:.{d}f}%"


def chg(a, b, d=0):
    v = 100 * (a / b - 1) if b else 0
    cls = 'up' if v > 0 else 'dn'
    return f'<span class="{cls}">{v:+.{d}f}%</span>'


def band(o, k):
    return [x for x in o['spend_bands'] if x['band'] == k][0]


def bins(o, lo, hi):
    return sum(x['n'] for x in o['opens_bins'] if x['lo'] >= lo and x['hi'] <= hi), sum(x['box'] for x in o['opens_bins'] if x['lo'] >= lo and x['hi'] <= hi)


# ---------- SVG 组柱图 ----------
def bars(cats, s1, s2, fmt, h=220, w=680, lab=('万圣（有本服榜）', '黑五（砍本服榜）')):
    mx = max(s1 + s2) or 1
    pad_l, pad_b, pad_t = 10, 34, 22
    cw = (w - pad_l * 2) / len(cats)
    bw = cw * 0.34
    out = [f'<svg viewBox="0 0 {w} {h}" role="img" class="chart">']
    for i, c in enumerate(cats):
        x0 = pad_l + i * cw + cw * 0.14
        for j, (v, cl) in enumerate(((s1[i], 'c1'), (s2[i], 'c2'))):
            bh = (h - pad_b - pad_t) * v / mx
            x = x0 + j * (bw + 3); y = h - pad_b - bh
            out.append(f'<rect class="{cl}" x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2"><title>{lab[j]} {c}: {fmt(v)}</title></rect>')
            out.append(f'<text x="{x + bw / 2:.1f}" y="{y - 4:.1f}" class="vl">{fmt(v)}</text>')
        out.append(f'<text x="{pad_l + i * cw + cw / 2:.1f}" y="{h - 12}" class="xl">{c}</text>')
    out.append(f'<line x1="{pad_l}" x2="{w - pad_l}" y1="{h - pad_b}" y2="{h - pad_b}" class="ax"/></svg>')
    out.append(f'<div class="lg"><i class="c1"></i>{lab[0]}<i class="c2"></i>{lab[1]}</div>')
    return ''.join(out)


ob_cats = ['1500–1999', '2000–2499', '2500–2999', '3000–3499', '3500–3999', '4000–4499', '4500–4999', '5000–6999', '≥7000']
ob_keys = [(1500, 2000), (2000, 2500), (2500, 3000), (3000, 3500), (3500, 4000), (4000, 4500), (4500, 5000), (5000, 7000), (7000, 10 ** 9)]
def obn(o): return [[x['n'] for x in o['opens_bins'] if (x['lo'], x['hi']) == k][0] for k in ob_keys]
chart_opens = bars(ob_cats, obn(H), obn(B), lambda v: f'{v:.0f}')
hk = ['top1', 'top3', 'top10', 'top20', 'top50']
chart_head = bars(['第1名', '前3名', '前10名', '前20名', '前50名'], [H['head_spend'][k] for k in hk], [B['head_spend'][k] for k in hk], lambda v: f'${v / 1000:.1f}k')
fb = ['>=200', '>=400', '>=800', '>=1500']
def fbn(o): return [[x['servers'] for x in o['server_first_box_bands'] if x['band'] == k][0] for k in fb]
chart_first = bars(['本服第1名 ≥$200', '≥$400', '≥$800', '≥$1500'], fbn(H), fbn(B), lambda v: f'{v:.0f}服')

h25_40 = bins(H, 2500, 4000); b25_40 = bins(B, 2500, 4000)
h40_50 = bins(H, 4000, 5000); b40_50 = bins(B, 4000, 5000)
DH = G['did_head_body']; D0, D1, D2 = G['did']
HS, BS = H['legend_skin'], B['legend_skin']

tier_rows = ''
for th, tb in zip(H['tiers'], B['tiers']):
    tier_rows += (f"<tr><td>{th['tier']}</td><td>{th['payers']} / {tb['payers']}</td><td>{p(th['payrate'])} → {p(tb['payrate'])}</td>"
                  f"<td>{m(th['arpc'], 2)} → {m(tb['arpc'], 2)} {chg(tb['arpc'], th['arpc'])}</td><td>{m(th['arppu'])} → {m(tb['arppu'])}</td>"
                  f"<td>{m(th['box_rev'])} → {m(tb['box_rev'])}</td><td>{m(th['nonbox_arpc'])} → {m(tb['nonbox_arpc'])} {chg(tb['nonbox_arpc'], th['nonbox_arpc'])}</td></tr>")
did_tier_rows = ''.join(f"<tr><td>{d['tier']}</td><td>{d['box_arpc_chg']:+.1f}%</td><td>{d['nonbox_arpc_chg']:+.1f}%</td><td>{d['did_logpts']:+.1f}</td></tr>" for d in G['did_tiers'])
sd = lambda o: ' / '.join(str(o['servers_ge2500_dist'][k]) for k in ('0', '1', '2', '3', '4+'))

import render_v2_parts
NOTE_WIN = '窗口：万圣第一轮 10-16 15:46～10-26 08:00（9.68 天，102 服）；黑五第一轮 AO101047 11-13 08:00～11-23 08:00（10 天，93 服），北京时间左闭右开。共同服段 70 服。'

V2 = render_v2_parts.build(G, bars, m, p, chg, NOTE_WIN)
html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>福箱砍本服榜对比</title>
<style>
:root{{--bg:#f7f7f5;--card:#fff;--ink:#1d1d1f;--mute:#6b6b70;--line:#e3e3e0;--c1:#8a6fd1;--c2:#e0873a;--ok:#2e8b57;--warn:#d98c1f;--bad:#c94040;--blue:#2f6fb5}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}}
main{{max-width:980px;margin:0 auto;padding:24px 16px 60px}}
h1{{font-size:24px;margin:8px 0 4px}} h2{{font-size:19px;margin:34px 0 10px;padding-top:6px;border-top:1px solid var(--line)}}
.sub{{color:var(--mute);font-size:13px}}
.bigcon{{background:#fff7e0;border-left:5px solid var(--warn);padding:12px 16px;border-radius:6px;margin:12px 0}}
.bigcon.ok{{background:#eaf6ee;border-color:var(--ok)}} .bigcon.bad{{background:#fbecec;border-color:var(--bad)}}
.vc{{background:#eef4fb;border-left:4px solid var(--blue);padding:8px 14px;border-radius:6px;margin:10px 0}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:14px 0}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}}
.kpi b{{display:block;font-size:22px}} .kpi span{{color:var(--mute);font-size:12.5px}}
table{{border-collapse:collapse;width:100%;background:var(--card);font-size:13.5px;margin:8px 0}}
th,td{{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}} th{{background:#f0efec}}
.tw{{overflow-x:auto}}
.note{{color:var(--mute);font-size:12.5px;margin:4px 0 12px}}
.up{{color:var(--ok);font-weight:600}} .dn{{color:var(--bad);font-weight:600}}
.chart{{width:100%;height:auto;background:var(--card);border:1px solid var(--line);border-radius:8px}}
.chart .c1,.lg .c1{{fill:var(--c1);background:var(--c1)}} .chart .c2,.lg .c2{{fill:var(--c2);background:var(--c2)}}
.chart .vl{{font-size:11px;text-anchor:middle;fill:var(--ink)}} .chart .xl{{font-size:11.5px;text-anchor:middle;fill:var(--mute)}} .chart .ax{{stroke:var(--line)}}
.lg{{font-size:12.5px;color:var(--mute);margin:4px 0 10px}} .lg i{{display:inline-block;width:11px;height:11px;border-radius:2px;margin:0 5px 0 12px;vertical-align:-1px}}
.tag{{display:inline-block;font-size:12px;padding:0 6px;border-radius:4px;background:#f0efec;color:var(--mute)}}
a{{color:var(--blue)}}
</style></head><body><main>
<h1>黑五福箱砍掉本服榜：对比万圣（有本服榜）</h1>
<div class="sub">X3 · 两期第一轮福箱 · 生成 2026-12-02 · 数据：Datain TRINO_HF iceberg.v1090（跑数 12-02）· 配置：x3-project 历史 master</div>

{V2['top']}

{V2['kpis']}
<p class="note">口径提示：两期窗口长度（9.68 vs 10 天）和服数（102 vs 93）不同，<b>主要看比率</b>；美元绝对值只用来看规模，并另给了共同 70 服的稳健性结果。收入=福箱核心线 SKU（连锁 6 档+钥匙锚点 5 档+福箱 BP 2 档）的 sum(pay_price)，不是榜上玩家的全游戏付费。</p>

<h2 id="c1">1. 两期设计差异</h2>
<div class="vc">黑五只改了一处：<b>本服榜（前 3 送传说皮）删掉，换成阶段奖第 14 档「累计开箱 4000 次」送同级传说皮</b>。跨服榜、门槛、8 段奖励、SKU 价位和限购两期一样；两期都有一个 $800 累充私密皮。</div>
<div class="tw"><table><tr><th>项目</th><th>万圣·夜玫瑰（ActvCrafting 1520）</th><th>黑五·艾琳娜（ActvCrafting 1521）</th></tr>
<tr><td>本服榜</td><td><b>RankCfg 2030</b>（RankType 6）· 门槛 RankCondition=2500 次 · 前 3 名=传说皮「血月伪装·夜玫瑰」5304202 + 3h 加速×3/3/2；4–100 名只给 3h 加速×1–2</td><td><b>无</b>（1521.ServerRank 清空；RankCfg 2035 留表不引用）</td></tr>
<tr><td>累计开箱保底</td><td>阶段奖 13 档，最高 2400 次（组 1019）</td><td>阶段奖 14 档，<b>新增 10359：累计 4000 次 → Reward 67014 传说皮「月下猎手·艾琳娜」5304702</b> + 3h 加速×1 ×3（组 1020）</td></tr>
<tr><td>跨服榜</td><td>RankCfg 2029 · 门槛 2500 次 · 100 席 · 全段一个组</td><td>RankCfg 2034 · 门槛 2500 次 · 100 席 · 全段一个组</td></tr>
<tr><td>跨服榜奖励</td><td colspan="2">两期同构：第 1 名 高级皮肤（至尊组件）+ 3 顶头衔 + 3h 加速×30 ×3；2–3 名 皮肤+2 头衔+×25/×20；4–5 名 皮肤+2 头衔+×15；6–10 名 皮肤+1 头衔+×11；11–20 名 皮肤+1 头衔+×7；21–50 名 只有加速×5；51–100 名 只有加速×3</td></tr>
<tr><td>积分</td><td colspan="2">两期都=累计开箱次数（服务端 ActivityMeta.Crafting.cs：totalCount 同时写跨服榜、本服榜；阶段奖也按同一 totalCount 判 NeedTime）</td></tr>
<tr><td>福箱 SKU</td><td>连锁 212002–012 · 锚点 130086–090 · BP 130084/085</td><td>连锁 212140–150 · 锚点 130109–113 · BP 130114/115（价位档、限购逐个一致）</td></tr>
<tr><td>同期私密皮累充</td><td>万圣挚礼 100661，$800</td><td>黑五挚礼 100657（克隆 100661），$800</td></tr>
<tr><td>决策</td><td colspan="2">11-02 用户定（MR !4910 合 dev_festival a679571517a）。理由：万圣本服榜 102 服里 68 服没人过线，只有 2 个服有人落榜，落榜的人节日总花费反而更高（2110 服落榜者 $803 / 得皮者 $440）；改成照周年池1「累计 N 次必得」。</td></tr>
</table></div>
<p class="note">来源：①KB\\产出-数值设计\\X3_11月黑五节日\\黑五福箱_去本服榜改4000次_20261102.md、_决策记录_按模块.md「福箱」；万圣决策记录 + X3_万圣_福箱对比周年两期_20261026 追加 2/4/7/8 ②ActvCrafting / ActvCraftingOtherReward / Rank__RankCfg / Rank__RankRewardSlotCfg / Reward / Pack @ 万圣 master bdd8b6a5622f、黑五收尾 master e074ce735204；ActivityMeta.Crafting.cs、ActivityCraftingCondition.cs ③不涉及数仓。奖池（ActvCraftingReward 119 vs 120）12-02 已核：逐行一致，见第 4.3 节。</p>

<h2 id="c2">2. 整体结果（同口径第一轮）</h2>
<div class="bigcon bad">福箱变「窄」了：付费率 {p(HO['payrate'])} → {p(BO['payrate'])}，付费玩家 ARPU {chg(BO['arpc'], HO['arpc'])}；ARPPU 反升 {chg(BO['arppu'], HO['arppu'])}（买家更集中在头部）。同一批付费玩家在福箱以外的花费 ARPU {chg(BO['nonbox_arpc'], HO['nonbox_arpc'])}，所以不是大盘变差。 <a href="#c3">→ 下一步看</a></div>
<div class="tw"><table><tr><th>指标</th><th>万圣（102 服）</th><th>黑五（93 服）</th><th>变化</th><th>共同 70 服：万圣 → 黑五</th></tr>
<tr><td>窗口付费玩家（分母）</td><td>{HO['payers']}</td><td>{BO['payers']}</td><td>—</td><td>{HC['overall']['payers']} → {BC['overall']['payers']}</td></tr>
<tr><td>福箱买家</td><td>{HO['buyers']}</td><td>{BO['buyers']}</td><td>{chg(BO['buyers'], HO['buyers'])}</td><td>{HC['overall']['buyers']} → {BC['overall']['buyers']}</td></tr>
<tr><td>付费玩家付费率</td><td>{p(HO['payrate'])}</td><td>{p(BO['payrate'])}</td><td>{BO['payrate'] - HO['payrate']:+.1f}pp</td><td>{p(HC['overall']['payrate'])} → {p(BC['overall']['payrate'])}</td></tr>
<tr><td>付费玩家 ARPU（ARPC）</td><td>{m(HO['arpc'], 2)}</td><td>{m(BO['arpc'], 2)}</td><td>{chg(BO['arpc'], HO['arpc'])}</td><td>{m(HC['overall']['arpc'], 2)} → {m(BC['overall']['arpc'], 2)} {chg(BC['overall']['arpc'], HC['overall']['arpc'])}</td></tr>
<tr><td>ARPPU</td><td>{m(HO['arppu'], 2)}</td><td>{m(BO['arppu'], 2)}</td><td>{chg(BO['arppu'], HO['arppu'])}</td><td>{m(HC['overall']['arppu'], 2)} → {m(BC['overall']['arppu'], 2)}</td></tr>
<tr><td>福箱收入（仅看规模）</td><td>{m(HO['box_rev'])}</td><td>{m(BO['box_rev'])}</td><td>{chg(BO['box_rev'], HO['box_rev'])}</td><td>{m(HC['overall']['box_rev'])} → {m(BC['overall']['box_rev'])}</td></tr>
<tr><td>每服每天福箱收入</td><td>{m(HO['box_rev_per_server_day'], 2)}</td><td>{m(BO['box_rev_per_server_day'], 2)}</td><td>{chg(BO['box_rev_per_server_day'], HO['box_rev_per_server_day'])}</td><td>{m(HC['overall']['box_rev_per_server_day'], 2)} → {m(BC['overall']['box_rev_per_server_day'], 2)}</td></tr>
<tr><td>同批付费玩家非福箱 ARPU（大盘对照）</td><td>{m(HO['nonbox_arpc'], 2)}</td><td>{m(BO['nonbox_arpc'], 2)}</td><td>{chg(BO['nonbox_arpc'], HO['nonbox_arpc'])}</td><td>{m(HC['overall']['nonbox_arpc'], 2)} → {m(BC['overall']['nonbox_arpc'], 2)}</td></tr>
<tr><td>福箱占该批付费玩家总付费</td><td>{p(HO['box_share_of_game'])}</td><td>{p(BO['box_share_of_game'])}</td><td>{BO['box_share_of_game'] - HO['box_share_of_game']:+.1f}pp</td><td>{p(HC['overall']['box_share_of_game'])} → {p(BC['overall']['box_share_of_game'])}</td></tr>
</table></div>
<p class="note">{NOTE_WIN} 分母=该窗×该服段全游戏付费人数（万圣 {HO['payers']}、黑五 {BO['payers']}；共同服段 {HC['overall']['payers']} / {BC['overall']['payers']}）。付费率=福箱买家÷分母；ARPU=福箱收入÷分母；ARPPU=福箱收入÷福箱买家。服号取玩家窗口内订单的最大 server_id。来源：①X3_黑五第一轮福箱_互动触达与榜收入_20261123（同 SQL，数字一致：$48,334.97 / $58,368.32）②SKU @ Pack 表 ③query.py → data/bf_payments、hw_payments（12-02 重跑）。</p>

<h2 id="c3">3. 分 R 级</h2>
<div class="bigcon bad">下滑最大的是<b>大R、中R</b>：福箱付费率 {p(H['tiers'][1]['payrate'])}→{p(B['tiers'][1]['payrate'])}、{p(H['tiers'][2]['payrate'])}→{p(B['tiers'][2]['payrate'])}，福箱 ARPU 约 −60%，而他们的非福箱花费几乎没变。开箱 ≥2500 次（能碰到本服榜门槛）的人，万圣 {sum(H['qualifier_tiers'].values())} 人里 {H['qualifier_tiers']['超R']} 个超R、{H['qualifier_tiers']['大R']} 个大R，黑五 {sum(B['qualifier_tiers'].values())} 人全是超R ⇒ 大中R的下滑跟本服榜无关。 <a href="#c7">→ 下一步看</a></div>
<div class="tw"><table><tr><th>R级（段前累计）</th><th>付费玩家 万圣/黑五</th><th>付费玩家付费率</th><th>付费玩家 ARPU</th><th>ARPPU</th><th>福箱收入</th><th>非福箱 ARPU（对照）</th></tr>{tier_rows}</table></div>
<p class="note">R级=活动开始前全历史累计 pay_price 固定档：超R ≥$1000 / 大R $200–999 / 中R $50–199 / 小R $1–49 / 段前未付费=窗口内首次付费；不用官方 dl_user_rlevel_all_info（各档区间大幅重叠，见 must_check 11-02/11-24）。分母=该档窗口付费人数。{NOTE_WIN} 来源：③data/*_prior.json（12-02）；①②不涉及。</p>

{V2['waist']}
{V2['head']}
<h2 id="c4">6. 本服第一名层与头部总量（含前 3，前 3 只作参考）</h2>
<div class="bigcon">按福箱花费门槛看头部总量：$800+ 的 {band(H, '>=800')['n']}→{band(B, '>=800')['n']} 人，$400+ 的 {band(H, '>=400')['n']}→{band(B, '>=400')['n']} 人，$200+ 的 {band(H, '>=200')['n']}→{band(B, '>=200')['n']} 人；每服福箱花费第一名花到 $200 以上的服 {fbn(H)[0]}→{fbn(B)[0]} 个。 <a href="#c5">→ 冲榜行为</a></div>
<div class="tw"><table><tr><th>福箱花费门槛</th><th>万圣 人数 / 收入</th><th>黑五 人数 / 收入</th><th>付费玩家付费率（该档人数÷付费玩家）万圣→黑五</th><th>付费玩家 ARPU 贡献（该档收入÷付费玩家）万圣→黑五</th><th>ARPPU（该档人均）万圣→黑五</th></tr>
{''.join(f"<tr><td>{b1['band'].replace('>=', '≥$')}</td><td>{b1['n']} / {m(b1['rev'])}</td><td>{b2['n']} / {m(b2['rev'])}</td><td>{p(100 * b1['n'] / HO['payers'], 2)} → {p(100 * b2['n'] / BO['payers'], 2)}</td><td>{m(b1['rev'] / HO['payers'], 2)} → {m(b2['rev'] / BO['payers'], 2)}</td><td>{m(b1['rev'] / b1['n'])} → {m(b2['rev'] / b2['n'])}</td></tr>" for b1, b2 in zip(H['spend_bands'], B['spend_bands']))}
</table></div>
<div class="vc"><b>「本服第一名」这一层</b>（每服福箱花费最高的那个人）：花到 $200 以上的服 {fbn(H)[0]}→{fbn(B)[0]} 个（占 {p(100 * fbn(H)[0] / H['n_servers'], 0)}→{p(100 * fbn(B)[0] / B['n_servers'], 0)}），$400 以上 {fbn(H)[1]}→{fbn(B)[1]}，$800 以上 {fbn(H)[2]}→{fbn(B)[2]}；只有 $1,500+ 多了 1 个服。共同 70 服里每服第一名平均花费 {m(HC['server_first_box']['mean'])} → {m(BC['server_first_box']['mean'])}（{chg(BC['server_first_box']['mean'], HC['server_first_box']['mean'])}），中位 {m(HC['server_first_box']['median'])} → {m(BC['server_first_box']['median'])}。⇒ 砍本服榜后，<b>本服第一名里花 $200–800 那批人变少</b>。</div>
{chart_first}
<div class="tw"><table><tr><th>每服第一名（福箱花费）</th><th>平均</th><th>P25</th><th>中位</th><th>P75</th><th>最高</th></tr>
<tr><td>万圣 102 服</td><td>{m(H['server_first_box']['mean'])}</td><td>{m(H['server_first_box']['p25'])}</td><td>{m(H['server_first_box']['median'])}</td><td>{m(H['server_first_box']['p75'])}</td><td>{m(H['server_first_box']['max'])}</td></tr>
<tr><td>黑五 93 服</td><td>{m(B['server_first_box']['mean'])}</td><td>{m(B['server_first_box']['p25'])}</td><td>{m(B['server_first_box']['median'])}</td><td>{m(B['server_first_box']['p75'])}</td><td>{m(B['server_first_box']['max'])}</td></tr>
<tr><td>万圣 共同 70 服</td><td>{m(HC['server_first_box']['mean'])}</td><td>{m(HC['server_first_box']['p25'])}</td><td>{m(HC['server_first_box']['median'])}</td><td>{m(HC['server_first_box']['p75'])}</td><td>{m(HC['server_first_box']['max'])}</td></tr>
<tr><td>黑五 共同 70 服</td><td>{m(BC['server_first_box']['mean'])}</td><td>{m(BC['server_first_box']['p25'])}</td><td>{m(BC['server_first_box']['median'])}</td><td>{m(BC['server_first_box']['p75'])}</td><td>{m(BC['server_first_box']['max'])}</td></tr>
</table></div>
<p class="note">{NOTE_WIN} 头部金额是福箱核心线花费；「占付费玩家」分母=窗口付费人数（{HO['payers']} / {BO['payers']}），付费率、ARPU 见第 2 章三件套表。按开箱次数（真实榜积分）排的前 20 名福箱花费：万圣 {m(H['opens_rank']['top20_box'])}、黑五 {m(B['opens_rank']['top20_box'])}（与上一份报告一致）。没有任何福箱买家的服按第一名 $0 计入。来源：①X3_万圣_福箱对比周年两期_20261026 追加 3/4 ③data/*_payments、*_opens（12-02）。</p>

<h2 id="c5">7. 冲榜行为：开箱次数分布与门槛</h2>
<div class="bigcon">开箱次数在门槛附近明显<b>换了聚集点</b>：万圣停在 2500～3999 次的有 {h25_40[0]} 人（福箱花费 {m(h25_40[1])}），黑五只剩 {b25_40[0]} 人（{m(b25_40[1])}），其中 3500～3999 为 0；黑五 4000～4999 次 {b40_50[0]} 人（{m(b40_50[1])}），万圣同段 {h40_50[0]} 人。≥2500 次 {H['ge2500']}→{B['ge2500']} 人，≥4000 次 {H['ge4000']}→{B['ge4000']} 人，≥5000 次 {H['ge5000']}→{B['ge5000']} 人。 <a href="#c6">→ 下一步看</a></div>
<div class="vc">开箱次数分档人数（只画 1500 次以上；0–1499 次两期约 9,000 人，见表）。黑五在 4000 处出现台阶，万圣在 2500 处聚集。</div>
{chart_opens}
<div class="tw"><table><tr><th>开箱次数</th>{''.join(f"<th>{x['lo']}–{'' if x['hi'] > 10**8 else x['hi'] - 1}</th>" for x in H['opens_bins'])}</tr>
<tr><td>万圣 人数</td>{''.join(f"<td>{x['n']}</td>" for x in H['opens_bins'])}</tr>
<tr><td>黑五 人数</td>{''.join(f"<td>{x['n']}</td>" for x in B['opens_bins'])}</tr>
<tr><td>万圣 福箱花费</td>{''.join(f"<td>{m(x['box'])}</td>" for x in H['opens_bins'])}</tr>
<tr><td>黑五 福箱花费</td>{''.join(f"<td>{m(x['box'])}</td>" for x in B['opens_bins'])}</tr>
<tr><td>万圣 福箱买家人数</td>{''.join(f"<td>{x['buyers']}</td>" for x in H['opens_bins'])}</tr>
<tr><td>万圣 付费率（该档福箱买家÷付费玩家）</td>{''.join(f"<td>{p(100 * x['buyers'] / HO['payers'], 2)}</td>" for x in H['opens_bins'])}</tr>
<tr><td>黑五 福箱买家人数</td>{''.join(f"<td>{x['buyers']}</td>" for x in B['opens_bins'])}</tr>
<tr><td>黑五 付费率（该档福箱买家÷付费玩家）</td>{''.join(f"<td>{p(100 * x['buyers'] / BO['payers'], 2)}</td>" for x in B['opens_bins'])}</tr>
<tr><td>万圣 付费玩家 ARPU 贡献</td>{''.join(f"<td>{m(x['box'] / HO['payers'], 2)}</td>" for x in H['opens_bins'])}</tr>
<tr><td>黑五 付费玩家 ARPU 贡献</td>{''.join(f"<td>{m(x['box'] / BO['payers'], 2)}</td>" for x in B['opens_bins'])}</tr>
<tr><td>万圣 ARPPU（该档福箱花费÷该档福箱买家）</td>{''.join(f"<td>{m(x['box'] / x['buyers']) if x['buyers'] else '—'}</td>" for x in H['opens_bins'])}</tr>
<tr><td>黑五 ARPPU（该档福箱花费÷该档福箱买家）</td>{''.join(f"<td>{m(x['box'] / x['buyers']) if x['buyers'] else '—'}</td>" for x in B['opens_bins'])}</tr></table></div>
<div class="vc"><b>谁拿到传说皮、付了多少</b>：万圣（本服前 3 且 ≥2500 次，按开箱推算）{HS['n']} 人，人均 {m(HS['mean'])}、中位 {m(HS['median'])}，&lt;$400 拿到 {HS['lt400']} 人；黑五（累计 ≥4000 次）{BS['n']} 人，人均 {m(BS['mean'])}、中位 {m(BS['median'])}，&lt;$400 拿到 {BS['lt400']} 人。得皮人合计花费 {m(HS['sum'])} → {m(BS['sum'])}。</div>
<div class="tw"><table><tr><th>传说皮得主</th><th>人数</th><th>人均</th><th>中位</th><th>&lt;$400</th><th>$400–799</th><th>$800–1499</th><th>≥$1500</th><th>合计</th><th>付费玩家付费率（得主÷付费玩家）</th><th>付费玩家 ARPU 贡献（合计÷付费玩家）</th></tr>
<tr><td>万圣 {HS['rule']}</td><td>{HS['n']}</td><td>{m(HS['mean'])}</td><td>{m(HS['median'])}</td><td>{HS['lt400']}</td><td>{HS['b400_800']}</td><td>{HS['b800_1500']}</td><td>{HS['ge1500']}</td><td>{m(HS['sum'])}</td><td>{p(100 * HS['n'] / HO['payers'], 2)}</td><td>{m(HS['sum'] / HO['payers'], 2)}</td></tr>
<tr><td>黑五 {BS['rule']}</td><td>{BS['n']}</td><td>{m(BS['mean'])}</td><td>{m(BS['median'])}</td><td>{BS['lt400']}</td><td>{BS['b400_800']}</td><td>{BS['b800_1500']}</td><td>{BS['ge1500']}</td><td>{m(BS['sum'])}</td><td>{p(100 * BS['n'] / BO['payers'], 2)}</td><td>{m(BS['sum'] / BO['payers'], 2)}</td></tr></table></div>
<p class="note">{NOTE_WIN} 开箱次数=ods_user_asset 钥匙（万圣 Item_1234 / 黑五 Item_1242）change_type='2'、reason_id='activity_crafting' 的 change_count 合计，代码确认=榜积分 totalCount。开箱分布的人数分母=窗口内开过箱的人（万圣 {H['openers']} / 黑五 {B['openers']}）；表中「付费率」「ARPU 贡献」与传说皮得主表的分母=窗口付费人数（{HO['payers']} / {BO['payers']}），付费率=该档福箱买家÷窗口付费人数，ARPPU=该档福箱花费÷该档福箱买家（零付费开箱者只计入人数行）。分档只含开过箱的人：买了福箱但窗口内没开箱的买家不在任何分档里，所以各档买家合计会比第 2 章的买家数略少（黑五 465 对 466，差 1 人约 $3）。开箱次数含免费钥匙，所以低花费也可能过线。万圣得主按开箱推算，上一份报告用结算邮件核过 49 人中 47 人到账；黑五 4000 次档未用 Item_5304702 到账核对（③未核）。来源：①X3_万圣_福箱对比周年两期_20261026 追加 4/5/7 ②OtherReward 10359、RankCfg 2030 ③data/*_opens（12-02）。</p>

<h2 id="c6">8. 每服头部竞争</h2>
<div class="bigcon">每服过 2500 次的人没有明显变少：有人过线的服占比两期都是 {p(H['servers_with_qualifier_pct'])}（万圣 {H['servers_with_qualifier']}/102，黑五 {B['servers_with_qualifier']}/93），每服平均 {H['qualifiers_per_server']}→{B['qualifiers_per_server']} 人；少的是「一服 3 人以上」的服（{H['servers_ge2500_dist']['3'] + H['servers_ge2500_dist']['4+']}→{B['servers_ge2500_dist']['3'] + B['servers_ge2500_dist']['4+']}）。共同 70 服口径下有人过线的服 {p(HC['servers_with_qualifier_pct'])}→{p(BC['servers_with_qualifier_pct'])}，每服 {HC['qualifiers_per_server']}→{BC['qualifiers_per_server']} 人，有下降。 <a href="#c7">→ 下一步看</a></div>
<div class="tw"><table><tr><th>每服 ≥2500 次人数</th><th>0 人 / 1 / 2 / 3 / ≥4（服数）</th><th>有人过线的服占比</th><th>每服过线人数</th><th>本服第一名开箱中位</th></tr>
<tr><td>万圣 102 服</td><td>{sd(H)}</td><td>{p(H['servers_with_qualifier_pct'])}</td><td>{H['qualifiers_per_server']}</td><td>{H['server_first_opens']['median']:.0f}</td></tr>
<tr><td>黑五 93 服</td><td>{sd(B)}</td><td>{p(B['servers_with_qualifier_pct'])}</td><td>{B['qualifiers_per_server']}</td><td>{B['server_first_opens']['median']:.0f}</td></tr>
<tr><td>万圣 共同 70 服</td><td>{sd(HC)}</td><td>{p(HC['servers_with_qualifier_pct'])}</td><td>{HC['qualifiers_per_server']}</td><td>{HC['server_first_opens']['median']:.0f}</td></tr>
<tr><td>黑五 共同 70 服</td><td>{sd(BC)}</td><td>{p(BC['servers_with_qualifier_pct'])}</td><td>{BC['qualifiers_per_server']}</td><td>{BC['server_first_opens']['median']:.0f}</td></tr>
<tr><td>参考：周年池1（无本服榜，≥5000 次必得）</td><td>—</td><td>{p(A['servers_with_qualifier_pct'])}</td><td>—</td><td>—</td></tr></table></div>
<p class="note">{NOTE_WIN} 分母=服数（102 / 93 / 70）；付费率、ARPU 见第 2 章。周年池1 数据取自往期 box3_raw.json（09-04~09-13 UTC 整日，96 服），只作参考。万圣本服榜在 102 服里也只有 2 个服真有人落榜（往期追加 4），所以「本服竞争」本来就很弱。来源：①往期追加 2/4 ③data/*_opens。</p>

{V2['concl']}

<h2 id="c8">10. 设计对账（预期 vs 实际）</h2>
<div class="vc">11-02 改法的两个预期：①不再出现「多花的人落榜、少花的人拿皮」；②照周年池1「累计 N 次必得」，把头部目标拉高。①达到；②头部目标拉高了（4000 次处聚集），但拿皮人数从 {HS['n']} 降到 {BS['n']}。</div>
<div class="tw"><table><tr><th>设计动作</th><th>预期</th><th>实际</th><th>判词</th></tr>
<tr><td>删本服榜（2030 → 无）</td><td>去掉没竞争的名次奖；不再落榜</td><td>本服第一名花 $200+ 的服 {fbn(H)[0]}→{fbn(B)[0]}；有人过 2500 次的服占比 {p(H['servers_with_qualifier_pct'])}→{p(B['servers_with_qualifier_pct'])}</td><td>落榜问题消失；本服第一名层少花</td></tr>
<tr><td>累计 4000 次送传说皮（10359）</td><td>明确的拿皮线；按往期静态估计 4000 次≈33 人、中位 $1,080</td><td>{BS['n']} 人过 4000 次，中位 {m(BS['median'])}，人均 {m(BS['mean'])}；3500–3999 次 0 人</td><td>台阶生效，人数接近静态估计，中位比估计低</td></tr>
<tr><td>跨服榜 2034 不动</td><td>保持头部竞争</td><td>前 20 名（按开箱）福箱花费 {m(H['opens_rank']['top20_box'])}→{m(B['opens_rank']['top20_box'])}；第 20 名开箱 {H['opens_rank']['rank20_opens']}→{B['opens_rank']['rank20_opens']} 次</td><td>前 20 持平，第 20 名门槛变低</td></tr>
</table></div>
<p class="note">{NOTE_WIN} 分母同第 2 章（付费玩家 {HO['payers']} / {BO['payers']}；付费率、ARPU 见第 2 章）。静态估计来自往期追加 7（万圣数据推算「开到 4000 次必得」→33 人 / 中位 $1,080）。</p>

<h2 id="c9">11. 未核与口径附录</h2>
<div class="tw"><table><tr><th>项目</th><th>状态</th></tr>
<tr><td>①历史回归产物</td><td>已核：上一份黑五报告收入/买家/前 20 与本次重跑一致；万圣对周年两期 README 追加 2–8 用作设计依据和周年池1 参考</td></tr>
<tr><td>②代码 / 配置</td><td>已核：ActvCrafting 1520/1521、OtherReward 1019/1020、RankCfg 2029/2030/2034/2035、RankRewardSlotCfg、Reward 66021–66068/67014/67021–67028、Pack 价位限购；ActivityMeta.Crafting.cs + ActivityCraftingCondition.cs（积分与阶段奖同一 totalCount）。奖池与钥匙数量见下一行（12-02 已核）</td></tr>
{V2['unverified']}
<tr><td>③数仓</td><td>已核：订单、开箱、段前累计付费（12-02 重跑）。<b>未核</b>：黑五 4000 次档传说皮 Item/Skin 5304702 实际到账核对；万圣本服前 3 用推算（往期结算核过 47/49）</td></tr>
<tr><td>因果</td><td><b>未核</b>：没有同期对照组，DID 只能剔除大盘，剔不掉换池、互动新功能、同期其他模块分流；第 1 名 / 前 3 名是单人级样本，波动大</td></tr>
<tr><td>同期节日内容</td><td><b>未核</b>：两期非福箱模块不同（黑五非福箱 ARPU +17%），福箱被分流多少：同人对齐已拆到玩法线（第 4.1 节），因果仍未核</td></tr></table></div>
<p class="note">口径文档：同目录 口径统一.md；数字唯一来源 ground_truth.json（compute.py 生成），本页由 render.py 只读渲染，audit.py 核对。</p>
{V2['appendix']}
<div class="vc">前 N 名合计柱图（附录，仅参考）：前 3 名 {m(H['head_spend']['top3'])} → {m(B['head_spend']['top3'])}，前 10 名 {m(H['head_spend']['top10'])} → {m(B['head_spend']['top10'])}，前 50 名 {m(H['head_spend']['top50'])} → {m(B['head_spend']['top50'])}。</div>
{chart_head}
<p class="note">{NOTE_WIN} 分母=窗口付费人数（{HO['payers']} / {BO['payers']}），付费率、ARPU 见第 2 章。来源：③data/*_payments。</p>
</main></body></html>'''
(R / '福箱砍本服榜对比.html').write_text(html, encoding='utf-8')
print('ok', len(html))
