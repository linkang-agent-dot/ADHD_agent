"""读 gt_*.json 渲染单文件 HTML（无外链、无图片，图表为内联 CSS 条形）。用法: python -X utf8 build_html.py"""
import json, io, html

G = lambda n: json.load(io.open(f'gt_{n}.json', encoding='utf-8'))
C, RL, LG, OR = G('country'), G('rlevel'), G('lang'), G('orphan')
rows = C['rows']
W0, W1 = C['window']
A = sum(r['active'] for r in rows)
P = sum(r['payers'] for r in rows)
V = sum(r['rev'] for r in rows)
NAME = {'US': '美国', 'RU': '俄罗斯', 'DE': '德国', 'CA': '加拿大', 'GB': '英国', 'CN': '中国大陆', 'FR': '法国', 'NL': '荷兰',
        'AU': '澳大利亚', 'CH': '瑞士', 'PL': '波兰', 'TW': '台湾', 'KR': '韩国', 'UA': '乌克兰', 'ES': '西班牙', '(空)': '国家为空',
        'HK': '香港', 'CZ': '捷克', 'ZA': '南非', 'SE': '瑞典', 'NO': '挪威'}
REG = {'北美': 'US CA', '西欧': 'DE GB FR NL CH AT BE IE LU', '南欧': 'ES IT PT GR MT CY', '北欧': 'SE NO DK FI IS',
       '东欧俄语区': 'RU UA BY KZ PL CZ SK HU RO BG RS HR SI LT LV EE MD GE AM AZ UZ KG BA MK ME AL', '大洋洲': 'AU NZ',
       '拉美': 'BR MX AR CL CO PE EC VE UY PY BO CR PA DO GT PR HN SV NI CU',
       '中东北非': 'TR SA AE IL EG QA KW IQ IR JO LB OM BH MA DZ TN LY', '东亚': 'JP KR TW HK MO CN MN',
       '东南亚南亚': 'ID TH VN PH MY SG MM KH LA IN PK BD LK NP'}
m = {c: k for k, v in REG.items() for c in v.split()}
agg = {}
for r in rows:
    a = agg.setdefault(m.get(r['country'], '其它'), [0, 0, 0.0])
    a[0] += r['active']
    a[1] += r['payers']
    a[2] += r['rev']
regs = sorted(agg.items(), key=lambda x: -x[1][2])


def pct(x, t):
    return x / t * 100


west = sum(agg[k][2] for k in ('北美', '西欧', '南欧', '北欧', '东欧俄语区', '大洋洲')) / V * 100
lam_me = (agg['拉美'][2] + agg['中东北非'][2]) / V * 100


def bar(p, color):
    return f'<div class="bar"><i style="width:{min(100, p):.1f}%;background:{color}"></i><b>{p:.1f}%</b></div>'


def cells(rev, pay, act, tv, tp, ta):
    return (f'<td>{bar(pct(rev, tv), "var(--c1)")}</td><td>{bar(pct(pay, tp), "var(--c2)")}</td><td>{bar(pct(act, ta), "var(--c3)")}</td>'
            f'<td class="n">${rev:,.0f}</td><td class="n">{pay:,}</td><td class="n">{act:,}</td>')


HEAD3 = '<th>付费金额占比</th><th>付费人数占比</th><th>活跃人数占比</th><th class="n">付费金额</th><th class="n">付费人数</th><th class="n">活跃人数</th>'


def reg_table():
    o = f'<table><tr><th>大区</th>{HEAD3}<th class="n">付费玩家人均（ARPPU）</th></tr>'
    for k, a in regs:
        o += f'<tr><td>{k}</td>{cells(a[2], a[1], a[0], V, P, A)}<td class="n">${a[2] / max(1, a[1]):,.0f}</td></tr>'
    return o + (f'<tr class="tot"><td>合计</td><td>100%</td><td>100%</td><td>100%</td><td class="n">${V:,.0f}</td>'
                f'<td class="n">{P:,}</td><td class="n">{A:,}</td><td class="n">${V / P:,.0f}</td></tr></table>')


def country_table(n=15):
    o = f'<table><tr><th>#</th><th>国家/地区</th><th>大区</th>{HEAD3}<th class="n">付费玩家人均（ARPPU）</th></tr>'
    for i, r in enumerate(rows[:n], 1):
        flag = ' <span class="warn">未核</span>' if r['country'] in ('CN', '(空)') else ''
        o += (f'<tr><td>{i}</td><td>{NAME.get(r["country"], r["country"])} {r["country"]}{flag}</td><td>{m.get(r["country"], "其它")}</td>'
              f'{cells(r["rev"], r["payers"], r["active"], V, P, A)}<td class="n">${r["rev"] / max(1, r["payers"]):,.0f}</td></tr>')
    rest = rows[n:]
    ra = sum(r['active'] for r in rest)
    rp = sum(r['payers'] for r in rest)
    rv = sum(r['rev'] for r in rest)
    o += (f'<tr><td></td><td>其余 {len(rest)} 个国家/地区</td><td>—</td>{cells(rv, rp, ra, V, P, A)}'
          f'<td class="n">${rv / max(1, rp):,.0f}</td></tr>')
    return o + '</table>'


