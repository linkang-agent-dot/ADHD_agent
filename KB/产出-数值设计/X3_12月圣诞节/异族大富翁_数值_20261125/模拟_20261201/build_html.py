# results/results.json → 单文件自包含 HTML（无外链、无图片文件，图表为内联 SVG）
import json, html, sys
sys.stdout.reconfigure(encoding='utf-8')
R = json.load(open('results/results.json', encoding='utf-8'))
M = '官方价+集市兑换（主口径）'
E = html.escape


def f(x, d=2):
    return '—' if x is None else f'{x:,.{d}f}'


def svg_curve():
    pts = R['fine']; w, h, pl, pb, pt, pr = 720, 300, 48, 34, 14, 14
    xs = lambda e: pl + (w - pl - pr) * e / 1500
    ymax = 3.6; ys = lambda v: pt + (h - pt - pb) * (1 - v / ymax)
    def line(key, cls):
        d = ' '.join(f"{'M' if i == 0 else 'L'}{xs(p['e']):.1f},{ys(p[key]):.1f}" for i, p in enumerate(pts))
        return f'<path d="{d}" class="{cls}" fill="none"/>'
    grid = ''.join(f'<line x1="{pl}" x2="{w - pr}" y1="{ys(v):.1f}" y2="{ys(v):.1f}" class="grid"/><text x="{pl - 6}" y="{ys(v) + 4:.1f}" class="ax" text-anchor="end">{v:.1f}</text>' for v in [0, 1, 2, 3])
    xt = ''.join(f'<text x="{xs(e):.1f}" y="{h - 12}" class="ax" text-anchor="middle">{e}</text>' for e in [0, 300, 700, 1000, 1500])
    marks = ''.join(f'<line x1="{xs(d["p50"]):.1f}" x2="{xs(d["p50"]):.1f}" y1="{pt}" y2="{h - pb}" class="mark"/><text x="{xs(d["p50"]) + 3:.1f}" y="{pt + 10}" class="ax">伤{d["tier"]}</text>' for d in R['damage_reach'])
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="累计返还率曲线">{grid}{xt}{marks}'
            f'{line("cum_rate", "s1")}{line("cur_cum_rate", "s2")}</svg>'
            '<div class="legend"><span class="k1"></span>异族（累计每骰返还率）<span class="k2"></span>现役黑五 P2 大富翁　竖线 = 伤害档中位到达点</div>')


rows_curve = ''.join(
    f"<tr><td>{c['band']}</td><td class='n'>{f(c[M]['rate'])}</td><td class='n mute'>{f(c[M]['cur_rate'])}</td>"
    f"<td class='n'>{f(c['v0.1价本+代币1钻']['rate'])}</td><td class='n'>{f(c['kills_cum'], 1)}</td><td class='n'>{f(c['recov_cum'], 1)}</td>"
    f"<td class='n'>{f(c['refund_rate'])} <span class='mute'>({f(c['cur_refund_rate'])})</span></td><td class='n'>{c['dmg_cum']:,.0f}</td></tr>" for c in R['curve'])
rows_tier = ''.join(
    f"<tr><td>{E(t['name'])}</td><td class='n'>${t['usd']:,.2f}</td><td class='n'>{t['dice']:,}</td><td class='n'>{f(t['kills'], 1)}</td>"
    f"<td class='n'>{f(t['dmg_tier_avg'], 1)}</td><td class='n'>{f(t['signets'], 1)}</td><td class='n'>{f(t['cards'], 1)}</td>"
    f"<td class='n'>${t[M]['usd_value']:,.0f}</td><td class='n'>{f(t[M]['roi'])}{'×' if t[M]['roi'] else ''}</td>"
    f"<td class='n mute'>{f(t[M]['cur_roi'])}{'×' if t[M]['cur_roi'] else ''}</td><td class='n {'neg' if t[M]['vs_cur'] < -0.1 else ''}'>{t[M]['vs_cur'] * 100:+.1f}%</td>"
    f"<td class='n'>{f(t[M]['half']['roi'])}{'×' if t[M]['half']['roi'] else ''}</td></tr>" for t in R['tiers'])
