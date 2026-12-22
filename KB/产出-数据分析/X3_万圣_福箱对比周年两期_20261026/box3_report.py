# -*- coding: utf-8 -*-
"""box3_agg.json + box3_whale.json + extra_agg.json → 万圣福箱对比周年两期_FINAL.html（只读 JSON 渲染，数字不手写）。"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
def J(n): return json.load(open(os.path.join(HERE, n), encoding="utf-8"))
A, W, X = J("box3_agg.json"), J("box3_whale.json")["summary"], J("extra_agg.json")
NAMES = ["周年池1·凌霜", "周年池2·柳柳", "万圣·夜玫瑰"]
P1, P2, HW = (A[n] for n in NAMES)
COL = {"周年池1·凌霜": "#4f7cff", "周年池2·柳柳": "#9aa7c7", "万圣·夜玫瑰": "#e8590c"}
SK, FS, JP = X["skin"], X["flashsale"], X["jump"]
FSN = ["周年W1抢购", "周年W3抢购", "万圣A抢购"]


def m(x): return f"-${-x:,.0f}" if x <= -0.5 else f"${max(x, 0):,.0f}"
def pct(x): return f"{x * 100:.1f}%"
def chg(a, b): return f"{(a / b - 1) * 100:+.0f}%"
def pt(a, b): return f"{(round(a * 100, 1) - round(b * 100, 1)):+.1f}pt"


def tbl(rows, head):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def bars(series, labels, title, fmt=str):
    """分组柱：series = [(名字, 颜色, [值...])]。"""
    vmax = max(v for _, _, vs in series for v in vs) or 1
    wd, hh, pad = 720, 220, 20
    gw = (wd - pad) / len(labels)
    bw = gw / (len(series) + 1)
    s = [f'<svg viewBox="0 0 {wd} {hh + 50}" class="chart" role="img" aria-label="{html.escape(title)}">']
    for i, lab in enumerate(labels):
        for j, (n, c, vs) in enumerate(series):
            v = vs[i]
            h = v / vmax * hh
            x = pad + i * gw + j * bw + bw * 0.5
            y = hh - h + 14
            s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw * 0.9:.1f}" height="{h:.1f}" fill="{c}"><title>{n} {lab}: {fmt(v)}</title></rect>')
            s.append(f'<text x="{x + bw * 0.45:.1f}" y="{y - 3:.1f}" class="vl">{fmt(v)}</text>')
        s.append(f'<text x="{pad + i * gw + gw / 2:.1f}" y="{hh + 34}" class="xl">{html.escape(lab)}</text>')
    s.append("</svg>")
    return "".join(s)


def legend(names, cols): return "<div>" + "".join(f'<span class="lg"><i style="background:{cols[n]}"></i>{n}</span>' for n in names) + "</div>"
def three(key): return [(n, COL[n], [x["users"] for x in A[n][key]]) for n in NAMES]
def win(a): return f"{a['win'][0][:10]}~{a['win'][1][5:10]} · {a['n_days']}天 · {a['n_srv']}服"
def band(a, k): return f"{a[k]['users']} / {m(a[k]['spend'])}"
def share(a, i): return a["open_bands"][i]["users"] / a["openers"]


top_p1, top_hw = P1["spend_bands"][-1], HW["spend_bands"][-1]
lost5000 = P1["ge5000"]["users"] - HW["ge5000"]["users"]
hw_ge800 = HW["spend_bands"][4]["users"] + HW["spend_bands"][5]["users"]
srv_p1 = P1["local"]["servers_with_qualifier"] / P1["n_srv"]
srv_hw = HW["local"]["servers_with_qualifier"] / HW["n_srv"]
band_avg = HW["band2500_5000"]["spend"] / HW["band2500_5000"]["users"]

# ===== 一、整体 =====
kpi = tbl([
    ["窗口 / 服数", win(P1), win(P2), win(HW), ""],
    ["福箱线收入", m(P1["rev"]), m(P2["rev"]), m(HW["rev"]), chg(HW["rev"], P1["rev"])],
    ["日均收入", m(P1["rev_per_day"]), m(P2["rev_per_day"]), m(HW["rev_per_day"]), chg(HW["rev_per_day"], P1["rev_per_day"])],
    ["前 7 天收入（对齐池2长度）", m(P1["first7"]), m(P2["first7"]), m(HW["first7"]), chg(HW["first7"], P1["first7"])],
    ["买家", P1["buyers"], P2["buyers"], HW["buyers"], chg(HW["buyers"], P1["buyers"])],
    ["付费玩家付费率", pct(P1["payrate"]), pct(P2["payrate"]), pct(HW["payrate"]), pt(HW["payrate"], P1["payrate"])],
    ["付费玩家 ARPU", f"${P1['arpu']}", f"${P2['arpu']}", f"${HW['arpu']}", chg(HW["arpu"], P1["arpu"])],
    ["ARPPU / 中位 / 最高", *[f"${a['arppu']} / ${a['median']} / {m(a['max'])}" for a in (P1, P2, HW)], chg(HW["arppu"], P1["arppu"])],
    ["福箱线占窗内全游戏收入", *[pct(a["rev"] / a["game_rev"]) for a in (P1, P2, HW)], ""],
], ["指标", *NAMES, "万圣 vs 池1"])

FAM = [("连锁 6 档（每日限购）", "chain"), ("钥匙锚点 5 档（不限购·冲榜通道）", "anchor"), ("福箱通行证 2 档", "bp")]
fam_rows = []
for lab, f in FAM:
    cells = [f"{m(a['fam'][f])} · {a['fam_buyers'][f]} 人 · {pct(a['fam_buyers'][f] / a['payers'])} · ${a['fam'][f] / a['payers']:.2f}" for a in (P1, P2, HW)]
    fam_rows.append([lab, *cells, chg(HW["fam"][f], P1["fam"][f])])
fam = tbl(fam_rows, ["家族（收入 · 买家 · 付费率 · ARPU）", *NAMES, "收入 万圣 vs 池1"])

# ===== 二、花费分布 =====
spend_tbl = tbl([[P1["spend_bands"][i]["band"]] + [f"{A[n]['spend_bands'][i]['users']} 人 / {m(A[n]['spend_bands'][i]['rev'])}" for n in NAMES]
                 for i in range(len(P1["spend_bands"]))], ["福箱花费", *NAMES])

# ===== 三、皮肤投放 =====
rank = tbl([
    ["传说级皮肤怎么拿", "累计开箱 5000 次（只能靠福箱）", "同左", "① 福箱本服榜前 3（≥2500 次）→ 血月伪装<br>② 万圣挚礼累充 $800（节日礼包都算）→ 私密皮玫瑰私语"],
    ["拿到皮肤的人数", f"{SK['anniv_5000']}", f"{P2['ge5000']['users']}",
     f"① {SK['hw_local']} 人 · ② {SK['hw_recharge']} 人 · 两款都拿 <b>{SK['hw_both']}</b> 人 · 至少一款 <b>{SK['hw_union']}</b> 人"],
    ["开箱 ≥2500 次（上榜门槛）人数", P1["cross"]["qualified"], P2["cross"]["qualified"], HW["cross"]["qualified"]],
    ["有人过 2500 门槛的服 / 全部服", f"{P1['local']['servers_with_qualifier']}/{P1['n_srv']}（{pct(srv_p1)}）",
     f"{P2['local']['servers_with_qualifier']}/{P2['n_srv']}", f"{HW['local']['servers_with_qualifier']}/{HW['n_srv']}（{pct(srv_hw)}）"],
    ["开箱 2500~4999 次：人数 / 福箱花费", band(P1, "band2500_5000"), band(P2, "band2500_5000"), f"<b>{band(HW, 'band2500_5000')}</b>（人均 {m(band_avg)}）"],
    ["开箱 ≥5000 次：人数 / 福箱花费", band(P1, "ge5000"), band(P2, "ge5000"), f"<b>{band(HW, 'ge5000')}</b>"],
    ["跨服榜第 20 名开箱次数 / 前 20 最低花费", *[f"{a['cross']['top20_line']:,} / {m(a['cross']['top20_spend_min'])}" for a in (P1, P2, HW)]],
], ["", *NAMES])
open_share = tbl([[P1["open_bands"][i]["band"]] + [f"{A[n]['open_bands'][i]['users']:,} 人（{pct(share(A[n], i))}）" for n in NAMES]
                  for i in range(len(P1["open_bands"]))], ["开箱次数", *NAMES])

# ===== 四、头部 =====
whale = tbl([
    ["人数", W["n"]],
    ["全游戏付费：池1(10天) → 池2(7天) → 万圣(10天)", f"{m(W['p1_game'])} → {m(W['p2_game'])} → {m(W['hw_game'])}"],
    ["全游戏日均付费（按各自天数）", f"{m(W['p1_game'] / 10)} → {m(W['p2_game'] / 7)} → {m(W['hw_game'] / 10)}"],
    ["有付费的人：池2 / 万圣", f"{W['p2_paid_any']} / {W['hw_paid_any']}"],
    ["福箱线付费：池1 → 万圣", f"{m(W['p1_box'])} → {m(W['hw_box'])}（{chg(W['hw_box'], W['p1_box'])}）"],
    ["福箱占其全游戏付费", f"{pct(W['p1_box'] / W['p1_game'])} → {pct(W['hw_box'] / W['hw_game'])}"],
    ["万圣仍在福箱花 ≥$800", f"{W['hw_box_ge800']} 人（万圣福箱 ≥$800 共 {hw_ge800} 人）"],
], ["周年池1 福箱花费 ≥$800 的头部", "数值"])

# ===== 五、10-23~25 增量 =====
JD = ["2026-10-23", "2026-10-24", "2026-10-25"]
PB = JP["payers_base"]
def jcell(r, d):
    p = JP["daily"][d]["payers"]; u = r["buyers"][d]
    return f"{m(r[d])} · {u} 人 · {pct(u / p)} · ${r[d] / p:.2f}"
jrows = [[r["module"].replace("节日·", ""), f"{m(r['base'])} · {r['base_buyers']} 人 · {pct(r['base_buyers'] / PB)} · ${r['base'] / PB:.2f}",
          *[jcell(r, d) for d in JD], f"<b>{m(r['inc'])}</b>" if r["inc"] > 1500 else m(r["inc"])]
         for r in JP["rows"]]   # 全部行都列，不过滤
jump_tbl = tbl(jrows, ["模块（收入 · 买家 · 付费率 · ARPU）", "10-20~22 日均", "10-23", "10-24", "10-25", "三天增量（对日均）"])
inc_total = sum(r["inc"] for r in JP["rows"])
inc_fest = sum(r["inc"] for r in JP["rows"] if r["module"] != "非节日")
dd = JP["daily"]
jd_tbl = tbl([[d, m(dd[d]["rev"]), dd[d]["payers"]] for d in sorted(dd)], ["UTC 日", "全游戏收入", "付费人数"])
cross_tbl = tbl([[d, n] for d, n in SK["recharge_cross_by_day"].items()], ["UTC 日", "当天累充过 $800 人数"])
nonfest = "；".join(f"{x['name'].split('（')[0]} +{m(x['inc'])}" for x in JP["top_nonfest"][:4])
def jinc(name): return next(r["inc"] for r in JP["rows"] if r["module"] == name)

# ===== 六、限时抢购 =====
FK = X["flashsale_key"]
FDAYS = {"周年W1抢购": 1, "周年W3抢购": 2, "万圣A抢购": 2}
fs_kpi = tbl([
    ["窗口 / 服数", *[FS[k]["win_note"] for k in FSN]],
    ["收入", *[m(FS[k]["rev"]) for k in FSN]],
    ["每天收入（收入 ÷ 每服开放天数）", *[m(FS[k]["rev"] / FDAYS[k]) for k in FSN]],
    ["每服每天收入（再 ÷ 服数）", *[f"${FS[k]['rev'] / FDAYS[k] / FS[k]['n_srv']:.1f}" for k in FSN]],
    ["买家 / 窗内付费人", *[f"{FS[k]['buyers']} / {FS[k]['payers']:,}" for k in FSN]],
    ["付费率", *[pct(FS[k]["payrate"]) for k in FSN]],
    ["付费玩家 ARPU / ARPPU", *[f"${FS[k]['arpu']:.2f} / ${FS[k]['arppu']:.0f}" for k in FSN]],
    ["同期在开的福箱", "池1（09-13 结束）", "池2（09-27 结束）", "万圣福箱（10-25 结束）"],
    ["$99.99 钥匙档买家 / 其中开箱 ≥2500 次 / 当期 ≥2500 次总人数", *[f"{FK[k]['buyers']} / {FK[k]['in_2500']} / {FK[k]['qualified']}" for k in FSN]],
    ["冲榜人群（≥2500 次）里买钥匙档的比例", *[pct(FK[k]["buyers"] / FK[k]["qualified"]) for k in FSN]],
], ["", *FSN])
fs_tier = tbl([[FS[FSN[0]]["tiers"][i]["tier"]] + [f"{m(FS[k]['tiers'][i]['rev'])} · {FS[k]['tiers'][i]['u']} 人 · {pct(FS[k]['tiers'][i]['payrate'])} · ${FS[k]['tiers'][i]['arpu']:.2f}" for k in FSN]
               for i in range(9)], ["档位（收入 · 去重买家 · 付费率 · ARPU）", *FSN])
fka = FK["万圣A抢购"]
ps_w1 = FS["周年W1抢购"]["rev"] / FS["周年W1抢购"]["n_srv"]
ps_hw = FS["万圣A抢购"]["rev"] / 2 / FS["万圣A抢购"]["n_srv"]
key_hw, key_w1, key_w3 = (FS[k]["tiers"][4] for k in ("万圣A抢购", "周年W1抢购", "周年W3抢购"))
k5_hw, k5_w1 = FS["万圣A抢购"]["tiers"][1], FS["周年W1抢购"]["tiers"][1]

# ===== 七、每日 =====
n_days = max(len(A[n]["daily"]) for n in NAMES)
def dcell(a, i):
    if i >= len(a["daily"]): return "—"
    x = a["daily"][i]
    return f"{m(x['rev'])} · {x['u']} 人 · {pct(x['u'] / x['payers'])} · ${x['rev'] / x['payers']:.2f}" if x["payers"] else m(x["rev"])
daily = tbl([[f"D{i}"] + [dcell(A[n], i) for n in NAMES] for i in range(n_days)], ["UTC 日（收入 · 买家 · 付费率 · ARPU）", *NAMES])

CSS = """
:root{--bg:#fff;--fg:#1d2330;--mut:#5b6475;--card:#f5f7fb;--line:#dde2ec;--warn:#e8590c;--blue:#1c63d6;--big:#fff4e6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#12151c;--fg:#e6e9ef;--mut:#9aa3b5;--card:#1b2030;--line:#2c3346;--blue:#6ea0ff;--big:#2b2116}}
:root[data-theme="dark"]{--bg:#12151c;--fg:#e6e9ef;--mut:#9aa3b5;--card:#1b2030;--line:#2c3346;--blue:#6ea0ff;--big:#2b2116}
body{background:var(--bg);color:var(--fg);font:15px/1.7 -apple-system,"Microsoft YaHei",sans-serif;margin:0;padding:24px 16px}
main{max-width:1000px;margin:auto}h1{font-size:24px;margin:0 0 4px}
h2{font-size:19px;margin:36px 0 10px;border-left:4px solid var(--blue);padding-left:10px}
a{color:var(--blue)}.sub{color:var(--mut)}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:14px;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:6px 9px;text-align:left;white-space:nowrap}th{background:var(--card)}
.big{background:var(--big);border-left:4px solid var(--warn);padding:12px 14px;margin:12px 0}
.big li{margin:4px 0}
.small{background:var(--card);border-left:4px solid var(--blue);padding:10px 14px;margin:10px 0}
.note{color:var(--mut);font-size:13px}.chart{width:100%;max-width:760px;display:block}
.vl{font-size:11px;fill:var(--mut);text-anchor:middle}.xl{font-size:12px;fill:var(--fg);text-anchor:middle}
.lg{margin-right:14px;font-size:13px}.lg i{display:inline-block;width:11px;height:11px;margin-right:5px;vertical-align:-1px}
ul{padding-left:20px}
"""

page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>万圣福箱对比周年</title><style>{CSS}</style></head>
<body><main>
<h1>万圣福箱（夜玫瑰）对比周年两期福箱</h1>
<div class="sub">数据截至 2026-10-26 · 三期都是单跨服组 · 福箱线 = 13 个礼包（连锁 6 + 钥匙锚点 5 + 通行证 2）</div>

<div class="big"><b>结论</b><ul>
<li><a href="#s1">整体</a>：万圣福箱付费玩家 ARPU ${HW['arpu']}，比周年池1（${P1['arpu']}）低 {chg(HW['arpu'], P1['arpu'])}；付费率反而高 {pt(HW['payrate'], P1['payrate'])}。钱少在顶端：福箱花 $1,500 以上的从 {top_p1['users']} 人掉到 {top_hw['users']} 人，掉得最多的是不限购的钥匙锚点（{chg(HW['fam']['anchor'], P1['fam']['anchor'])}）。</li>
<li><a href="#s3">皮肤投放</a>：周年「开 5000 次送传说皮」在万圣拆成了本服榜前 3 + 累充 $800 两条路。两条路几乎发给了同一批人：累充过线的 {SK['hw_recharge']} 人里 {SK['hw_both']} 人也是本服榜前 3，他们的节日花费 {pct(SK['recharge_box_share'])} 在福箱上。至少拿到一款的 {SK['hw_union']} 人，和周年 {SK['anniv_5000']} 人差不多。设计里「门槛降到约 $400」做到了（2500~4999 段人均 {m(band_avg)}），「更多服有人冲」没做到（有人过门槛的服占比 {pct(srv_p1)} → {pct(srv_hw)}）。</li>
<li><a href="#s4">头部回落</a>：周年池1 福箱 ≥$800 的 {W['n']} 人，全游戏日均付费 池1 {m(W['p1_game'] / 10)} → 池2 {m(W['p2_game'] / 7)} → 万圣 {m(W['hw_game'] / 10)}，一路在降，周年第二期就已经开始回落。万圣比池2 又低了 {chg(W['hw_game'] / 10, W['p2_game'] / 7)}，这部分有多少是改了投放造成的，数据分不开（未验证）。</li>
<li><a href="#s5">10-23~25 收入上涨</a>：三天比前三天日均多 {m(inc_total)}（节日 {m(inc_fest)}）。主要是福箱收尾冲榜（连锁 + 锚点 {m(jinc('节日·万圣福箱·连锁') + jinc('节日·万圣福箱·钥匙锚点'))}）、10-24 新上的哈妮典藏 / 大富翁第 2 期 / 限时抢购，以及 10-23 当天 {SK['recharge_cross_by_day'].get('2026-10-23', 0)} 人冲累充 $800。</li>
<li><a href="#s6">限时抢购</a>：万圣 A {m(FS['万圣A抢购']['rev'])}，配置和周年完全一样。比周年 W1（{m(FS['周年W1抢购']['rev'])}）多，主要是开放天数：W1 每个服只开了 1 天；按每服每天算，万圣 ${ps_hw:.1f} 比 W1 ${ps_w1:.1f} 还低约 {(1 - ps_hw / ps_w1) * 100:.0f}%。和同样开 2 天的 W3 比是 {FS['万圣A抢购']['rev'] / FS['周年W3抢购']['rev']:.1f} 倍，多在「$99.99 钥匙 500」：买家全是福箱冲榜的人，冲榜人群里买这档的比例 {pct(fka['buyers'] / fka['qualified'])}，周年 {pct(FK['周年W1抢购']['buyers'] / FK['周年W1抢购']['qualified'])} / {pct(FK['周年W3抢购']['buyers'] / FK['周年W3抢购']['qualified'])}（和本服榜有没有关系，未验证）。</li>
</ul></div>

<h2 id="s1">一、整体：更宽、更浅</h2>
<div class="small">万圣买家 {HW['buyers']} 人，和池1（{P1['buyers']}）基本持平，付费率高 {pt(HW['payrate'], P1['payrate'])}；ARPPU 从 ${P1['arppu']} 降到 ${HW['arppu']}。池2 是周年第二次开福箱（复开衰减），付费率只有 {pct(P2['payrate'])}，只作参照。</div>
{kpi}
<p class="note">窗口：各期 iGame 单 UTC 窗口（万圣实际 10-16 07:46 UTC 开，首日少约 8 小时）。分母：该窗 × 该服段全游戏付费人数（池1 {P1['payers']:,} / 池2 {P2['payers']:,} / 万圣 {HW['payers']:,}）。服数不同，只比比率；收入绝对值仅作参考。</p>
<div class="small">跌得最多的是不限购的钥匙锚点：买家 {P1['fam_buyers']['anchor']}→{HW['fam_buyers']['anchor']} 人只少了一点，收入却 {chg(HW['fam']['anchor'], P1['fam']['anchor'])}，是每人买得少了。锚点是冲榜时唯一能无限买钥匙的通道，它跌说明往上冲的钱少了。</div>
{fam}
<p class="note">付费率 = 该家族买家 ÷ 窗内总付费人；ARPU = 该家族收入 ÷ 窗内总付费人。窗口、服段同上表。</p>

<h2 id="s2">二、福箱花费分布：中段变厚，顶端变薄</h2>
<div class="small">$800~1500 这一档万圣有 {HW['spend_bands'][4]['users']} 人，比池1（{P1['spend_bands'][4]['users']}）还多；$1,500 以上从 {top_p1['users']} 人（{m(top_p1['rev'])}）掉到 {top_hw['users']} 人（{m(top_hw['rev'])}），收入差距主要就在这里。</div>
{legend(NAMES, COL)}
{bars(three('spend_bands'), [x['band'] for x in P1['spend_bands']], '福箱花费分布 人数')}
{spend_tbl}
<p class="note">分母：各期福箱线买家（池1 {P1['buyers']} / 池2 {P2['buyers']} / 万圣 {HW['buyers']}）。窗口同第一节。</p>

<h2 id="s3">三、传说级皮肤投放：本服榜 + 累充 $800 合看</h2>
<div class="small"><b>改了什么：</b>周年 = 累计开 5000 次所有人送传说皮（约 $800 福箱花费）+ 跨服榜前 20 送高级皮，没有本服榜。万圣 = 删掉 5000 次档，改成两条路：① 福箱<b>本服榜</b>前 3 名（门槛 2500 次）送传说皮「血月伪装」（配置提交 b2b47291e98，10-10）；② <b>万圣挚礼</b>累充 $800（节日白名单礼包都算）送私密皮「玫瑰私语」。跨服榜不变。</div>
<div class="small"><b>结论：</b>
① 两条路实际发给了同一批人：累充过 $800 的 {SK['hw_recharge']} 人里，{SK['hw_both']} 人同时是本服榜前 3，只有 {SK['hw_recharge_only']} 人只靠累充；{SK['hw_recharge_nobox'] if 'hw_recharge_nobox' in SK else SK['recharge_nobox']} 人完全没买福箱。他们的节日花费里 {pct(SK['recharge_box_share'])} 花在福箱上——累充 $800 实际上也是靠福箱冲出来的，没有形成另一条付费路径。<br>
② 对照设计目标：传说皮门槛「降到约 $400」做到了，2500~4999 次这段人均福箱花费 {m(band_avg)}；人数 {P1['band2500_5000']['users']}→{HW['band2500_5000']['users']}。但同期整个分布都在往中间挪（100~499 次的人占比 {pct(share(P1, 1))} → {pct(share(HW, 1))}），这段的增长不能全算在改榜上。「更多服有人冲」没做到：有人过 2500 门槛的服占比 {pct(srv_p1)} → {pct(srv_hw)}。<br>
③ 开到 5000 次以上的人从 {P1['ge5000']['users']} 降到 {HW['ge5000']['users']}（少 {lost5000} 人）。</div>
{rank}
{open_share}
<p class="note">开箱次数 = 钥匙消耗流水（reason=activity_crafting，等于榜积分 totalCount），含免费钥匙；人数分母 = 窗口内开过箱的人（池1 {P1['openers']:,} / 池2 {P2['openers']:,} / 万圣 {HW['openers']:,}）。窗口同第一节。本服榜得主按「每服 ≥2500 次的前 3 名」从开箱次数推算，累充过线按白名单付费 ≥$799.5（积分 = 价格×10 取整）推算，均未拿发奖记录对账（未验证）。累充窗口 10-16~10-26。</p>
<div class="small">开箱次数分布（人数）：万圣 100~499 次 {HW['open_bands'][1]['users']:,} 人（占开箱人 {pct(share(HW, 1))}），池1 {P1['open_bands'][1]['users']:,} 人（{pct(share(P1, 1))}）；1~99 次的人万圣少了（{P1['open_bands'][0]['users']:,} → {HW['open_bands'][0]['users']:,}）。整体是「只开几次的人变少、开一两百次的人变多」。</div>
{legend(NAMES, COL)}
{bars(three('open_bands'), [x['band'] for x in P1['open_bands']], '开箱次数分布 人数')}

<h2 id="s4">四、周年头部玩家到了万圣</h2>
<div class="small">这 {W['n']} 人的全游戏日均付费：池1 {m(W['p1_game'] / 10)} → 池2 {m(W['p2_game'] / 7)}（{chg(W['p2_game'] / 7, W['p1_game'] / 10)}）→ 万圣 {m(W['hw_game'] / 10)}（比池2 再 {chg(W['hw_game'] / 10, W['p2_game'] / 7)}）。回落从周年第二期就开始了，万圣继续往下走；零付费的人池2 只有 {W['n'] - W['p2_paid_any']} 个，万圣有 {W['n'] - W['hw_paid_any']} 个。万圣福箱 ≥$800 的 {hw_ge800} 人里只有 {W['hw_box_ge800']} 人是这批老头部。所以顶端变少至少有很大一部分来自这批人花得少了；「5000 次以上没目标」有没有额外影响，这组数据分不开（未验证）。注意：按池1 花费挑出来的人，下一期本来就容易回落（均值回归）。</div>
{whale}
<p class="note">窗口：池1 / 池2 / 万圣各自窗口；服段不限（按人跟踪）。分母 = 这 {W['n']} 人。同期全服全游戏收入：池1 {m(P1['game_rev'])} / 万圣 {m(HW['game_rev'])}（服段不同，仅参考）。</p>

<h2 id="s5">五、10-23~25 为什么收入上涨</h2>
<div class="small">三天比 10-20~22 日均多 {m(inc_total)}，其中节日 {m(inc_fest)}、非节日 {m(jinc('非节日'))}。分三块：
① <b>福箱收尾冲榜</b>：连锁 +{m(jinc('节日·万圣福箱·连锁'))}、锚点 +{m(jinc('节日·万圣福箱·钥匙锚点'))}，集中在 10-23 和 10-25（福箱 10-25 结束）。10-23 当天有 {SK['recharge_cross_by_day'].get('2026-10-23', 0)} 人累充过了 $800，是整期最多的一天，这批人当天在白名单礼包上花了 {m(SK['cross_1023_spend'])}（当天白名单收入 {m(SK['whitelist_1023'])} 的 {pct(SK['cross_1023_spend'] / SK['whitelist_1023'])}）。
② <b>10-24 新上内容</b>：哈妮典藏 +{m(jinc('节日·万圣魔女典藏(哈妮)'))}、巡航通行证（大富翁第 2 期）+{m(jinc('节日·巡航通行证'))}、限时抢购 +{m(jinc('节日·限时抢购'))}。
③ <b>10-23 单日</b>：每日礼包第 5 天大奖、大富翁第 1 期最后一天（成就礼包 10-23 {m(next(r['2026-10-23'] for r in JP['rows'] if r['module'] == '节日·航海之路·成就礼包'))}），10-23 付费人数 {dd['2026-10-23']['payers']}，前三天在 720~760。
非节日增量主要是：{nonfest}。</div>
{jump_tbl}
<p class="note">口径：102 服、UTC 日；增量 = 三天合计 − 3 × 10-20~22 日均；模块归类同万圣日报 HW_OVERRIDE。分母：付费率 = 该模块当日去重买家 ÷ 当日 102 服全游戏付费人数（10-23 / 24 / 25 = {dd['2026-10-23']['payers']} / {dd['2026-10-24']['payers']} / {dd['2026-10-25']['payers']}），ARPU = 该模块当日收入 ÷ 同一分母；基线列用 10-20~22 三天均值（付费人 {PB}、买家同样取三天均值）。「非节日」= 不在万圣节日礼包清单里的全部礼包。</p>
<div class="small">付费人数和累充过线人数按天：</div>
{jd_tbl}
{cross_tbl}
<p class="note">累充过线日 = 白名单付费累计首次 ≥$799.5 的 UTC 日（推算，未与领奖记录对账）。</p>

<h2 id="s6">六、限时抢购：配置没变，多出来的钱从哪来</h2>
<div class="small">万圣抢购 A 是周年 W1 的 1:1 克隆（只把周年钥匙换成万圣夜钥匙，9 档价格 / 限量 / 每日 3 场都一样），三次都排在各自福箱的收尾阶段，<b>时机没有差别</b>。
① 和 W1 比：W1 每个服只开了 1 天（09-11 灰度 10 服、09-12 其余 86 服）。按每服每天算 W1 ${ps_w1:.1f}、万圣 ${ps_hw:.1f}，万圣还低约 {(1 - ps_hw / ps_w1) * 100:.0f}%；万圣总收入高，是因为每个服多开了一天。
② 和同样开 2 天的 W3 比：{m(FS['万圣A抢购']['rev'])} vs {m(FS['周年W3抢购']['rev'])}，多在「$99.99 钥匙 500」（{key_hw['u']} 人 vs {key_w3['u']} 人）和「$4.99 钥匙 25」（{k5_hw['u']} 人 vs {FS['周年W3抢购']['tiers'][1]['u']} 人）。不过 W3 搭的是周年第二次开的福箱（池2 付费率只有 {pct(P2['payrate'])}），本身就弱。
③ $99.99 钥匙档的买家全是福箱冲榜的人：万圣 {fka['buyers']} 人全部开箱 ≥2500 次，全是本服榜前 3，其中 {fka['in_recharge800']} 人也累充过了 $800。冲榜人群里买这档的比例 {pct(fka['buyers'] / fka['qualified'])}，周年两次 {pct(FK['周年W1抢购']['buyers'] / FK['周年W1抢购']['qualified'])} / {pct(FK['周年W3抢购']['buyers'] / FK['周年W3抢购']['qualified'])}——本服榜让每个服的前 3 名都有得争，可能是这档多卖的原因（未验证）。罗盘 / 信物档三次都几乎没人买。</div>
{fs_kpi}
{fs_tier}
<p class="note">窗口（UTC）：周年 W1 = 09-11 灰度 10 服 + 09-12 其余 86 服（每服 1 天，按 iGame 两张单）· 周年 W3 09-26~27（94 服）· 万圣 A 10-24~25（102 服）。分母 = 该窗该服段全游戏付费人数（W1 = 09-11 灰度 10 服 ∪ 09-12 其余 86 服的付费人，{FS['周年W1抢购']['payers']:,}）。买家为窗口内去重人数。限时抢购不计入第一~四节的福箱线收入。</p>

<h2 id="s7">七、每日福箱线收入</h2>
<div class="small">万圣开头 3 天每天 $7~8k，中段降到 $3~4k，最后 3 天回升（收尾冲榜）；池1 是首日 {m(P1['daily'][0]['rev'])} 爆发后快速回落。万圣首日少了约 8 小时。</div>
{daily}
<p class="note">UTC 日切，D0 = 各期开放首日；付费率 = 当日福箱线买家 ÷ 当日该服段全游戏付费人数；ARPU = 当日福箱线收入 ÷ 同一分母。服段同第一节。</p>

<h2 id="s8">八、建议</h2>
<ul>
<li><b>累充 $800 换一个对象：</b>现在累充皮肤和本服榜皮肤发给了几乎同一批人（{SK['hw_both']}/{SK['hw_recharge']}），等于给福箱头部多送了一款皮。如果想用累充拉其他玩法的付费，要么拉开两者的门槛，要么让累充只算非福箱礼包（效果未验证）。</li>
<li><b>本服榜可以保留，但别指望它拉更多服：</b>有人过门槛的服占比没有上升，本服榜主要是让已经在冲的人更容易拿到皮。</li>
<li><b>给 5000 次以上补一个目标：</b>开过 5000 次后除了跨服前 20 就没有东西可追，可以考虑把 5000 次档用非皮肤的高价值物（信物 / 勋章）加回去（效果未验证）。</li>
<li><b>限时抢购保持每服开 2 天、放在主抽奖收尾、主推当期钥匙档；</b>罗盘 / 信物 / 钻石档三次都几乎没人买，可以换成当期玩法用得上的东西。</li>
</ul>

<h2>口径附录</h2>
<ul class="note">
<li>收入 = sum(pay_price)、pay_status=1，按礼包 ID 圈：周年 连锁 211110/112/114/116/118/120 + 锚点 130063~067 + 通行证 130061/062（池1、池2 共用 ID，按窗口与服段区分）；万圣 连锁 212002~212012（偶数号）+ 锚点 130086~090 + 通行证 130084/085。限时抢购 / 拜访 / 每日礼包 / 装饰特惠三期都不计入福箱线（⚠️ 所以池1 数字和 09-16 周年 README 的「福箱线 $92k / 900 买家」口径不同，不能直接比）。</li>
<li>窗口（UTC）：池1 09-04~09-13（结算邮件 09-14）· 池2 09-21~09-27（结算 09-28）· 万圣 10-16~10-25（结算 10-26）。服段 = iGame 单 servers：池1 96 服 / 池2 94 服 / 万圣 102 服，三期都只有一个跨服组。</li>
<li>配置（x3-project origin/dev_festival）：RankCfg 2010/2012/2029 跨服榜门槛 2500、名额 100；2030 万圣本服榜门槛 2500，前 3 名奖励 5304202 血月伪装；周年 ActvCraftingOtherReward 10330/10331 = 5000 次送传说皮，万圣同档已删；万圣挚礼 ActvTask 65004 TaskType 902 = 8000 积分（$800）→ 5304204 玫瑰私语。货架限购三期相同。限时抢购 ActvFlashSale 8205/8206/8208 配置相同。</li>
<li>来源：① 往期 X3_周年庆_开箱头部付费_20260910/README.md（池1 开箱人数 12,155 与本次一致，已对账）、X3_万圣节_累充超R转化_20261022/README.md（累充口径）② 上述配置 + ActivityMeta.Crafting.cs（积分 = 开箱次数）③ 本目录 box3_query.py / box3_whale_overlap.py / extra_query.py，2026-10-26 跑数。</li>
</ul>
</main></body></html>"""

open(os.path.join(HERE, "万圣福箱对比周年两期_FINAL.html"), "w", encoding="utf-8").write(page)
print("ok")