RDEF = (('超R', '≥$1000'), ('大R', '$200~999'), ('中R', '$50~199'), ('小R', '$1~49'), ('窗前未付费', '窗口内首次付费'))


def r_table():
    o = ('<table><tr><th>R 级（窗口前累计付费）</th><th class="n">付费人数</th><th class="n">窗口付费金额</th>'
         '<th>占窗口总额</th><th>金额前 6 国（占本档金额 / 人数）</th></tr>')
    for R, d in RDEF:
        rs = [r for r in RL['rows'] if r['r'] == R]
        p = sum(r['payers'] for r in rs)
        v = sum(r['rev'] for r in rs)
        top = sorted(rs, key=lambda r: -r['rev'])[:6]
        tops = ' · '.join(f'{NAME.get(r["country"], r["country"])} {r["rev"] / v * 100:.0f}%（{r["payers"]}人）' for r in top)
        o += (f'<tr><td>{R} <small>{d}</small></td><td class="n">{p:,}</td><td class="n">${v:,.0f}</td>'
              f'<td>{bar(pct(v, V), "var(--c1)")}</td><td>{tops}</td></tr>')
    return o + '</table>'


LN = {'en': '英语', 'ru': '俄语', 'de': '德语', 'cn': '简体中文', 'zh': '繁体中文', 'fr': '法语', 'pl': '波兰语', 'sp': '西班牙语',
      'ua': '乌克兰语', 'kr': '韩语', 'po': '葡萄牙语', 'it': '意大利语', 'id': '印尼语', 'jp': '日语', 'th': '泰语', 'tr': '土耳其语',
      '(空)': '空'}
L = LG['rows']
LA = sum(r['active'] for r in L)
LP = sum(r['payers'] for r in L)
LV = sum(r['rev'] for r in L)


def lang_table():
    o = f'<table><tr><th>客户端语言</th>{HEAD3}</tr>'
    for r in L:
        o += f'<tr><td>{LN.get(r["lang"], r["lang"])} {r["lang"]}</td>{cells(r["rev"], r["payers"], r["active"], LV, LP, LA)}</tr>'
    return o + '</table>'


us = rows[0]
o1 = OR['rows'][0]
cn = [r for r in rows if r['country'] == 'CN'][0]
emp = [r for r in rows if r['country'] == '(空)'][0]
super_rev = sum(r['rev'] for r in RL['rows'] if r['r'] == '超R')
top5 = sum(pct(r['rev'], V) for r in rows[:5])
asia3 = sum(pct(r['rev'], V) for r in rows[:15] if r['country'] in ('CN', 'TW', 'KR'))
SQLS = (('country', '① 国家分布'), ('rlevel', '② R 级 × 国家'), ('lang', '③ 语言分布'), ('orphan', '④ 对账：付费玩家是否都有登录记录'))
sql = ''.join(f'<h4>{t}</h4><pre>{html.escape(G(k)["sql"])}</pre>' for k, t in SQLS)
regmap = '；'.join(f'{k}：{v}' for k, v in REG.items())

CSS = '''
:root{--bg:#f6f4ef;--card:#fff;--ink:#1d2330;--mut:#667085;--line:#e4e0d6;--c1:#c2410c;--c2:#1d4ed8;--c3:#64748b;--ok:#166534;--okbg:#ecfdf3;--wbg:#fff7e6;--w:#92400e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 "Microsoft YaHei","PingFang SC",system-ui,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 16px 60px}h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:34px 0 10px;border-left:5px solid var(--c1);padding-left:10px}h4{margin:16px 0 4px}
.sub{color:var(--mut);margin:0 0 18px}.big{background:var(--wbg);border:2px solid #f0c36d;border-radius:12px;padding:16px 20px;font-size:16px}.big b{color:var(--c1)}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:16px 0}.kpi div{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.kpi b{display:block;font-size:26px;color:var(--c1)}.kpi span{color:var(--mut);font-size:13px}
.rec{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}.rec div{background:var(--okbg);border:1px solid #abefc6;border-radius:10px;padding:12px 16px}.rec h3{margin:0 0 4px;font-size:16px;color:var(--ok)}.rec .no{background:var(--wbg);border-color:#f0c36d}.rec .no h3{color:var(--w)}
.con{background:#eef4ff;border-left:4px solid var(--c2);padding:9px 14px;border-radius:6px;margin:8px 0 10px}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}table{border-collapse:collapse;width:100%;min-width:860px;font-size:13.5px}th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}th{background:#faf8f3;font-weight:600;white-space:nowrap}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}tr.tot td{font-weight:700;background:#faf8f3}
.bar{position:relative;height:18px;min-width:120px;background:#f1eee6;border-radius:4px}.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:4px;opacity:.85}.bar b{position:relative;padding-left:6px;font-size:12px;line-height:18px;font-weight:600;text-shadow:0 0 3px #fff,0 0 3px #fff}
.warn{background:#fee4e2;color:#b42318;border-radius:4px;padding:0 5px;font-size:12px}small{color:var(--mut)}pre{background:#1d2330;color:#e6e9ef;padding:12px;border-radius:8px;overflow-x:auto;font-size:12px;white-space:pre-wrap}.note{color:var(--mut);font-size:13px}ul{margin:6px 0;padding-left:22px}.lg span{display:inline-block;margin-right:14px;font-size:13px}.lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px}
'''