rows_ach = ''.join(f"<tr><td>击杀 {a['kills']}</td><td class='n'>${a['usd']}</td><td class='n'>{a['p50']}（{a['p10']}–{a['p90']}）</td><td class='n mute'>{a['cur_laps']} 圈 ≈ {a['cur_ext']:.0f}</td></tr>" for a in R['achievement'])
rows_dmg = ''.join(f"<tr><td>档 {d['tier']}：{d['need']:,}</td><td class='n'>{d['sig']} 信物 + {d['card']} 卡</td><td class='n'>{d['p50']}（{d['p10']}–{d['p90']}）</td><td class='n mute'>第 {d['cur_use']} 次 ≈ {d['cur_ext']:.0f}</td></tr>" for d in R['damage_reach'])
v6 = {x['name']: x for x in R['variants']['v6']['tiers']}; v7 = {x['name']: x for x in R['variants']['v7']['tiers']}
rows_v = ''.join(f"<tr><td>{E(t['name'])}</td><td class='n'>{f(t['cards'], 0)} / {f(v6[t['name']]['cards'], 0)}</td><td class='n'>{t[M]['vs_cur'] * 100:+.1f}%</td><td class='n'>{v6[t['name']]['vs_cur'] * 100:+.1f}%</td><td class='n'>{v7[t['name']]['vs_cur'] * 100:+.1f}%</td></tr>" for t in R['tiers'] if t['usd'])
val = R['validation']; og = R['opt_gain']