BODY = f'''
<h1>X3 玩家画像 · 互动视频「通用男主角」定形</h1>
<p class="sub">数据窗口 {W0} ~ {W1}（近 30 天，数仓北京时间分区）· 出数日期 2026-11-11 · 用途：给不露正脸的玩家化身定肤色 / 发色 / 年龄感</p>
<div class="big"><b>结论：男主角按「欧美白人男性」做是对的——近 30 天付费金额的 {west:.0f}% 来自北美、欧洲（含俄语区）和大洋洲，其中美国一国占 {pct(us["rev"], V):.0f}%。</b>
拉美 + 中东北非合计只有 {lam_me:.1f}%，东亚 {pct(agg["东亚"][2], V):.1f}%。<br>
年龄<b>没有数据</b>：数仓里没有年龄、性别字段，「35+」目前只有 10-14 的口头判断，这页不能替它背书。<br>
<small>人种是按玩家所在国家/地区推断的，不是玩家自报；国家取登录上报值。</small></div>
<div class="kpi">
<div><b>{pct(agg["北美"][2], V):.1f}%</b><span>付费金额来自北美（美国 {pct(us["rev"], V):.1f}% + 加拿大）</span></div>
<div><b>{west:.0f}%</b><span>付费金额来自北美 + 欧洲（含俄语区）+ 大洋洲</span></div>
<div><b>{pct(agg["东欧俄语区"][0], A):.1f}%</b><span>活跃人数来自东欧俄语区（人最多，但付费金额只占 {pct(agg["东欧俄语区"][2], V):.1f}%）</span></div>
<div><b>未核</b><span>年龄、性别：数仓无字段</span></div></div>

<h2>男主角建议</h2><div class="rec">
<div><h3>肤色：浅肤色（白人）范围，偏自然不偏苍白</h3>付费主力在美国、俄罗斯、德国、加拿大、英国。现在试出来的「偏白肤色」对得上；不需要为拉美或中东做深肤色版本（两区合计 {lam_me:.1f}%）。</div>
<div><h3>发色：深棕到棕，短发</h3>美国、西欧、俄语区男性里都常见，不会让某个主力地区觉得「不是我」。不建议纯金发（偏北欧，北欧只占 {pct(agg["北欧"][2], V):.1f}%）或纯黑直发（观感偏东亚，东亚 {pct(agg["东亚"][2], V):.1f}%）。<small>这条是按地区构成给的判断，没有玩家自报数据，未验证。</small></div>
<div class="no"><h3>年龄感：数据定不了</h3>数仓没有年龄。若沿用「35+」口径，背影上能体现的是肩背厚度、鬓角和手部；但「到底多大」需要投放后台的受众年龄报表或一次问卷来定。</div></div>

<h2>1. 按大区：钱从哪来</h2>
<div class="con">北美一个区贡献 {pct(agg["北美"][2], V):.1f}% 的付费金额，却只有 {pct(agg["北美"][0], A):.1f}% 的活跃人数；东欧俄语区正相反，人占 {pct(agg["东欧俄语区"][0], A):.1f}%、钱占 {pct(agg["东欧俄语区"][2], V):.1f}%。代入感优先照顾付费主力，就是先照顾北美。</div>
<p class="lg"><span><i style="background:var(--c1)"></i>付费金额占比</span><span><i style="background:var(--c2)"></i>付费人数占比</span><span><i style="background:var(--c3)"></i>活跃人数占比</span></p>
<div class="tw">{reg_table()}</div>
<p class="note">窗口 {W0} ~ {W1}，全服。分母：金额占比 ÷ 窗口全部付费金额 ${V:,.0f}；付费人数占比 ÷ 窗口全部付费玩家 {P:,}；活跃占比 ÷ 窗口全部登录玩家 {A:,}。人均付费 = 该区金额 ÷ 该区付费人数。大区按国家代码归并，归并表见页末；「其它」主要是国家为空和南非。</p>

<h2>2. 前 15 国</h2>
<div class="con">美国、俄罗斯、德国、加拿大、英国五国合计占付费金额 {top5:.0f}%。前 15 里非欧美的只有中国大陆、台湾、韩国，合计 {asia3:.1f}%。</div>
<div class="tw">{country_table()}</div>
<p class="note">窗口、分母同上。<span class="warn">未核</span>：中国大陆 {cn["payers"]} 人付了 ${cn["rev"]:,.0f}、国家为空 {emp["payers"]} 人付了 ${emp["rev"]:,.0f}，人均上千美元；是真实玩家还是内部 / 代充账号没有核实，表里照列，结论没有依赖这两行。</p>

<h2>3. 分 R 级：超 R、大 R 来自哪</h2>
<div class="con">超 R 贡献窗口付费金额的 {pct(super_rev, V):.0f}%，其中一半以上来自美国；每一档都是美国第一、俄罗斯第二，第三位在超R / 大R 是德国，中R 是英国、小R 是挪威（9 人）、窗前未付费是中国大陆（8 人，未核）。没有哪一档由另一类地区主导。</div>
<div class="tw">{r_table()}</div>
<p class="note">窗口同上。R 级 = 玩家在窗口开始前（≤2026-10-12）的累计付费，用订单表现算，没用数仓 R 级快照表。「占窗口总额」分母 = ${V:,.0f}。</p>

<h2>4. 客户端语言（辅助）</h2>
<div class="con">英语客户端占付费金额 {pct(L[0]["rev"], LV):.0f}%，俄语 {pct(L[1]["rev"], LV):.1f}%，德语 {pct(L[2]["rev"], LV):.1f}%，和国家分布互相印证。</div>
<div class="tw">{lang_table()}</div>
<p class="note">窗口同上。语言取玩家窗口内最后一次登录上报的 locale_language；分母为窗口全部付费金额 / 付费玩家 / 登录玩家。</p>

<h2>5. 年龄和性别：未核</h2><ul>
<li><b>数仓没有</b>：X3 库全部字段名里搜 gender / sex / age / birth，没有年龄、性别、生日字段（命中的都是 language、package 这类含 age 字样的列）。</li>
<li>问卷表 <code>ods_pb_user_survey</code> 在 X3 下是 0 行；另一张 <code>ods_questionnaire_data_pf</code> 视图已失效，查询直接报错，里面有没有内容不知道。</li>
<li><b>可能有的地方</b>（都没查）：投放后台的受众报表（按年龄段、性别的花费与转化）；历史玩家问卷；客服或社群调研。</li>
<li>没有用国家去猜年龄。</li></ul>

<h2>口径说明</h2><ul>
<li><b>时间窗</b>：partition_date {W0} ~ {W1}（字符串分区，北京时间）。末日 {W1} 是出数当天，该日分区不完整，对占比影响很小但绝对值会略低。</li>
<li><b>活跃</b>：窗口内 <code>ods_user_login</code> 有记录的去重 user_id，{A:,} 人，含当期新注册玩家。</li>
<li><b>付费</b>：<code>ods_user_order</code> pay_status=1，金额 = sum(pay_price)（美元标价），按 user_id 去重 {P:,} 人，${V:,.0f}。</li>
<li><b>国家 / 语言</b>：每个玩家取窗口内最后一次登录的 country / locale_language，一个玩家只算进一个国家。</li>
<li><b>对账</b>：窗口付费玩家 {o1["payers_all"]:,} 人、${o1["rev_all"]:,.0f}，其中有登录记录的 {o1["payers_with_login"]:,} 人、${o1["rev_with_login"]:,.0f}，全部对上。</li>
<li><b>没做的</b>：没剔除内部 / 测试账号；没按服段拆；没看更长窗口是否稳定。</li>
<li><b>来源</b>：① 历史产物：未核（KB 里没找到往期玩家画像报告）② 代码 / 配置：未核（本题不涉及活动配置；country 字段的上报逻辑没去读客户端代码）③ 数仓：<code>q_run.py</code>，2026-11-11 跑数，结果在同目录 <code>gt_*.json</code>。</li></ul>
<h4>大区归并表</h4><p class="note">{regmap}；其余归「其它」。</p>
{sql}
'''

H = ('<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
     '<title>X3 玩家画像 · 男主角定形</title><style>' + CSS + '</style></head><body><div class="wrap">' + BODY + '</div></body></html>')
io.open('X3_玩家画像_男主角定形_20261112.html', 'w', encoding='utf-8').write(H)
print('ok', len(H), 'west', round(west, 1), 'lam_me', round(lam_me, 2), 'top5', round(top5, 1))