CSS = """
:root{--bg:#fbfaf7;--fg:#1d1d1b;--mute:#6b6860;--line:#e3dfd6;--card:#ffffff;--acc:#2f6f5e;--acc2:#b0703a;--neg:#a23b2c;--warn:#fff4e0}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#171716;--fg:#ecebe6;--mute:#a19e95;--line:#33322e;--card:#1f1f1d;--acc:#6cc0a6;--acc2:#e0a46d;--neg:#ef7d6b;--warn:#3a2f1c}}
:root[data-theme="dark"]{--bg:#171716;--fg:#ecebe6;--mute:#a19e95;--line:#33322e;--card:#1f1f1d;--acc:#6cc0a6;--acc2:#e0a46d;--neg:#ef7d6b;--warn:#3a2f1c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 64px}h1{font-size:24px;margin:0 0 4px}h2{font-size:18px;margin:32px 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}
.sub{color:var(--mute);font-size:13px}.box{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:12px 0}
.warn{background:var(--warn)}ol li,ul li{margin:4px 0}.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;background:var(--card)}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;white-space:nowrap}th{color:var(--mute);font-weight:600}.n{text-align:right;font-variant-numeric:tabular-nums}
.mute{color:var(--mute)}.neg{color:var(--neg);font-weight:600}svg{width:100%;height:auto}.grid{stroke:var(--line)}.ax{fill:var(--mute);font-size:11px}
.s1{stroke:var(--acc);stroke-width:2.2}.s2{stroke:var(--acc2);stroke-width:2;stroke-dasharray:5 4}.mark{stroke:var(--line);stroke-dasharray:2 3}
.legend{font-size:12px;color:var(--mute)}.legend span{display:inline-block;width:18px;height:3px;margin:0 6px 3px 12px;vertical-align:middle}.k1{background:var(--acc)}.k2{background:var(--acc2)}
"""
body = f"""<main>
<h1>异族大富翁 · 数值模拟</h1>
<div class="sub">2026-12-01 · v0.1 方案 B 发布表 · 开发真规则引擎（{E(R['engine']['commit'][:11])}）· 曲线 {R['engine']['runs_curve']} 人、每档 1000 人 · 只算不改配置</div>

<div class="box"><b>结论</b><ol>
<li><b>真引擎</b>：直接编译开发分支的 MonsterMonopolyRules 源码。复跑 700 骰：击杀 {val['validate_tol0_700']['kills']:.1f}、复活 {val['validate_tol0_700']['recov']:.1f}，与 v0.1 的 79.0 / 23.7 对上。</li>
<li><b>和现役基本 1:1，异族少给一点</b>：中额及以上各档比现役黑五 P2 大富翁少 3~4%，小额少 5.7%，免费档少 17%（现役珍珠贝前期返罗盘多）。钓鱼上线实际比预期多 3~7%（最高档样本小），这部分可以当余量。</li>
<li><b>指定骰最优策略影响很小</b>：大额档价值 +{og['big'] * 100:.1f}%，鲸鱼档 +{og['whale'] * 100:.1f}%。</li>
<li><b>前期没有严重超发</b>：前 50 骰返还是稳定段的 1.28 倍（现役 1.36 倍），建议保留。</li>
<li class="neg">后期断档：伤害档 4（第 550 骰）到档 5（第 1,190 骰）之间什么都没有。建议改成 7 档，在第 780 骰和第 1390 骰各补一档（只补 780 骰那档，缺口会挪到 1000~1500 骰）。</li>
<li class="neg">⑧ 和 11-26「航海核心奖励 ×0.5」冲突：异族要和 P1 / P3 用同一个口径。</li>
</ol></div>

<h2>累计返还率曲线（新号 0 → 1500 骰）</h2>
<div class="box">{svg_curve()}</div>

<h2>分阶段（主口径：官方价本 + 代币按集市兑换；返还率 = 每骰核心价值 ÷ 500 钻）</h2>
<div class="tw"><table><tr><th>外部骰</th><th class="n">每骰返还</th><th class="n">现役</th><th class="n">v0.1 价本</th><th class="n">累计击杀</th><th class="n">累计复活</th><th class="n">每骰返骰（现役）</th><th class="n">累计伤害</th></tr>{rows_curve}</table></div>

<h2>分玩家档（单期）</h2>
<div class="tw"><table><tr><th>档</th><th class="n">花费</th><th class="n">骰</th><th class="n">击杀</th><th class="n">伤害档</th><th class="n">信物</th><th class="n">卡</th><th class="n">核心价值</th><th class="n">ROI</th><th class="n">现役 ROI</th><th class="n">vs 现役</th><th class="n">×0.5 后 ROI</th></tr>{rows_tier}</table></div>
<p class="sub">ROI = 核心奖励 ÷ 花费（口径同 11-26：不计礼包直接给的钻石 / VIP，也不计返骰、指定骰、纪念卡）。分子包含免费骰的产出，所以小额档的 ROI 偏高。</p>

<h2>里程碑到达点（外部骰中位数，P10–P90）</h2>
<div class="tw"><table><tr><th>成就礼包</th><th class="n">价格</th><th class="n">异族</th><th class="n">现役（按圈）</th></tr>{rows_ach}</table></div>
<div class="tw" style="margin-top:10px"><table><tr><th>伤害档</th><th class="n">奖励</th><th class="n">异族</th><th class="n">现役对应</th></tr>{rows_dmg}</table></div>

<h2>拍板建议</h2>
<div class="box"><ul>
<li><b>① 维持 B（权重全 100）</b>：复跑和 v0.1 一致，保留的「死亡复活」最多。</li>
<li><b>④ 维持击杀 2/3/6/12/18/30</b>：解锁点和现役按圈解锁基本重合（见上表）。</li>
<li><b>⑥ 改成 7 档</b>：300/1000/2200/4400/<b>6300</b>/9500/<b>11100</b>，信物 4/6/4/10/<b>6</b>/0/<b>10</b>，卡 0/0/2/2/<b>2</b>/2/0。9500 那档只剩 2 张卡，终奖的定位要跟着改。</li>
<li><b>⑦ 二期同规则同数值</b>：圣诞 4 期大富翁 = 黑五 4 期，期数上不多发。</li>
<li><b>⑧ 先定 P1/P3 的口径，异族跟着走</b>：如果按 11-26 的 ×0.5，调整表见 README §4（返骰、指定骰、卡不动）。</li>
</ul>
<div class="tw"><table><tr><th>档</th><th class="n">卡 5 档 / 6 档</th><th class="n">vs 现役：5 档</th><th class="n">6 档</th><th class="n">6 档 + 第 7 档</th></tr>{rows_v}</table></div></div>

<h2>风险 / 没核的</h2>
<div class="box warn"><ul>
<li>代币价值按集市最优顺序兑换算。玩家先买卡的话，实际值会更低；1 币 = 1 钻的保守口径见 results.json。</li>
<li>现役用的是解析的均匀命中模型，不是同一个引擎；700 骰时投掷次数差 0.7%。</li>
<li>付费档组合是示例，不代表付费档已批准；豪礼链的免费节点按「买了就拿到」算。</li>
<li>还是占位的：骰子消耗数（都按 1）、存钱罐 RepeatMode、返场卡 97/98 的满级张数。</li>
<li>×0.5 的前提是「玩家消耗的骰子数不变」，没有验证。</li>
</ul></div>
<p class="sub">同源 README：模拟_20261201/README.md · 脚本 make_fixture.py / run_sims.py / analyze.py / build_html.py · runner 源码 sim_src/</p>
</main>"""
out = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>异族大富翁数值模拟</title><style>{CSS}</style></head><body>{body}</body></html>"""
open('异族大富翁_模拟_20261201.html', 'w', encoding='utf-8').write(out)
assert 'http' not in out.split('<body>')[1] and '<img' not in out
print('ok', len(out))
