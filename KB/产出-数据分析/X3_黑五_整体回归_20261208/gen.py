"""X3 黑五整体回归 · 报告生成（只读 gt.json + 万圣 / 周年 gt.json，不取数）。口径见 口径统一.md。
运行：python gen.py → X3黑五整体回归_FINAL.html + rendered.json（audit.py 比对用）"""
import json, os, html

D = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(D, "gt.json"), encoding="utf-8"))
H = json.load(open(os.path.join(D, "..", "X3_万圣_整体回归_20261109", "gt.json"), encoding="utf-8"))
R = {}  # rendered 值（audit 用）

def put(k, v): R[k] = v; return v
def usd(x, d=0): return f"${x:,.{d}f}"
def pct(x, d=1): return f"{x*100:.{d}f}%"
UP, DN = "#1a7f37", "#cf222e"
def _mark(txt, d):
    if d > 0: return f'<b style="color:{UP}">{txt} ▲</b>'
    if d < 0: return f'<b style="color:{DN}">{txt} ▼</b>'
    return txt
def sg(x, d=1, thr=0.05):  # 涨跌幅：|x| ≥ 5% 上色
    t = f"{x*100:+.{d}f}%"
    return _mark(t, x) if abs(x) >= thr else t
def col(txt, b, h, thr, kind="rel", floor=0):
    """黑五值 b 对比万圣值 h：kind=rel 相对变化 ≥ thr 上色；kind=pp 百分点差 ≥ thr 上色。"""
    if b is None or h is None or (kind == "rel" and not h): return txt
    if abs(b - h) < floor: return txt   # 绝对差太小（小模块几毛钱、个位数人）不上色，免得满屏噪音
    d = (b - h) / h if kind == "rel" else b - h
    return _mark(txt, d) if abs(d) >= thr else txt
PP, RL = 0.03, 0.15   # 付费率 / 占比差 ≥ 3 个点，金额 / ARPU / 人数差 ≥ 15% 才上色
e = html.escape

# ---------------------------------------------------------------- 小组件
def svg_bars(items, fmt, w=640, unit=""):
    """items = [(label, value, color)] 横向条形图"""
    mx = max(v for _, v, _ in items) or 1
    rh, lw = 26, 190
    h = rh * len(items) + 10
    out = [f'<svg class="chart" viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px" role="img">']
    for i, (lb, v, c) in enumerate(items):
        y = 5 + i * rh; bw = (w - lw - 90) * v / mx
        out.append(f'<text x="{lw-8}" y="{y+16}" text-anchor="end" font-size="12" fill="#333">{e(lb)}</text>'
                   f'<rect x="{lw}" y="{y+3}" width="{max(bw,1):.1f}" height="17" rx="3" fill="{c}"/>'
                   f'<text x="{lw+bw+6:.1f}" y="{y+16}" font-size="12" fill="#333">{fmt(v)}{unit}</text>')
    return "".join(out) + "</svg>"

def table(head, rows, note):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    tb = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table><p class="note">{note}</p>'

def chap(cid, title, scope, big, body):
    return (f'<section id="{cid}"><h2>{e(title)}</h2><p class="scope">{scope}</p>'
            f'<div class="bigcon">{big}</div>{body}</section>')

def view(con, chart): return f'<div class="view"><div class="vc">{con}</div>{chart}</div>'

C_BF, C_HW, C_AN = "#d4462f", "#7a7a7a", "#c9a227"
mw = {(r["md"], r["ph"]): r for r in B["mod_window"]}
hw = {(r["md"], r["ph"]): r for r in H["mod_window"]}
ma = {r["md"]: r for r in B["mod_all"]}
hm = {r["md"]: r for r in H["mod_all"]}
mp = {(r["ph"], r["md"]): r for r in B["mod_phase"] if r["md"]}
SEG = B["meta"]["segments"]

def mrow(name, r, extra_max=True):
    mx = mp.get((r["ph"], r["md"]), {}).get("maxu")
    return [e(name), f'{r["ph"]} {r["f"][5:]}~{r["l"][5:]}', usd(r["rev"]), r["u"], f'{r["payers"]:,}', pct(r["payrate"]),
            usd(r["arpu"], 2), usd(r["arppu"]), usd(mx) if mx is not None else "—"]
MHEAD = ["模块", "自身窗口（首末成交）", "收入", "买家", "分母（同窗全游戏付费人数）", "付费率", "付费玩家 ARPU", "ARPPU", "最高单人"]
DEN_NOTE = "分母 = 该模块自身窗口（首末成交）内、该服段的全游戏付费人数；付费率 = 买家 ÷ 分母；付费玩家 ARPU = 收入 ÷ 分母；ARPPU = 收入 ÷ 买家。"

# ================================================================ 0 总览
af = B["arpc_final"]; fb, fh, fa = af["第一批"]["黑五"], af["第一批"]["万圣"], af["第一批"]["周年"]
lift_h, lift_a = af["第一批"]["lift"]["万圣"], af["第一批"]["lift"]["周年"]
# 12-08 用户定：不再用三清单交集 62 服做稳健性（老服玩家在自然减少），交集服数据仍在 gt.json arpc_final 里
ph = {r["ph"]: r for r in B["phase"]}; hph = {r["ph"]: r for r in H["phase"]}
tot, htot = ph[None], hph[None]
put("fest_rev", tot["frev"]); put("all_rev", tot["rev"]); put("payers", tot["payers"]); put("fbuyers", tot["fbuyers"])
put("arpc_bf", round(fb["arpc"], 1)); put("arpc_hw", round(fh["arpc3"], 1)); put("arpc_an3", round(fa["arpc3"], 1))
put("lift_arpc_hw", round(lift_h["arpc"], 3)); put("lift_fest_hw", round(lift_h["fest"], 3))
share, hshare = tot["frev"] / tot["rev"], htot["frev"] / htot["rev"]
# ---- 流水按日标化（12-08 用户：按日量化，不按周；各节日第一批服清单、全节窗口）
ANT = [p for p in json.load(open(os.path.join(D, '..', 'X3_周年庆_整体回归_20261008', 'gt.json'), encoding='utf-8'))['phase'] if p['ph'] is None][0]
DAYS = {"周年": 31, "万圣": 22, "黑五": 24}   # 周年 09-04~10-05 / 万圣 10-16~11-07 / 黑五 11-13~12-07，均 08:00 切
TT = {"周年": ANT, "万圣": htot, "黑五": tot}
def dfe(fn): return TT[fn]["frev"] / DAYS[fn]                       # 日均节日流水
def dal(fn): return TT[fn]["rev"] / DAYS[fn]                        # 日均全游戏流水
def dnf(fn): return (TT[fn]["rev"] - TT[fn]["frev"]) / DAYS[fn]     # 日均非节日流水
def gr(f, o="万圣"): return f("黑五") / f(o) - 1
hsh_d = htot["frev"] / htot["rev"]
put("daily_fest_bf", round(dfe("黑五"))); put("daily_all_bf", round(dal("黑五"))); put("daily_fest_growth_hw", round(gr(dfe), 3)); put("daily_all_growth_hw", round(gr(dal), 3))
kpi = (f'<div class="kpis"><div class="kpi"><b>{usd(tot["frev"])}</b><span>总节日流水（24 天 · 93 服），比万圣 {sg(tot["frev"]/htot["frev"]-1)}（万圣 22 天）</span></div>'
       f'<div class="kpi"><b>{usd(dfe("黑五"))}</b><span>日均节日流水，比万圣 {sg(gr(dfe))}、比周年 {sg(gr(dfe, "周年"))}</span></div>'
       f'<div class="kpi"><b>{usd(dal("黑五"))}</b><span>日均全游戏流水，比万圣 {sg(gr(dal))}、比周年 {sg(gr(dal, "周年"))}</span></div>'
       f'<div class="kpi"><b>{pct(share)}</b><span>节日流水占全游戏（万圣 {pct(hshare)}，周年 {pct(ANT["frev"]/ANT["rev"])}）</span></div>'
       f'<div class="kpi"><b>{usd(fb["arpc"],1)}</b><span>周 ARPC，比万圣 {sg(lift_h["arpc"])}，比周年前 3 周 {sg(lift_a["arpc"])}</span></div>'
       f'<div class="kpi"><b>{pct(fb["fpayrate"])}</b><span>周节日买家率（万圣 {pct(fh["fpayrate"])}）</span></div></div>')
wk_items = []
for fn, f, c in (("周年", fa, C_AN), ("万圣", fh, C_HW), ("黑五", fb, C_BF)):
    for w in f["weeks"][:3]:
        wk_items.append((f"{fn} W{w['w']}", w["arpc"], c))
v0 = view(f"黑五三周的周 ARPC 都高于万圣和周年同周：W1 {usd(fb['weeks'][0]['arpc'],1)}（万圣 {usd(fh['weeks'][0]['arpc'],1)}），"
          f"W2 {usd(fb['weeks'][1]['arpc'],1)}（万圣 {usd(fh['weeks'][1]['arpc'],1)}），W3 {usd(fb['weeks'][2]['arpc'],1)}（万圣 {usd(fh['weeks'][2]['arpc'],1)}）。W1 领先最多，W2 只高 {sg(lift_h['w2'])}。",
          svg_bars(wk_items, lambda v: usd(v, 1)))
arows = []
for sn in ("第一批",):
    for fn in ("周年", "万圣", "黑五"):
        f = af[sn][fn]; a3 = f["arpc3"]
        hh = af[sn]["万圣"] if fn == "黑五" else None
        c = (lambda t, b, h, th, k="rel": col(t, b, h, th, k)) if hh else (lambda t, b, h, th, k="rel": t)
        arows.append([sn, fn, f["n_servers"], c(usd(a3, 1), a3, hh and hh["arpc3"], 0.05), c(usd(f["fest3"], 1), f["fest3"], hh and hh["fest3"], 0.05),
                      c(usd(f["nonfest3"], 1), f["nonfest3"], hh and hh["nonfest3"], 0.05), usd(f["siren"], 1), f"{f['payers']:,.0f}", c(pct(f["fpayrate"]), f["fpayrate"], hh and hh["fpayrate"], PP, "pp")])
t0 = table(["服段", "节日", "服数", "周 ARPC（前 3 周）", "其中节日", "其中非节日", "其中海妖", "周付费人数", "周节日买家率"], arows,
           "ARPC = 每周流水 ÷ 每周去重付费人数，各节日从自己的开场时刻起每 7 天切，取前 3 个整周平均（黑五 11-13 08:00 起，末尾 3 天不成周不计；万圣 10-16 15:46 起；周年 09-04 08:00 起）。"
           "周节日买家率 = 每周买过节日包的人 ÷ 每周全游戏付费人数（分母 = 该周该服段全游戏付费人数）。⚠ 三个节日服数不同（93 / 102 / 96），只比比率。")
seg_rows = []
for s in ("S1", "S2", "S3"):
    r = ph[s]
    seg_rows.append([s, f'{SEG[s][0][5:]}~{SEG[s][1][5:]}', e(SEG[s][2]), usd(r["rev"]), f'{r["payers"]:,}', usd(r["frev"]), r["fbuyers"],
                     pct(r["fbuyers"] / r["payers"]), usd(r["frev"] / r["payers"], 2), pct(r["frev"] / r["rev"])])
seg_rows.append(["全节", "11-13~12-07", "—", usd(tot["rev"]), f'{tot["payers"]:,}', usd(tot["frev"]), tot["fbuyers"], pct(tot["fbuyers"] / tot["payers"]),
                 usd(tot["frev"] / tot["payers"], 2), pct(share)])
t1 = table(["段", "窗口", "主玩法", "全游戏收入", "全游戏付费人数（分母）", "节日收入", "节日买家", "节日付费率", "节日付费玩家 ARPU", "节日占比"], seg_rows,
           "93 服清单，北京时间 08:00 分界。分母 = 该段该服段全游戏付费人数；节日付费率 = 节日买家 ÷ 分母；节日付费玩家 ARPU = 节日收入 ÷ 分母。")

rv_rows = []
for fn in ("周年", "万圣", "黑五"):
    if fn == "黑五":
        g2 = lambda f: " / ".join(sg(gr(f, o)) for o in ("万圣", "周年"))
        rv_rows.append(["<b>黑五</b>", TT[fn]["nsv"], DAYS[fn], f"<b>{usd(tot['frev'])}</b>", f"<b>{usd(dfe(fn))}</b>", g2(dfe), usd(dal(fn)), g2(dal), usd(dnf(fn)), g2(dnf), pct(tot["frev"]/tot["rev"])])
    else:
        rv_rows.append([fn, TT[fn].get("nsv", 96), DAYS[fn], usd(TT[fn]["frev"]), usd(dfe(fn)), "", usd(dal(fn)), "", usd(dnf(fn)), "", pct(TT[fn]["frev"]/TT[fn]["rev"])])
tRV = table(["节日", "服数", "节日天数", "总节日流水", "日均节日流水", "黑五比万圣 / 周年", "日均全游戏流水", "黑五比万圣 / 周年", "日均非节日流水", "黑五比万圣 / 周年", "节日占比"], rv_rows,
            "全节窗口：周年 09-04~10-05（31 天）/ 万圣 10-16~11-07（22 天）/ 黑五 11-13~12-07（24 天），均北京 08:00 切；日均 = 全节总额 ÷ 天数。节日流水 = 节日包 sum(pay_price)，全游戏 = 全部付费单。"
            "服段 = 各节日自己的第一批服清单（黑五 93 / 万圣 102 / 周年 96 服），即当时在跑的主力服；老服玩家在自然减少，所以不限回同一批服比。来源 compute.py（各案 gt.json phase 全节行）。")
vRV = view(f"按日标化：黑五日均节日流水 {usd(dfe('黑五'))}，比万圣 {usd(dfe('万圣'))} {sg(gr(dfe))}、比周年 {usd(dfe('周年'))} {sg(gr(dfe,'周年'))}；"
           f"日均全游戏流水 {usd(dal('黑五'))}，比万圣 {sg(gr(dal))}；其中非节日 {sg(gr(dnf))}。"
           f"<br><b>三个数怎么对上</b>：万圣节日占 {pct(hsh_d)}、非节日占 {pct(1-hsh_d)}，全游戏增长 = {pct(hsh_d)} × {sg(gr(dfe))} + {pct(1-hsh_d)} × {sg(gr(dnf))} ≈ {sg(hsh_d*gr(dfe)+(1-hsh_d)*gr(dnf))}；"
           f"节日涨得比非节日快一点，所以节日占比从 {pct(hshare)} 升到 {pct(share)}。",
           svg_bars([(f"{fn}·日均节日流水", dfe(fn), {"周年": C_AN, "万圣": C_HW, "黑五": C_BF}[fn]) for fn in ("周年", "万圣", "黑五")]
                    + [(f"{fn}·日均全游戏流水", dal(fn), {"周年": C_AN, "万圣": C_HW, "黑五": C_BF}[fn]) for fn in ("周年", "万圣", "黑五")], usd))
big0 = (f"<b>流水增长（按日）</b>：总节日流水 {usd(tot['frev'])}（24 天），日均节日流水 {usd(dfe('黑五'))}，比万圣 {sg(gr(dfe))}；日均全游戏流水 {usd(dal('黑五'))}，比万圣 {sg(gr(dal))}。"
        f"黑五周 ARPC {usd(fb['arpc'],1)}，比万圣 {sg(lift_h['arpc'])}、比周年 {sg(lift_a['arpc'])}；"
        f"ARPC 的增长基本都在节日包上（节日部分 ARPC 比万圣 {sg(lift_h['fest'])}，非节日 {sg(lift_h['nonfest'])}），而且主要靠<b>买节日包的人变多</b>"
        f"（周节日买家率 {pct(fh['fpayrate'])} → {pct(fb['fpayrate'])}），不是人均买得更深。"
        f" 详见 <a href='#line'>收入结构</a>、<a href='#mono'>大富翁</a>、<a href='#sp'>黑五特惠</a>。")
S0 = chap("overview", "一、整体大盘", "窗口：黑五 11-13 08:00 → 12-07 08:00（24 天）；服段：黑五 W1 93 服清单（11-19 后 82 个实例服）；对照：万圣 102 服 / 周年 96 服（各节日自己的第一批服清单）。",
          big0, kpi + vRV + tRV + v0 + t0 + t1)

# ================================================================ 1 收入结构
la = {r["ln"]: r for r in B["line_all"] if r["ln"]}; hla = {r["ln"]: r for r in H["line_all"] if r["ln"]}
hla["常规货架"] = hla["货架"]  # 万圣「货架」= 每日礼包 + 限时抢购 + 许愿池 + 扭蛋机，与黑五「常规货架」同构（多一个扭蛋机）
NEWL = ["特惠直购", "双倍券", "集卡册"]; new_rev = sum(la[k]["rev"] for k in NEWL); put("new_lines_rev", new_rev)
gt_hw_gacha = next(r["rev"] for r in H["mod_all"] if r["md"] == "万圣扭蛋机")
order = sorted(la, key=lambda k: -la[k]["rev"])
lrows = [[e(k), usd(la[k]["rev"]), la[k]["u"], pct(la[k]["u"] / tot["payers"]), usd(la[k]["rev"] / tot["payers"], 2), usd(la[k]["rev"] / la[k]["u"]),
          col(pct(la[k]["rev"] / tot["frev"]), la[k]["rev"] / tot["frev"], hla[k]["rev"] / htot["frev"] if k in hla else None, PP, "pp"), (usd(hla[k]["rev"]) + " / " + pct(hla[k]["rev"] / htot["frev"])) if k in hla else "—"] for k in order]
for k in order: put(f"line_{k}", la[k]["rev"])
t2 = table(["线", "收入", "买家", "付费率", "付费玩家 ARPU", "ARPPU", "占节日收入", "万圣同线 收入 / 占比"], lrows,
           f"全节窗口 11-13~12-07，93 服。分母 = 全节该服段全游戏付费人数 {tot['payers']:,}（万圣 {htot['payers']:,}），全节摊薄口径。线归属见口径统一 §4；常规货架 = 每日礼包 + 限时抢购 + 许愿池，对照万圣「货架」线（万圣多一个扭蛋机 ${gt_hw_gacha:,.0f}）；特惠直购（3735 特惠 + 省省卡 + 团购）、双倍券、集卡册是黑五新增，万圣没有。万圣的福箱线 / 大富翁线 / 外显与黑五同名，其余线是各节日自己的玩法。⚠ 万圣 102 服、23 天，黑五 93 服、24 天，收入绝对额只作参考，比较看占比和付费率。")
v2 = view(f"黑五新增的三类付费点（特惠直购 {usd(la['特惠直购']['rev'])}、双倍券 {usd(la['双倍券']['rev'])}、集卡册 {usd(la['集卡册']['rev'])}）合计 {usd(new_rev)}，占节日收入 {pct(new_rev/tot['frev'])}，万圣没有这些；"
          f"跟万圣同构的常规货架反而走低：{usd(la['常规货架']['rev'])}、付费率 {pct(la['常规货架']['u']/tot['payers'])}，万圣货架 {usd(hla['货架']['rev'])}、付费率 {pct(hla['货架']['u']/htot['payers'])}（去掉扭蛋机也有 {usd(hla['货架']['rev']-gt_hw_gacha)}）。福箱线比万圣少 {usd(hla['福箱线']['rev']-la['福箱线']['rev'])}，大富翁线少 {usd(hla['大富翁线']['rev']-la['大富翁线']['rev'])}。",
          svg_bars([(k, la[k]["rev"], C_BF) for k in order], usd))

# ---------------- 常规货架拆解（12-08 用户要求细化）
ham = {r["md"]: r for r in H["mod_all"]}
SHP = [("每日礼包", "黑五每日礼包", "万圣每日礼包"), ("限时抢购", "限时抢购", "限时抢购"), ("许愿池", "许愿池", "许愿池"), ("扭蛋机", None, "万圣扭蛋机")]
def win(G, md):  # 模块所有段的自身窗口：买家合计（段内去重）/ 分母合计不可加 → 只取各段行
    return [r for r in G["mod_window"] if r["md"] == md]
srows2 = []; gap_tot = 0
for nm, b, h in SHP:
    br = ma.get(b) if b else None; hr = ham.get(h) if h else None
    brev = br["rev"] if br else 0; hrev = hr["rev"] if hr else 0; gap_tot += brev - hrev
    bw = "；".join(f'{r["ph"]} {r["f"][5:10]}~{r["l"][5:10]} {r["u"]}/{r["payers"]:,}={pct(r["payrate"])}' for r in sorted(win(B, b), key=lambda r: r["ph"])) if b else "没做"
    hw_ = "；".join(f'{r["ph"]} {r["f"][5:10]}~{r["l"][5:10]} {r["u"]}/{r["payers"]:,}={pct(r["payrate"])}' for r in sorted(win(H, h), key=lambda r: r["ph"])) if h else "—"
    srows2.append([e(nm), usd(brev), br["u"] if br else 0, pct(br["u"] / tot["payers"]) if br else "—", usd(brev / tot["payers"], 2),
                   usd(hrev), hr["u"] if hr else 0, pct(hr["u"] / htot["payers"]) if hr else "—", usd(hrev / htot["payers"], 2),
                   col(f'{"+" if brev >= hrev else "−"}${abs(brev - hrev):,.0f}', brev, hrev, RL) if hrev else "—", bw, hw_])
    put(f"shelf_{nm}_bf", brev); put(f"shelf_{nm}_hw", hrev)
tS = table(["模块", "黑五收入", "买家", "全节付费率", "付费玩家 ARPU", "万圣收入", "买家", "全节付费率", "付费玩家 ARPU", "差额", "黑五 自身窗口 买家/分母=付费率", "万圣 自身窗口 买家/分母=付费率"], srows2,
           f"全节付费率 / ARPU 分母 = 全节全游戏付费人数（黑五 {tot['payers']:,}，万圣 {htot['payers']:,}），全节摊薄口径；自身窗口列分母 = 该段该模块首末成交窗口内全游戏付费人数。许愿池 1002001 是跨节日共用包，只认节日窗口内的单。⚠ 服数、天数不同，收入差额只作参考，比较看自身窗口付费率。")
pp = {}
for G, tag in ((B, "bf"), (H, "hw")):
    for x in G["pack_phase"]: pp[(tag, x["pid"], x["ph"])] = x
DAY = [("S1", [f"8000{50+i}" for i in range(5)], [f"8000{35+i}" for i in range(5)]),
       ("S2", [f"8000{55+i}" for i in range(5)], [f"8000{40+i}" for i in range(5)]),
       ("S3", [f"8000{60+i}" for i in range(5)], [f"8000{45+i}" for i in range(5)])]
drows = []
for ph, bp_, hp_ in DAY:
    bu = [pp[("bf", x, ph)]["u"] for x in bp_]; hu = [pp[("hw", x, ph)]["u"] for x in hp_]
    bwr = mw[("黑五每日礼包", ph)]; hwr = hw[("万圣每日礼包", ph)]
    drows.append([ph, f'{bwr["f"][5:10]}~{bwr["l"][5:10]}', " → ".join(map(str, bu)), col(pct(bu[4] / bu[0]), bu[4] / bu[0], hu[4] / hu[0], 0.05, "pp"), col(pct(bwr["payrate"]), bwr["payrate"], hwr["payrate"], 0.02, "pp"), col(usd(bwr["arpu"], 2), bwr["arpu"], hwr["arpu"], RL),
                  f'{hwr["f"][5:10]}~{hwr["l"][5:10]}', " → ".join(map(str, hu)), pct(hu[4] / hu[0]), pct(hwr["payrate"]), usd(hwr["arpu"], 2)])
    put(f"daily_{ph}_d1_bf", bu[0]); put(f"daily_{ph}_d1_hw", hu[0])
tD = table(["段", "黑五窗口", "黑五 第1→5日买家", "第5日/第1日", "黑五 自身窗口付费率", "付费玩家 ARPU", "万圣窗口", "万圣 第1→5日买家", "第5日/第1日", "万圣 自身窗口付费率", "付费玩家 ARPU"], drows,
           "每日礼包 = 5 日连锁，每日 $4.99（Pack 800050~064 / 万圣 800035~049）。分母 = 该段每日礼包自身窗口（首末成交）内全游戏付费人数。")
QT = [("$4.99", ["211201"], ["211155"]), ("$19.99", ["211202", "211206", "211207"], ["211156", "211160", "211161"]), ("$49.99", ["211203"], ["211157"]), ("$99.99", ["211204", "211205", "211208"], ["211158", "211159", "211162"])]
qrows = []
for tier, bq, hq in QT:
    b_u = sum(pp.get(("bf", x, "S1"), {"u": 0})["u"] for x in bq); b_r = sum(pp.get(("bf", x, "S1"), {"rev": 0})["rev"] for x in bq)
    h_u = sum(pp.get(("hw", x, "S1"), {"u": 0})["u"] for x in hq); h_r = sum(pp.get(("hw", x, "S1"), {"rev": 0})["rev"] for x in hq)
    qrows.append([tier, ", ".join(bq), col(str(b_u), b_u, h_u, 0.3, floor=5), col(usd(b_r), b_r, h_r, 0.3, floor=200), ", ".join(hq), h_u, usd(h_r)])
qb, qh = mw[("限时抢购", "S1")], hw[("限时抢购", "S1")]
tQ = table(["档位", "黑五包号", "黑五买家（按包加总）", "黑五收入", "万圣 A 期包号", "万圣买家", "万圣收入"], qrows,
           f"同形式对比：黑五限时抢购第 1 期（{qb['f'][5:10]}~{qb['l'][5:10]}）整包克隆自万圣 A 期（{qh['f'][5:10]}~{qh['l'][5:10]}）。整期：黑五 {qb['u']} 人 / 分母 {qb['payers']:,} = {pct(qb['payrate'])}，付费玩家 ARPU {usd(qb['arpu'],2)}；"
           f"万圣 {qh['u']} 人 / {qh['payers']:,} = {pct(qh['payrate'])}，ARPU {usd(qh['arpu'],2)}。分母 = 该期自身窗口全游戏付费人数。买家按包加总（一人买多档会重复计）。万圣另有 B 期 {usd(hw[('限时抢购','S3')]['rev'])}；黑五本次只排 1 期。")
q2 = hw[("限时抢购", "S3")]["rev"]; gacha = ham["万圣扭蛋机"]["rev"]
put("shelf_gap", gap_tot)
vS = view(f"常规货架比万圣少 {usd(-gap_tot)}，几乎全是结构差：限时抢购少 {usd(ham['限时抢购']['rev']-ma['限时抢购']['rev'])}（其中万圣 B 期 {usd(q2)}，黑五本次只排 1 期），扭蛋机这次没做（万圣 {usd(gacha)}）；"
          f"每日礼包基本持平（{usd(ma['黑五每日礼包']['rev'])} vs {usd(ham['万圣每日礼包']['rev'])}），但三段自身窗口付费率都比万圣低 2~4 个点——差在第 1 日进来的人少，进来后的 5 日连锁留存反而更好（第5日/第1日 S1 43% vs 38%、S3 51% vs 41%）；许愿池 {usd(ma['许愿池']['rev'])} vs {usd(ham['许愿池']['rev'])}，付费率 {pct(mw[('许愿池','S1')]['payrate'])} vs {pct(hw[('许愿池','S1')]['payrate'])}。"
          f"同形式的抢购第 1 期也偏弱：付费率 {pct(qb['payrate'])} vs {pct(qh['payrate'])}，掉在 $4.99 入门档和 $99.99 顶档。",
          svg_bars([(f"{nm}·万圣", ham[h]["rev"], C_HW) for nm, b, h in SHP] + [(f"{nm}·黑五", ma[b]["rev"] if b else 0, C_BF) for nm, b, h in SHP], usd))
rt = {r["rb"]: r for r in B["r_total"] if r["rb"]}; hrt = {r["rb"]: r for r in H["r_total"] if r["rb"]}
rrows = [[k, f'{rt[k]["payers"]:,}', usd(rt[k]["frev"]), rt[k]["fbuyers"],
          col(pct(rt[k]["fbuyers"] / rt[k]["payers"]), rt[k]["fbuyers"] / rt[k]["payers"], hrt[k]["fbuyers"] / hrt[k]["payers"], 0.05, "pp"),
          col(usd(rt[k]["frev"] / rt[k]["payers"], 2), rt[k]["frev"] / rt[k]["payers"], hrt[k]["frev"] / hrt[k]["payers"], RL),
          usd(rt[k]["frev"] / rt[k]["fbuyers"]) if rt[k]["fbuyers"] else "—",
          f'{pct(hrt[k]["fbuyers"]/hrt[k]["payers"])} / {usd(hrt[k]["frev"]/hrt[k]["payers"],2)}'] for k in ("超R", "大R", "中R", "小R", "非R")]
t3 = table(["R 级", "付费人数（分母）", "节日收入", "节日买家", "节日付费率", "节日付费玩家 ARPU", "ARPPU", "万圣 节日付费率 / ARPU"], rrows,
           "R 级 = 11-12 快照（超R ≥$1000 / 大R $200-999 / 中R $50-199 / 小R $1-49），快照里没有的人按累充兜底；全节窗口、93 服。分母 = 该 R 级全节全游戏付费人数，全节摊薄口径（万圣同口径，102 服）。⚠ 两节日服段和天数不同，只比率。")
v3 = view(f"各 R 级的节日付费率都比万圣高，小R 最明显：{pct(hrt['小R']['fbuyers']/hrt['小R']['payers'])} → {pct(rt['小R']['fbuyers']/rt['小R']['payers'])}；"
          f"超R 节日付费玩家 ARPU {usd(hrt['超R']['frev']/hrt['超R']['payers'])} → {usd(rt['超R']['frev']/rt['超R']['payers'])}。",
          svg_bars([(f"{k}·万圣", hrt[k]["fbuyers"] / hrt[k]["payers"], C_HW) for k in ("超R", "大R", "中R", "小R")] +
                   [(f"{k}·黑五", rt[k]["fbuyers"] / rt[k]["payers"], C_BF) for k in ("超R", "大R", "中R", "小R")], lambda v: pct(v)))
ca, hca = B["conc_all"][0], H["conc_all"][0]
t4 = table(["节日", "节日买家", "节日收入", "Top20 收入", "Top20 占比", "Top20 门槛", "节日花费 <$50 人数", "中位数"],
           [["黑五", ca["users"], usd(ca["rev"]), usd(ca["top20"]), pct(ca["top20"] / ca["rev"]), usd(ca["top20_line"]), ca["n_lt50"], usd(ca["med"], 1)],
            ["万圣", hca["users"], usd(hca["rev"]), usd(hca["top20"]), pct(hca["top20"] / hca["rev"]), usd(hca["top20_line"]), hca["n_lt50"], usd(hca["med"], 1)]],
           "按玩家全节节日包花费排序；全节窗口，黑五 93 服 / 万圣 102 服（分母 = 节日买家人数）。⚠ 服数不同，买家人数绝对值只作参考，比较看占比和中位数。")
big1 = (f"黑五的增量主要来自<b>新增付费点</b>（特惠直购 / 双倍券 / 集卡册合计 {usd(new_rev)}，万圣没有；双倍券里有替代原包的部分，单独回归测净增 $9.2k~10.0k，截至 11-29），常规货架反而比万圣低；节日买家 {tot['fbuyers']:,} 人（万圣 {htot['fbuyers']:,}），节日付费率 {pct(tot['fbuyers']/tot['payers'])}（万圣 {pct(htot['fbuyers']/htot['payers'])}），"
        f"但中位数花费从 {usd(hca['med'],1)} 降到 {usd(ca['med'],1)}；Top20 占比 {pct(ca['top20']/ca['rev'])}（万圣 {pct(hca['top20']/hca['rev'])}）。见 <a href='#shelf'>中小模块</a>。")
S1 = chap("line", "二、收入结构：线 / R 级 / 集中度", "窗口：全节 11-13 08:00 → 12-07 08:00；服段：93 服清单；对照万圣全节 10-16 → 11-07（102 服）。", big1, v2 + t2 + vS + tS + tD + tQ + v3 + t3 + t4)

# ================================================================ 2 大富翁
mono = {r["ph"]: r for r in B["mono_phase"]}; hmono = {r["ph"]: r for r in H["mono_phase"]}
bp = ["P1艾琳娜", "P2克里斯塔尔", "P3爱莉希雅", "P4星璃"]; hp = ["P1夜玫瑰", "P2哈妮", "P3露娜", "P4阿迪娜"]
mrows = []
for i in range(4):
    b, h = mono[bp[i]], hmono[hp[i]]
    for nm, r, o in (("黑五 " + bp[i], b, h), ("万圣 " + hp[i], h, None)):
        cc = (lambda t, x, y, th, k="rel": col(t, x, y, th, k)) if o else (lambda t, x, y, th, k="rel": t)
        mrows.append([nm, f'{r["f"][5:]}~{r["l"][5:]}', usd(r["rev"]), r["u"], f'{r["payers"]:,}', cc(pct(r["payrate"]), r["payrate"], o and o["payrate"], PP, "pp"),
                      cc(usd(r["arpu"], 2), r["arpu"], o and o["arpu"], RL), cc(usd(r["arppu"]), r["arppu"], o and o["arppu"], RL)])
    put(f"mono_{bp[i]}_arpu", round(b["arpu"], 2))
t5 = table(["期", "窗口（首末成交）", "大富翁线收入", "买家", "分母（同窗全游戏付费人数）", "付费率", "付费玩家 ARPU", "ARPPU"], mrows,
           "大富翁线 = 巡航通行证 + 成就礼包 + 抽奖券 + 罗盘连锁 + 存钱罐。黑五 4 期按通行证包号首末成交切（P1 130116-17 … P4 130122-23），万圣同法（万圣 gt.json mono_phase）。"
           "分母 = 该期窗口内该服段全游戏付费人数（黑五 93 服清单 / 万圣 102 服清单）。⚠ 两节日每期天数不同（黑五 5/4/5/7 天，万圣 5/5/4/5 天），只比比率。")
bsum = la["大富翁线"]["rev"]; hsum = hla["大富翁线"]["rev"]  # = 4 期之和（各期取整后加总差 ±$1，统一用线总额）
bavg_pr = sum(mono[p]["payrate"] for p in bp) / 4; havg_pr = sum(hmono[p]["payrate"] for p in hp) / 4
bavg_ar = sum(mono[p]["arpu"] for p in bp) / 4; havg_ar = sum(hmono[p]["arpu"] for p in hp) / 4
put("mono_avg_payrate", round(bavg_pr, 4)); put("mono_avg_arpu", round(bavg_ar, 2))
v5 = view(f"黑五大富翁每期付费玩家 ARPU 都低于万圣同序期：4 期平均 {usd(bavg_ar,2)} vs {usd(havg_ar,2)}（{sg(bavg_ar/havg_ar-1)}），付费率平均 {pct(bavg_pr)} vs {pct(havg_pr)}。"
          f"P4 星璃开了 7 天，单期收入也只有 {usd(mono['P4星璃']['rev'])}。",
          svg_bars([(f"万圣 {hp[i]}", hmono[hp[i]]["arpu"], C_HW) for i in range(4)] + [(f"黑五 {bp[i]}", mono[bp[i]]["arpu"], C_BF) for i in range(4)], lambda v: usd(v, 2)))
subs = ["巡航通行证", "航海之路·成就礼包", "航海之路·存钱罐", "航海之路·罗盘连锁", "航海之路·抽奖券"]
srows = []
for md in subs:
    for s in ("S1", "S2", "S3"):
        b, h = mw.get((md, s)), hw.get((md, s))
        if b:
            srows.append([e(md), s, f'{b["f"][5:]}~{b["l"][5:]}', usd(b["rev"]), b["u"], f'{b["payers"]:,}', col(pct(b["payrate"]), b["payrate"], h and h["payrate"], PP, "pp"), col(usd(b["arpu"], 2), b["arpu"], h and h["arpu"], RL, floor=0.5), usd(b["arppu"]),
                          f'{pct(h["payrate"])} / {usd(h["arpu"],2)}' if h else "—"])
t6 = table(["子模块", "段", "自身窗口", "收入", "买家", "分母", "付费率", "付费玩家 ARPU", "ARPPU", "万圣同段 付费率 / ARPU"], srows,
           DEN_NOTE + " 万圣同段 = 万圣 S1/S2/S3（10-16~10-26 / 10-26~10-31 / 10-31~11-07），⚠ 段长和期次对不齐，只作参考。")
v6 = view(f"拖累主要在通行证和成就礼包：S1 巡航通行证付费率 {pct(mw[('巡航通行证','S1')]['payrate'])}（万圣 {pct(hw[('巡航通行证','S1')]['payrate'])}），"
          f"成就礼包 {pct(mw[('航海之路·成就礼包','S1')]['payrate'])}（万圣 {pct(hw[('航海之路·成就礼包','S1')]['payrate'])}），之后两段继续走低；存钱罐三段都略高于万圣，罗盘连锁基本持平。",
          svg_bars([("通行证·万圣S1", hw[("巡航通行证", "S1")]["payrate"], C_HW), ("通行证·黑五S1", mw[("巡航通行证", "S1")]["payrate"], C_BF),
                    ("成就·万圣S1", hw[("航海之路·成就礼包", "S1")]["payrate"], C_HW), ("成就·黑五S1", mw[("航海之路·成就礼包", "S1")]["payrate"], C_BF),
                    ("成就·万圣S3", hw[("航海之路·成就礼包", "S3")]["payrate"], C_HW), ("成就·黑五S3", mw[("航海之路·成就礼包", "S3")]["payrate"], C_BF)], pct))
big2 = (f"<b>大富翁没达到万圣水平</b>：全程 4 期收入 {usd(bsum)}（万圣 {usd(hsum)}），每期付费玩家 ARPU 平均 {sg(bavg_ar/havg_ar-1)}。原因有两个："
        f"① P1（11-16~11-21）整期和福箱 W1 同期；② 通行证和成就礼包的付费率每段都低于万圣，黑五同期新增的货架 SKU 可能分走了预算（未验证）。见 <a href='#design'>设计对账</a>。")
S2 = chap("mono", "四、大富翁 P1~P4 + 巡航通行证", "窗口：P1 11-16~11-21 / P2 11-21~11-25 / P3 11-25~11-30 / P4 11-30~12-07（按通行证包号首末成交）；服段：93 服清单；对照：万圣 4 期（102 服）。",
          big2, v5 + t5 + v6 + t6)

# ================================================================ 3 3735
sp = {r["per"]: r for r in B["sp3735"]["period"]}
prow = [[k, f'{sp[k]["f"][5:]}~{sp[k]["l"][5:]}', usd(sp[k]["rev"]), sp[k]["u"], f'{sp[k]["payers"]:,}', pct(sp[k]["payrate"]), usd(sp[k]["arpu"], 2),
         usd(sp[k]["arppu"]), sp[k]["rep"]] for k in ("海妖期", "英雄期", "船只期")]
for k in sp: put(f"sp_{k}_rev", sp[k]["rev"])
t7 = table(["期", "实际窗口（首末成交）", "收入", "买家", "分母（同窗全游戏付费人数）", "付费率", "付费玩家 ARPU", "ARPPU", "复购人数"], prow,
           "3735 黑五特惠：106150 海妖期 3735001-003 / 106151 英雄期 004-006 / 106152 船只期 007-009，每期 $19.99 / $49.99 / $99.99 三档。分母 = 该期窗口内 93 服全游戏付费人数。复购 = 同期买过 ≥2 单的人。")
tier = B["sp3735"]["tier"]
v7 = view(f"英雄期最好卖（付费率 {pct(sp['英雄期']['payrate'])}，ARPU {usd(sp['英雄期']['arpu'],2)}），船只期次之；海妖期只有 {sp['海妖期']['u']} 人买、{usd(sp['海妖期']['rev'])}，付费率 {pct(sp['海妖期']['payrate'])}。"
          f"英雄期 $99.99 档有 {tier[5]['u']} 人买，是三期里唯一顶档买家接近中档的。",
          svg_bars([(f"{['海妖期','英雄期','船只期'][(int(t['pid'][-1])-1)//3]}·${t['price']}", t["rev"], C_BF) for t in tier], usd))
big3 = (f"3735 三期合计 {usd(sum(r['rev'] for r in sp.values()))}；<b>英雄期 > 船只期 ≫ 海妖期</b>。实际窗口："
        f"海妖期 {sp['海妖期']['f'][5:10]}~{sp['海妖期']['l'][5:10]}；英雄期 {sp['英雄期']['f'][5:10]}~{sp['英雄期']['l'][5:10]}；船只期 {sp['船只期']['f'][5:10]}~{sp['船只期']['l'][5:10]}。"
        f"海妖期正好跟钓鱼、挖孔同周，买的人很少。见 <a href='#design'>设计对账</a>。")
S3 = chap("sp", "五、3735 黑五特惠（三期三档）", "窗口：各期按包号首末成交（见表）；服段：93 服清单；无往期同形式对照（新模块）。", big3, v7 + t7)

# ================================================================ 4 私密皮
cum = {"黑五 100657 艾琳娜（$800，全程）": 90, "万圣 100661 夜玫瑰（$600，S1）": 38, "万圣 100660 阿迪娜（$600，S2~S3）": 31}
put("private_skin_bf", 90); put("private_skin_hw", 69)
v8 = view("黑五拿到私密皮的人数 90，万圣两期合计 69：门槛从 $600 提到 $800、两款减到一款，拿皮人数反而多了 30%。",
          svg_bars([(k.split("（")[0], v, C_BF if k.startswith("黑五") else C_HW) for k, v in cum.items()], lambda v: f"{v:.0f} 人"))
t8 = table(["累充", "门槛", "领到私密皮人数", "服段", "窗口"],
           [["黑五挚礼 100657", "$800", 90, "93 服清单", "11-13~12-07"], ["万圣挚礼 100661", "$600", 38, "万圣 102 服", "10-16~10-27"],
            ["万圣挚礼 100660", "$600", 31, "万圣 102 服", "10-27~11-07"]],
           "⚠ 黑五 93 服 24 天，万圣 102 服 11+11 天，人数绝对值只作参考。来源 ods_user_activity_result（activityCfgID，reward = 私密皮）。数仓只记了私密皮这一档的领取，$20 表情档没有记录。分母不适用（这里报人数，不报付费率）。")

LC = B["leichong"]; LD = LC["dist"]
def _bn(k, lo, hi=None):
    return sum(r["n"] for r in LD[k]["bins"] if r["b"] >= lo and (hi is None or r["b"] < hi))
BANDS = [("$0~199（含白名单外付费）", 0, 200), ("$200~399", 200, 400), ("$400~599", 400, 600), ("$600~699", 600, 700), ("$700~799", 700, 800), ("$800~999", 800, 1000), ("$1000~1499", 1000, 1500), ("$1500+", 1500, None)]
KS = [("黑五_100657", "黑五 100657（$800，24 天）"), ("万圣_全节", "万圣全节同口径（22 天，参照）"), ("万圣_100661", "万圣 100661（$600，11 天）"), ("万圣_100660", "万圣 100660（$600，11 天）")]
lc_rows = []
for nm, lo, hi in BANDS:
    b, h = _bn("黑五_100657", lo, hi), _bn("万圣_全节", lo, hi)
    lc_rows.append([("<b>" + nm + "</b>") if lo in (700, 800) else nm] + [_bn(k, lo, hi) for k, _ in KS] + [f"{b/h:.2f}" if h else "—"])
bf800 = _bn("黑五_100657", 800); put("lc_bf_ge800", bf800)
b78, b89, b67 = _bn("黑五_100657", 700, 800), _bn("黑五_100657", 800, 1000), _bn("黑五_100657", 600, 800)
h78, h89, h67 = _bn("万圣_全节", 700, 800), _bn("万圣_全节", 800, 1000), _bn("万圣_全节", 600, 800)
b10, h10 = _bn("黑五_100657", 1000), _bn("万圣_全节", 1000)
lift10 = b10 / h10; push = b89 - h89 * lift10
put("lc_bf_700_800", b78); put("lc_bf_800_1000", b89); put("lc_bf_600_700", _bn("黑五_100657", 600, 700)); put("lc_push_est", round(push))
tLC = table(["白名单累充（窗口内按人）"] + [n for _, n in KS] + ["黑五 ÷ 万圣全节"], lc_rows,
            "累充额 = ActvOnline 第 49 列白名单包（黑五 325 个 / 万圣 286 个，leichong_whitelist.json，取 origin/dev_festival）的 sum(pay_price)，窗口内按人加总；人数 = 在该档的玩家数。"
            f"校验：黑五累充 ≥ $800 的有 {bf800} 人，和领到私密皮的 90 人一致，口径对得上。万圣两期按 08:00 切窗，≥ $600 的 {_bn('万圣_100661',600)} / {_bn('万圣_100660',600)} 人，比实际领皮 38 / 31 略多（iGame 实际起止时间差几小时，未核）。"
            "「万圣全节同口径」= 把万圣 10-16~11-07 当成一个 22 天累充算，天数和黑五接近，用来看分布形状；不是万圣真实的累充。黑五 93 服 / 万圣 102 服，⚠ 只看形状和比值。来源 compute_leichong.py。")
v_lc = view(f"<b>$800 门槛把门槛下面的人推上去了</b>：黑五 $700~799 一个人都没有（万圣全节同口径 {h78} 人），$800~999 有 {b89} 人（万圣 {h89} 人，{b89/h89:.1f} 倍）；"
            f"同期 $1000 以上只多了 {(lift10-1)*100:.0f}%（{b10} vs {h10}）。按 $1000 以上的涨幅外推，$800~999 应有约 {h89*lift10:.0f} 人，多出来约 {push:.0f} 人可以看成被门槛推上来的（推断，未验证）。"
            f"代价是 $600~699 停了 {_bn('黑五_100657', 600, 700)} 人：按万圣 $600 门槛这些人能拿皮，这次没拿到。"
            f"⚠ 万圣单期（$600 门槛）$700~799 也只有 {_bn('万圣_100661',700,800)} / {_bn('万圣_100660',700,800)} 人，说明这一档空档一部分是礼包价位（$99.99 一跳）造成的，不全是门槛；15 人这个数按上限看。",
            svg_bars([(f"黑五 {nm}", _bn("黑五_100657", lo, hi), C_BF) for nm, lo, hi in BANDS[3:6]] + [(f"万圣全节 {nm}", _bn("万圣_全节", lo, hi), C_HW) for nm, lo, hi in BANDS[3:6]], lambda v: f"{v:.0f} 人"))
big4 = "<b>「累充只留一款私密皮、门槛 $800」这个设计达到了目的</b>：90 人拿到，比万圣两款 $600 合计多 21 人。" + f"按累充进度看，$800 门槛看起来把人往上推了：$700~799 空档、$800~999 堆了 {b89} 人，估计多推上来约 {push:.0f} 人（未验证）；代价是 $600~699 停了 {_bn('黑五_100657', 600, 700)} 人没拿到皮。"
S4 = chap("private", "七、节日总累充 · 私密皮", "窗口：黑五全程 11-13 → 12-07；服段：93 服清单；对照：万圣 100661 / 100660（102 服）。", big4, v8 + t8 + v_lc + tLC)

# ================================================================ 5 中小模块
pairs = [("黑五每日礼包", "万圣每日礼包"), ("黑五预购", "万圣预购"), ("许愿池", "许愿池"), ("限时抢购", "限时抢购"),
         ("黑天鹅典藏(克里斯塔尔)", "万圣魔女典藏(哈妮)"), ("秋林宁芙典藏(爱莉希雅)", "亡灵花祭典藏(露娜)"), ("黑五之约", "万圣之约"),
         ("黑五省省卡", None), ("黑金至尊直购", None), ("黑五团购", None), ("港湾之夜·宴席", None)]
crow = []
for b, h in pairs:
    for s in ("S1", "S2", "S3"):
        r = mw.get((b, s))
        if not r: continue
        hr = hw.get((h, s)) if h else None
        row = mrow("拜访礼包(黑五之约)" if b == "黑五之约" else b, r)[:8]
        if hr: row[5] = col(row[5], r["payrate"], hr["payrate"], PP, "pp"); row[6] = col(row[6], r["arpu"], hr["arpu"], RL, floor=0.5)
        crow.append(row + [f'{e(h)} {pct(hr["payrate"])} / {usd(hr["arpu"],2)}' if hr else ("新模块，无对照" if not h else "万圣该段没开")])
t9 = table(MHEAD[:8] + ["万圣同类同段 付费率 / ARPU"], crow, DEN_NOTE + " 万圣同类同段取万圣 gt.json mod_window；⚠ 两节日段长不同，只作参考。")
sh = [("黑五每日礼包", ma["黑五每日礼包"]["rev"]), ("黑五省省卡", ma["黑五省省卡"]["rev"]), ("黑五预购", ma["黑五预购"]["rev"]), ("秋林宁芙典藏", ma["秋林宁芙典藏(爱莉希雅)"]["rev"]),
      ("黑天鹅典藏", ma["黑天鹅典藏(克里斯塔尔)"]["rev"]), ("黑金至尊直购", ma["黑金至尊直购"]["rev"]), ("许愿池", ma["许愿池"]["rev"]), ("拜访礼包(黑五之约)", ma["黑五之约"]["rev"]),
      ("限时抢购", ma["限时抢购"]["rev"]), ("港湾之夜·宴席", ma["港湾之夜·宴席"]["rev"]), ("黑五团购", ma["黑五团购"]["rev"])]
v9 = view(f"中小模块里每日礼包最大（{usd(ma['黑五每日礼包']['rev'])}），各段付费率略低于万圣；省省卡 5 天 {usd(ma['黑五省省卡']['rev'])}，付费率 {pct(mw[('黑五省省卡','S1')]['payrate'])}；"
          f"预购 {usd(ma['黑五预购']['rev'])}（{ma['黑五预购']['u']} 人，万圣 {hm['万圣预购']['u']} 人 {usd(hm['万圣预购']['rev'])}）；两个返场典藏合计 {usd(sum(r['rev'] for (m_, s_), r in mw.items() if m_ in ('黑天鹅典藏(克里斯塔尔)', '秋林宁芙典藏(爱莉希雅)')))}（万圣哈妮 + 露娜 {usd(hm['万圣魔女典藏(哈妮)']['rev']+hm['亡灵花祭典藏(露娜)']['rev'])}）。",
          svg_bars([(k, v, C_BF) for k, v in sh], usd))
big5 = (f"中小模块整体跟万圣持平或略低，值得注意的有三点：① 限时抢购（本次 1 期） {ma['限时抢购']['u']} 人 {usd(ma['限时抢购']['rev'])}，比万圣 S1 的 {hw[('限时抢购','S1')]['u']} 人 {usd(hw[('限时抢购','S1')]['rev'])} 少；"
        f"② 许愿池付费率 {pct(mw[('许愿池','S1')]['payrate'])}（万圣 {pct(hw[('许愿池','S1')]['payrate'])}）；③ 新加的黑五团购只开了 12-06 一天（{ma['黑五团购']['u']} 人 {usd(ma['黑五团购']['rev'])}），"
        f"港湾之夜宴席 {usd(ma['港湾之夜·宴席']['rev'])}。见 <a href='#design'>设计对账</a>。")
vi = B["visit"]; hv = hw[("万圣之约", "S1")]
put("visit_rev", vi["rev"]); put("visit_u", vi["u"])
tV = table(["节日", "活动 / 包", "实际窗口（首末成交）", "收入", "买家", "成交服数", "分母（同窗全游戏付费人数）", "付费率", "付费玩家 ARPU", "逐日买家"],
           [["黑五", "105609 黑五之约 / 211173 $99.99（门头 黑金名品大厦）", f'{vi["f"][5:16]} ~ {vi["l"][5:16]}', usd(vi["rev"]), vi["u"], vi["sv"], f'{vi["payers"]:,}',
             col(pct(vi["payrate"], 2), vi["payrate"], hv["payrate"], 0.003, "pp"), col(usd(vi["arpu"], 2), vi["arpu"], hv["arpu"], RL),
             " ".join(f'{x["d"][5:]}:{x["u"]}' for x in vi["daily"])],
            ["万圣", "105608 万圣之约 / 211172 $99.99（门头 南瓜糖果屋）", f'{hv["f"][5:16]} ~ {hv["l"][5:16]}', usd(hv["rev"]), hv["u"], "—", f'{hv["payers"]:,}', pct(hv["payrate"], 2), usd(hv["arpu"], 2), "—"]],
           "拜访礼包 = 买了换主城门头外显，单档 $99.99，每人限 1。分母 = 该包整个售卖窗口（首末成交）内 93 服（万圣 102 服）全游戏付费人数。"
           f"计划：{e(vi['plan'])}；实际从 11-27 卖到 12-06，比 11-05 定的 12-03 多卖 3 天。来源 compute_visit.py。")
vV = view(f"拜访礼包（黑五之约）卖了 {vi['u']} 个、{usd(vi['rev'])}，付费率 {pct(vi['payrate'],2)}，和万圣南瓜糖果屋（{hv['u']} 个，{pct(hv['payrate'],2)}）基本持平；"
          f"每天 1~4 个，没有开场冲高，属于稳定的小额外显位。门头展示 TimeCycle 1519 当初没跟着顺延（提单总表记的风险），从逐日成交看没出现断档（未验证展示端）。",
          svg_bars([(x["d"][5:], x["u"], C_BF) for x in vi["daily"]], lambda v: f"{v:.0f} 个"))
S5 = chap("shelf", "八、中小模块：每日礼包 / 预购 / 省省卡 / 限时抢购 / 许愿池 / 返场典藏 / 拜访礼包 / 团购 / 宴席", "窗口：各模块自身首末成交（见表）；服段：93 服清单；对照：万圣同类同段（102 服）。", big5, v9 + t9 + vV + tV)

# ================================================================ 6 已回归模块
done = [("黑五福箱·连锁 + 钥匙锚点 + 通行证", "福箱线", "X3_黑五第一轮福箱_互动触达与榜收入_20261123 / X3_黑五福箱_砍本服榜对比万圣_20261202"),
        ("钓鱼大师", "钓鱼线", "X3_黑五_钓鱼整期回归_20261130（D1~D5）"), ("星璃老虎机", "老虎机线", "X3_老虎机付费诊断_20261201（整期FINAL）"),
        ("挖孔·深渊探宝", "挖孔线", "X3_黑五_挖孔W2回归_20261130"), ("双倍券礼包", "双倍券礼包", "X3_黑五_双倍券回归_20261130（截至 11-29）"),
        ("黑金鉴藏册", "黑金鉴藏册", "X3_黑五_集卡册回归_20261118")]
drow = []
for nm, mds, src in done:
    r = la[mds] if mds in la else ma[mds]; rev, u = r["rev"], r["u"]  # 线 = 线内去重买家（同第二章）；单模块 = 全节去重买家
    drow.append([e(nm), usd(rev), u, pct(u / tot["payers"]), usd(rev / tot["payers"], 2), e(src)])
t10 = table(["模块", "全节收入", "全节去重买家", "付费率", "付费玩家 ARPU", "已有报告（KB/产出-数据分析/）"], drow,
            f"全节窗口 11-13~12-07、93 服；买家 = 全节去重人数（福箱 / 钓鱼 / 老虎机 / 挖孔取整条线去重，与第二章线表同数）；分母 = 全节全游戏付费人数 {tot['payers']:,}（汇总表口径，见口径统一 §3）。⚠ 这是全节摊薄口径，比模块自身窗口的付费率低，自身窗口数看原报告。这些模块的深度分析看原报告，本次不重算；钓鱼 / 双倍券 / OAP 的整期补跑不在本次范围；老虎机整期见第六章。")
v10 = view(f"已回归模块里收入最大的是福箱线（{usd(la['福箱线']['rev'])}），其次钓鱼（{usd(la['钓鱼线']['rev'])}），老虎机线 {usd(la['老虎机线']['rev'])}，挖孔线 {usd(la['挖孔线']['rev'])}。",
           svg_bars([(r[0], float(r[1].replace('$', '').replace(',', '')), C_BF) for r in drow], usd))
S6 = chap("done", "九、已单独回归的模块（只列收入，链到原报告）", "窗口：全节 11-13 → 12-07；服段：93 服清单。", "这些模块之前已经单独回归过，这里只把全节收入放进总盘，方便对照；付费率是全节摊薄口径，深度分析见各原报告。见 <a href='#line'>收入结构</a>。", v10 + t10)

# ================================================================ 7 设计对账
des = [
       ["3735 数值「黑五买 ≥2 倍」", "黑五当周买量 ≥ 平日 2 倍", f"海妖期付费率 {pct(sp['海妖期']['payrate'])}；英雄期 {pct(sp['英雄期']['payrate'])}", "预期没写具体收入目标，无法算 gap（待补）", "待补"],
       ["节日累充只留 1 款私密皮", "门槛 $800，1 款（用户 11-03 / 11-11 定）", "90 人领到（万圣两款 $600 共 69 人）", f"达到目的；$700~799 空档、$800~999 堆积，约 {push:.0f} 人被推过门槛（未验证）", "正常"],
       ["预购不加 $199.99 档", "只卖 $99.99（用户 10-26 定）", f"{ma['黑五预购']['u']} 人 {usd(ma['黑五预购']['rev'])}（万圣 {hm['万圣预购']['u']} 人）", "买家数比万圣多", "正常"],
       ["黑五团购 150501", "服务器累充团购，最后 24h 开放购买", "只在 12-06 08:12 之后有成交，66 人 $854", "符合「最后 24h 开放购买」的设计；收入小", "正常"],
       ["拜访礼包 105609（黑金名品大厦门头）", "11-27~12-03（用户 11-05 定），$99.99 单档", f"{vi['f'][5:10]}~{vi['l'][5:10]} 在售，{vi['u']} 人 {usd(vi['rev'])}，付费率 {pct(vi['payrate'],2)}（万圣 {pct(hv['payrate'],2)}）", "多卖 3 天；量与万圣持平", "正常"],
       ["港湾之夜（感恩节首届）", "5 天上菜 + 2 天开席", "宴席包 11-23~11-30，65 人 $1,199", "算不算节日收入待定", "待补"]]
COL = {"正常": "#2e7d32", "关注": "#e08a00", "异常": "#c62828", "待补": "#666"}
t11 = table(["设计动作", "设计 / 预期", "实际", "对账", "判定"], [[e(a), e(b), e(c), e(d), f'<b style="color:{COL[s]}">{s}</b>'] for a, b, c, d, s in des],
            "设计来源：KB/产出-数值设计/X3_11月黑五节日/_决策记录_按模块.md、黑五排期总览/gen_blackfriday_schedule.py；实际来自本案 gt.json。窗口 / 服段同各章（分母同各章表注）。⚠ 私密皮、预购与万圣按人数绝对值对比，两节日服数（93 vs 102）和窗口不同，只作参考。")
S7 = chap("design", "十、设计回溯：设计 vs 实际", "窗口：全节 11-13 → 12-07；服段：93 服清单。",
          "<b>数值层面达到目的的是私密皮单款 $800 和预购</b>；3735 没写收入目标、港湾之夜口径待定。见 <a href='#next'>下期建议</a>。", t11)

# ================================================================ 8 待补 + 建议 + 附录
todo = ["港湾之夜宴席算不算节日收入（当前计入，$1,199，单列「公会玩法」线）。",
        "3735、大富翁、省省卡、团购的收入预期（设计案里没写具体目标，算不了 gap）。",
        "OAP 网页金砖不在节日口径里；钓鱼 / 双倍券 / 老虎机 / OAP 的整期补跑按原交接另做。"]
sugg = [["P0", "大富翁通行证、成就礼包付费率连续三段低于万圣：下期先查跟福箱 / 新增付费点（3735、双倍券、鉴藏册）的重叠，再考虑提价值。"],
        ["P1", "3735 海妖期别跟钓鱼、挖孔排在同一周；英雄期效果最好，可作为下期特惠的主推期。"],
        ["P1", f"私密皮单款 $800 有一定拉动作用（门槛下 $700~799 空档、$800~999 堆积），12-08 用户定：保留这个设计；要不要再提到 $1000，先看 $800~999 这 {b89} 人里有多少是刚好卡线充上来的。"],
        ["P2", "团购只开 24 小时、收入小，评估是否值得占一个排期位。"]]
S8 = (f'<section id="todo"><h2>十一、待人工补充</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in todo)}</ul></section>'
      f'<section id="next"><h2>十二、下期建议</h2>{table(["优先级", "建议"], [[a, e(b)] for a, b in sugg], "依据见各章数据。")}</section>'
      f'<section id="appendix"><h2>附录 · 口径</h2><p>完整口径见同目录 <code>口径统一.md</code>。'
      f'收入 = sum(pay_price)，pay_status=1 且 actual_charge&gt;0；节日包 {B["meta"]["n_packs"]} 个（配置 dev_festival@{B["meta"]["cfg_ref"]}），剔掉 {len(B["dropped_nonfest_packs"])} 个白名单里的非节日包，'
      f'参与口径活动 ID 63 个，其中 101051（限时抢购第 2 期）排期调整取消、零参与，101410 是万圣签到 W1、误圈进清单，零参与属正常；开放扫描窗口内在售 {B["open_scan_total_skus"]:,} 个 SKU 后补圈黑五团购、港湾之夜宴席。'
      f'来源：① 万圣 / 周年整体回归 gt.json、黑五日报 BF_OVERRIDE；② x3-project dev_festival@{B["meta"]["cfg_ref"]} ActvOnline / Pack；③ 本目录 compute*.py，跑数 2026-12-08。</p></section>')

CSS = """body{font-family:-apple-system,'Microsoft YaHei',sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#222;line-height:1.6}
h1{font-size:24px}h2{font-size:19px;border-left:5px solid #d4462f;padding-left:8px;margin-top:36px}
.scope{color:#666;font-size:13px}.bigcon{background:#fff6d6;border:1px solid #e8c95a;padding:10px 14px;border-radius:6px;margin:10px 0}
.vc{background:#eaf3ff;border-left:4px solid #3b7dd8;padding:6px 10px;margin:14px 0 6px;font-size:14px}
table{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0}th,td{border:1px solid #ddd;padding:4px 6px;text-align:right}
th{background:#f4f4f4;text-align:center}td:first-child{text-align:left}.note{font-size:12px;color:#666;margin-top:2px}
.kpis{display:flex;gap:10px;flex-wrap:wrap}.kpi{flex:1;min-width:200px;border:1px solid #eee;border-radius:8px;padding:10px;background:#fafafa}
.kpi b{display:block;font-size:22px;color:#d4462f}.kpi span{font-size:12px;color:#555}nav a{margin-right:10px;font-size:13px}"""
# ================================================================ 新老模块全表 + 复用模块历次收入（12-08 用户要求）
AN = json.load(open(os.path.join(D, "..", "X3_周年庆_整体回归_20261008", "gt.json"), encoding="utf-8"))
anm = {r["md"]: r for r in AN["mod_all"]}
ANP = [p for p in AN["phase"] if p["ph"] is None][0]["payers"]
FEST = [("周年", anm, ANP, "31 天 / 96 服"), ("万圣", ham, htot["payers"], "22 天 / 102 服"), ("黑五", ma, tot["payers"], "24 天 / 93 服")]
# 类型来源：KB/产出-数值设计/X3_11月黑五节日/11月纯新内容清单_20261118.md（只算 X3 第一次有的玩法 / 系统）；对照名按各期 gt.json mod_all
REG = [  # (黑五模块, 类型, 周年同模块, 万圣同模块, 说明)
    ("黑五福箱·连锁", "老·改版", "开箱豪礼连锁", "万圣福箱·连锁", "去本服榜、改 4000 次保底"),
    ("黑五福箱·钥匙锚点", "老", "钥匙锚点", "万圣福箱·钥匙锚点", ""),
    ("福箱通行证", "老", "福箱通行证", "福箱通行证", ""),
    ("巡航通行证", "老", "巡游通行证", "巡航通行证", "大富翁"),
    ("航海之路·成就礼包", "老", "大富翁成就礼包", "航海之路·成就礼包", "大富翁"),
    ("航海之路·存钱罐", "老", "存钱罐", "航海之路·存钱罐", "大富翁"),
    ("航海之路·罗盘连锁", "老", "大富翁罗盘连锁", "航海之路·罗盘连锁", "大富翁"),
    ("航海之路·抽奖券", "老", "航海抽奖券", "航海之路·抽奖券", "大富翁"),
    ("黑五每日礼包", "老", "每日礼包", "万圣每日礼包", ""),
    ("限时抢购", "老", "限时抢购", "限时抢购", "黑五只开 1 期"),
    ("许愿池", "老", "许愿池", "许愿池", ""),
    ("黑五之约", "老", "拜访礼包", "万圣之约", "拜访礼包"),
    ("黑五预购", "老", None, "万圣预购", ""),
    ("黑天鹅典藏(克里斯塔尔)", "老", None, "万圣魔女典藏(哈妮)", "返场典藏 1"),
    ("秋林宁芙典藏(爱莉希雅)", "老", None, "亡灵花祭典藏(露娜)", "返场典藏 2"),
    ("深渊探宝(挖孔)", "老·改版", "挖孔寻宝", None, "新榜单模式 + 累充式橱窗"),
    ("深渊探宝通行证", "老线新件", None, None, "挖孔第一次带通行证"),
    ("黑金至尊直购", "外显直购", None, None, "新皮，直购形式复用"),
    ("钓鱼大师", "纯新", None, None, "钓鱼大改版"),
    ("星璃老虎机·连锁", "纯新", None, None, "老虎机（P2 搬）"),
    ("星璃老虎机·锚点", "纯新", None, None, "老虎机"),
    ("星璃老虎机通行证", "纯新", None, None, "老虎机"),
    ("3735黑五特惠", "纯新", None, None, "黑五专属商店"),
    ("双倍券礼包", "纯新", None, None, "双倍券"),
    ("黑金鉴藏册", "纯新", None, None, "节日集卡册（P2 搬）"),
    ("黑五省省卡", "纯新", None, None, "省省卡（P2 搬）"),
    ("黑五团购", "纯新", None, None, "服务器团购"),
    ("港湾之夜·宴席", "新（未列纯新清单）", None, None, "感恩节首届公会玩法"),
]
NOTDONE = [("扭蛋", "扭蛋券礼包", "万圣扭蛋机"), ("弹珠 / 弹弹乐（连锁+锚点）", ["弹珠直购连锁", "弹珠锚点"], ["阿迪娜弹弹乐·连锁", "阿迪娜弹弹乐·锚点"]),
           ("星光 BP", "星光巡演BP", "星光集结"), ("猜酒杯（含锚点 / 通行证）", None, ["船长的酒窖(猜酒杯)", "船长的酒窖·朗姆酒券锚点", "猜酒杯通行证"]),
           ("节日周卡", "节日周卡", None), ("寻宝阶梯", "寻宝豪礼阶梯", None), ("周年皮肤礼包", "皮肤礼包", None), ("装饰礼包", "装饰礼包", None)]
def _get(d, k):
    if k is None: return None
    ks = k if isinstance(k, list) else [k]
    rs = [d[x] for x in ks if x in d]
    return {"rev": sum(r["rev"] for r in rs), "u": max(r["u"] for r in rs)} if rs else None
def _cell(r, den):
    return "—" if not r else f'{usd(r["rev"])} · {r["u"]} 人 · {pct(r["u"]/den)} · {usd(r["rev"]/den, 2)}'
reg_rows = []; agg = {}; chgs = []
for md, typ, an_, hw_, note in REG:
    b = ma[md]; a = _get(anm, an_); h = _get(ham, hw_)
    agg.setdefault(typ, [0, 0]); agg[typ][0] += b["rev"]; agg[typ][1] += 1
    prev = h or a; prevden = htot["payers"] if h else ANP
    arpu_b = b["rev"] / tot["payers"]
    chg = "—" if not prev else col(sg(arpu_b / (prev["rev"] / prevden) - 1, thr=9), arpu_b, prev["rev"] / prevden, RL)
    lbl = "拜访礼包(黑五之约)" if md == "黑五之约" else md
    if prev: chgs.append((note if note and not note.startswith(("大富翁", "去本服", "新榜", "黑五只")) else lbl, arpu_b / (prev["rev"] / prevden) - 1, b["rev"]))
    reg_rows.append([e(lbl), f'<b>{e(typ)}</b>', e(note), _cell(a, ANP), _cell(h, htot["payers"]), _cell(b, tot["payers"]), chg])
for nm, an_, hw_ in NOTDONE:
    a = _get(anm, an_); h = _get(ham, hw_)
    reg_rows.append([e(nm), "<b>老·本次没做</b>", "", _cell(a, ANP), _cell(h, htot["payers"]), "没做", "—"])
NEWT = ("纯新", "新（未列纯新清单）", "老线新件"); OLDT = ("老", "老·改版")
nrev = sum(v[0] for k, v in agg.items() if k in NEWT); orev = sum(v[0] for k, v in agg.items() if k in OLDT); xrev = sum(v[0] for k, v in agg.items() if k not in NEWT + OLDT)
put("newold_new", nrev); put("newold_old", orev)
tR = table(["黑五模块", "类型", "说明", "周年：收入 · 买家 · 全节付费率 · 付费玩家 ARPU", "万圣：同左", "黑五：同左", "付费玩家 ARPU 比上次"], reg_rows,
           f"全节摊薄口径：付费率 = 买家 ÷ 该节日全节全游戏付费人数（周年 {ANP:,} / 万圣 {htot['payers']:,} / 黑五 {tot['payers']:,}），付费玩家 ARPU = 收入 ÷ 同一分母；三节日 {FEST[0][3]} / {FEST[1][3]} / {FEST[2][3]}。"
           "「比上次」= 黑五 vs 最近一次同模块（有万圣比万圣，没有比周年）的付费玩家 ARPU。类型按「11月纯新内容清单」（只算 X3 第一次有的玩法 / 系统）；"
           "多件模块的买家取件内最大（不去重）。⚠ 天数和服数不同，绝对额只作参考。")
v_new = view(f"黑五节日收入 {usd(tot['frev'])} 里，纯新 / 新增模块 {usd(nrev)}（{pct(nrev/tot['frev'])}），老模块（含改版）{usd(orev)}（{pct(orev/tot['frev'])}），外显直购 {usd(xrev)}。"
             "付费玩家 ARPU 比上次：明显涨的只有 " + "、".join(f"{n} {x*100:+.0f}%" for n, x, _ in sorted(chgs, key=lambda c: -c[1]) if x >= 0.05)
             + "；基本持平（±15% 内）" + str(sum(1 for _, x, _ in chgs if -0.15 < x < 0.05)) + " 个；明显跌的 " + "、".join(f"{n} {x*100:+.0f}%" for n, x, _ in sorted(chgs, key=lambda c: c[1]) if x <= -0.15) + "。",
             svg_bars([("纯新 / 新增", nrev, C_BF), ("老（含改版）", orev, C_HW), ("外显直购", xrev, C_AN)], usd))
# 复用老模块历次：周年 → 万圣 → 黑五 付费玩家 ARPU
REUSE = [r for r in REG if r[1] in OLDT and (r[2] or r[3])]
ru_items = []
for md, typ, an_, hw_, note in REUSE[:9]:
    lbl = (note or md) if md.startswith("航海") or md == "巡航通行证" else md
    for fn, d_, den, c in (("周年", anm, ANP, C_AN), ("万圣", ham, htot["payers"], C_HW), ("黑五", ma, tot["payers"], C_BF)):
        k = {"周年": an_, "万圣": hw_, "黑五": md}[fn]; r = _get(d_, k)
        if r: ru_items.append((f"{md[:8]}·{fn}", r["rev"] / den, c))
def _arpu(d_, k, den):
    r = _get(d_, k); return r["rev"] / den if r else None
_tri = [(md, _arpu(anm, an_, ANP), _arpu(ham, hw_, htot["payers"]), ma[md]["rev"] / tot["payers"]) for md, typ, an_, hw_, note in REUSE]
_down3 = [md for md, a, h, b in _tri if a and h and a > h > b]
v_reuse = view(f"三次都做过的老模块里，付费玩家 ARPU 周年 → 万圣 → 黑五连降两次的：{'、'.join(_down3)}；"
               f"福箱连锁 {usd(_tri[0][1],2)} → {usd(_tri[0][2],2)} → {usd(_tri[0][3],2)}，复用一次掉一截。",
               svg_bars(ru_items, lambda v: usd(v, 2)))
SNO = chap("newold", "三、新老模块全表 + 复用模块历次收入", "窗口：各节日全节（周年 09-04~10-05 / 万圣 10-16~11-07 / 黑五 11-13~12-07）；服段：各节日第一批清单；全节摊薄口径。",
           f"<b>黑五增量靠新模块</b>：纯新 / 新增 {usd(nrev)}，占节日收入 {pct(nrev/tot['frev'])}；复用的老模块 {sum(1 for _, x, _ in chgs if x <= -0.15)} 个比上次明显跌，大件福箱连锁、成就礼包都在里面。本次没做的老模块（扭蛋、弹珠、猜酒杯、星光、周卡）万圣合计约 "
           f"{usd(sum((_get(ham, h) or {'rev': 0})['rev'] for _, a, h in NOTDONE))}，这些排期位本次换成了老虎机、钓鱼等新玩法。见 <a href='#line'>收入结构</a>。",
           v_new + tR + v_reuse)

# ================================================================ 3735 深挖
X = B["sp3735x"]; ov = {r["rb"]: r for r in X["overlap"]}; sr = {r["rb"]: r for r in X["slot_by_r"]}; npx = {r["nper"]: r for r in X["nper"]}
rp = {}
for r in X["r_period"]: rp[(r["rb"], r["per"])] = r
x_rows = []
for rb in ("超R", "大R", "中R", "小R", "非R"):
    o = ov.get(rb)
    if not o: continue
    x_rows.append([rb, o["b35"], usd(o["rev35"]), " / ".join(f'{rp.get((rb, p), {"u": 0})["u"]}' for p in ("海妖期", "英雄期", "船只期")),
                   f'{o["both_slot"]}（{pct(o["both_slot"]/o["b35"])}）', usd(o["slot_rev_of_35buyers"]), o["only35"]])
oa = ov[None]
x_rows.append(["合计", oa["b35"], usd(oa["rev35"]), "—", f'{oa["both_slot"]}（{pct(oa["both_slot"]/oa["b35"])}）', usd(oa["slot_rev_of_35buyers"]), oa["only35"]])
put("sp35_only", oa["only35"]); put("sp35_both", oa["both_slot"])
tX = table(["R 级（11-12 快照）", "3735 买家", "3735 收入", "海妖 / 英雄 / 船只期买家", "同时买了老虎机", "这些人在老虎机花的钱", "只买了 3735、没买其他节日包"], x_rows,
           f"全节窗口、93 服；买过几期：1 期 {npx[1]['u']} 人、2 期 {npx[2]['u']} 人、3 期 {npx.get(3, {'u': 0})['u']} 人。分母不适用（本表报人数与金额，付费率见上表）。来源 compute_3735x.py。")
v_x = view(f"3735 几乎没拉来新的节日买家：{oa['b35']} 个买家里只有 {oa['only35']} 人没买过别的节日包。超R {ov['超R']['b35']} 人买了 3735，其中 {ov['超R']['both_slot']} 人同时买了老虎机，"
           f"在老虎机花了 {usd(ov['超R']['slot_rev_of_35buyers'])}（占老虎机超R收入 {pct(ov['超R']['slot_rev_of_35buyers']/sr['超R']['rev_slot'])}）——超R 大多两边都买；整期数据看不出 3735 把超R从老虎机挤走，但也排除不了「没有 3735 会在老虎机花更多」（未验证）。",
           svg_bars([(f"{rb}·3735 买家", ov[rb]["b35"], C_BF) for rb in ("超R", "大R", "中R", "小R")] + [(f"{rb}·其中也买老虎机", ov[rb]["both_slot"], C_HW) for rb in ("超R", "大R", "中R", "小R")], lambda v: f"{v:.0f} 人"))

# ================================================================ 老虎机整期
hla_s = hla.get("弹珠线"); bs = next(r for r in B["phase"] if r["ph"] == "S3"); hs = next(r for r in H["phase"] if r["ph"] == "S3")
SL = [("星璃老虎机·连锁", "阿迪娜弹弹乐·连锁"), ("星璃老虎机·锚点", "阿迪娜弹弹乐·锚点"), ("星璃老虎机通行证", "星光集结")]
sl_rows = []
for b_, h_ in SL:
    b = mw[(b_, "S3")]; h = hw[(h_, "S3")]; mx = ma[b_].get("maxu")
    sl_rows.append([e(b_), f'{b["f"][5:16]}~{b["l"][5:16]}', usd(b["rev"]), b["u"], f'{b["payers"]:,}', col(pct(b["payrate"]), b["payrate"], h["payrate"], PP, "pp"),
                    col(usd(b["arpu"], 2), b["arpu"], h["arpu"], RL), usd(b["arppu"]), usd(mx) if mx else "—", e(h_), f'{pct(h["payrate"])} / {usd(h["arpu"],2)} / {usd(h["arppu"])}'])
L_ = la["老虎机线"]
sl_rows.append(["<b>老虎机线合计</b>", "S3 11-30~12-07", usd(L_["rev"]), L_["u"], f'{bs["payers"]:,}', col(pct(L_["u"]/bs["payers"]), L_["u"]/bs["payers"], hla_s["u"]/hs["payers"], PP, "pp"),
                col(usd(L_["rev"]/bs["payers"], 2), L_["rev"]/bs["payers"], hla_s["rev"]/hs["payers"], RL), usd(L_["rev"]/L_["u"]), "—", "万圣弹珠线（弹弹乐 + 星光）",
                f'{pct(hla_s["u"]/hs["payers"])} / {usd(hla_s["rev"]/hs["payers"],2)} / {usd(hla_s["rev"]/hla_s["u"])}'])
put("slot_rev", L_["rev"])
tSL = table(["件", "自身窗口（首末成交）", "收入", "买家", "分母（同窗全游戏付费人数）", "付费率", "付费玩家 ARPU", "ARPPU", "最高单人", "万圣同位", "万圣 付费率 / ARPU / ARPPU"], sl_rows,
            f"黑五 S3 = 11-30 08:00~12-07 08:00，93 服；万圣同位 = 万圣 S3 弹珠段（10-31~11-07，102 服），同为第 3 段主玩法、同长 7 天。分母 = 该件自身窗口全游戏付费人数；合计行分母 = S3 段全游戏付费人数（黑五 {bs['payers']:,} / 万圣 {hs['payers']:,}）。"
            "⚠ 服数不同，只比率。")
srb = [(rb, sum(r["rev"] for r in B["r_mod"] if r["rb"] == rb and r["md"] and r["md"].startswith("星璃老虎机"))) for rb in ("超R", "大R", "中R", "小R")]
v_sl = view(f"老虎机整期 {usd(L_['rev'])}、{L_['u']} 人，S3 付费率 {pct(L_['u']/bs['payers'])}、付费玩家 ARPU {usd(L_['rev']/bs['payers'],2)}，"
            f"和万圣同段弹珠线基本持平（{pct(hla_s['u']/hs['payers'])} / {usd(hla_s['rev']/hs['payers'],2)}）；连锁是主力（{usd(mw[('星璃老虎机·连锁','S3')]['rev'])}），锚点靠少数超R（超R 占老虎机收入 {pct(srb[0][1]/L_['rev'])}）。",
            svg_bars([(f"老虎机·{rb}", v, C_BF) for rb, v in srb], usd))

DG = json.load(open(os.path.join(D, "..", "X3_老虎机付费诊断_20261201", "ground_truth.json"), encoding="utf-8"))
dgw, dgr, dgf, dgd = DG["windows"], DG["reach"], DG["funnel"], DG["derived"]
DGK = [("W3_老虎机", "黑五 W3 老虎机"), ("W1_福箱", "黑五 W1 福箱（前 7 天）"), ("万圣段3_弹珠", "万圣 S3 弹弹乐"), ("W2_挖孔", "黑五 W2 挖孔")]
dg_rows = []
for k, nm in DGK:
    c = dgw[k]["core"]; sr_ = dgw[k]["by_r"]["超R"]["core"]; r_ = dgr[k]["reach"]; f33 = dgd["first33h_share"][k]
    o = dgw["W3_老虎机"] if k != "W3_老虎机" else None
    dg_rows.append([e(nm), f'{dgw[k]["window"][0][5:16]}~{dgw[k]["window"][1][5:16]}', dgw[k]["servers"], usd(c["rev"]), c["buyers"], f'{c["base_payers"]:,}', pct(c["payrate"]),
                    usd(c["arpc"], 2), usd(c["arppu"]), usd(sr_["arppu"]), pct(r_), pct(f33)])
put("dg_slot_arpc", dgw["W3_老虎机"]["core"]["arpc"])
tDG = table(["玩法", "窗口（各自开场后 168h）", "服数", "核心收入（连锁 + 锚点）", "买家", "分母（同窗全游戏付费人数）", "付费率", "ARPC（付费玩家 ARPU）", "ARPPU", "超R ARPPU", "触达（转过 ÷ 登录活跃）", "前 33h 收入占整周"], dg_rows,
            "来源 X3_老虎机付费诊断_20261201/ground_truth.json（整期 FINAL，12-08 复跑，数字审计 567 项 0 不一致）。核心 = 连锁 + 锚点，不含通行证 / BP；分母 = 同窗该服段全游戏付费人数（黑五按合服后 82 个实例服，万圣 102 服）。"
            "超R ARPPU = 超R 核心收入 ÷ 超R 买家。⚠ 服数不同只比比率；福箱是开场周，头部盘子大，作参照不作标尺。")
v_dg = view(f"只比核心件（连锁 + 锚点），老虎机 ARPC {usd(dgw['W3_老虎机']['core']['arpc'],2)}，是福箱前 7 天的 {pct(dgd['arpc_vs_fuxiang'],0)}、弹弹乐的 {pct(dgd['arpc_vs_pinball'],0)}；"
            f"超R ARPPU {usd(dgw['W3_老虎机']['by_r']['超R']['core']['arppu'])}，和福箱 {usd(dgw['W1_福箱']['by_r']['超R']['core']['arppu'])} 差不多。短板还在：触达 {pct(dgr['W3_老虎机']['reach'])}（其他三期 {pct(dgd['reach_others_min'])}~{pct(dgd['reach_others_max'])}），"
            f"转过的人 {pct(dgd['le125_share'])} 停在 125 币以内（≈免费币量）；收入集中在冲榜前 20 人（{usd(dgf['rank']['supreme_slot_rev'])}，占 {pct(dgf['rank']['supreme_slot_rev_share'])}），过 2500 进榜门槛的只有 {dgf['rank']['eligible_2500']} 人。"
            f"期中 33h 看着差（ARPC $3.79），是因为老虎机起量慢：前 33h 只收了整周 {pct(dgd['first33h_share']['W3_老虎机'])}，福箱是 {pct(dgd['first33h_share']['W1_福箱'])}。",
            svg_bars([(nm, dgw[k]["core"]["arpc"], C_BF if k == "W3_老虎机" else C_HW) for k, nm in DGK], lambda v: usd(v, 2)))
SSL = chap("slot", "六、星璃老虎机整期（纯新，P2 搬）", "窗口：S3 11-30 08:00 → 12-07 08:00；服段：93 服清单；对照：万圣 S3 弹珠段（形式最近、同段同长）。",
           f"<b>老虎机整期和上一个第 3 段主玩法打平</b>：{usd(L_['rev'])}，线级付费率、付费玩家 ARPU 与万圣弹珠段几乎一样；连锁件付费率是弹弹乐连锁的两倍，但通行证远不如星光集结；只比核心件（连锁 + 锚点）ARPC {usd(dgw['W3_老虎机']['core']['arpc'],2)}，比弹弹乐高 {pct(dgd['arpc_vs_pinball']-1,0)}。短板 = 触达低、免费币转完不买、收入压在冲榜前 20 人。诊断全文见 <code>X3_老虎机付费诊断_20261201/老虎机付费诊断_整期FINAL.html</code>。见 <a href='#sp'>3735</a>。",
           v_sl + tSL + v_dg + tDG)

S3 = S3.replace("</section>", v_x + tX + "</section>")

# ================================================================ 模块成绩单（超哥模板，12-08 用户要求：已单独回归的模块不列）+ 优化方向
DONE_MD = {"黑五福箱·连锁", "黑五福箱·钥匙锚点", "福箱通行证", "钓鱼大师", "深渊探宝(挖孔)", "深渊探宝通行证", "双倍券礼包", "黑金鉴藏册"}
_prev = {}
for md, typ, an_, hw_, note in REG:
    h = _get(ham, hw_); a = _get(anm, an_); p = h or a
    if p: _prev[md] = (ma[md]["rev"] / tot["payers"]) / (p["rev"] / (htot["payers"] if h else ANP)) - 1, ("万圣" if h else "周年"), p
def _act(md): r = ma[md]; return f'{r["n"]:,} / {r["u"]} / <b>{usd(r["rev"])}</b>'
def _vs(md):
    x, fn, p = _prev[md]; return f'全节 ARPU {sg(x, thr=0.15)}<br><span class="note">vs {fn} {usd(p["rev"])} / {p["u"]} 人</span>'
SLM = ["星璃老虎机·连锁", "星璃老虎机·锚点", "星璃老虎机通行证"]
sl_n = sum(ma[m]["n"] for m in SLM)
mono_n = sum(ma[m]["n"] for m in subs)
CARD = [
 ("新增爆发", "星璃老虎机（连锁 + 锚点 + 通行证）", f'{sl_n:,} / {L_["u"]} / <b>{usd(L_["rev"])}</b>',
  f'核心件 ARPC {sg(dgd["arpc_vs_pinball"]-1)} vs 万圣弹弹乐；整条线持平',
  f'核心 ARPC {usd(dgw["W3_老虎机"]["core"]["arpc"],2)}，是福箱前 7 天的 {pct(dgd["arpc_vs_fuxiang"],0)}；通行证付费率 {pct(mw[("星璃老虎机通行证","S3")]["payrate"])} 远低于星光集结 {pct(hw[("星光集结","S3")]["payrate"])}，把线级拉平。触达 {pct(dgr["W3_老虎机"]["reach"])}，{pct(dgd["le125_share"])} 的人停在免费币量，前 20 人占 {pct(dgf["rank"]["supreme_slot_rev_share"])}'),
 ("新增爆发", "3735 黑五特惠（三期三档）", _act("3735黑五特惠"), "新模块，无同形式对照",
  f'英雄期付费率 {pct(sp["英雄期"]["payrate"])} 最好，海妖期 {pct(sp["海妖期"]["payrate"])}（和钓鱼、挖孔同周）；{oa["b35"]} 个买家只有 {oa["only35"]} 人没买别的节日包 → 拉深不拉宽；超R {ov["超R"]["b35"]} 人里 {ov["超R"]["both_slot"]} 人也买老虎机'),
 ("新增稳定", "黑五省省卡", _act("黑五省省卡"), "新模块，无对照",
  f'5 天自窗付费率 {pct(mw[("黑五省省卡","S1")]["payrate"])}、ARPU {usd(mw[("黑五省省卡","S1")]["arpu"],2)}，人均 {ma["黑五省省卡"]["n"]/ma["黑五省省卡"]["u"]:.1f} 单，复购好'),
 ("增长", "秋林宁芙典藏（爱莉希雅，返场 2）", _act("秋林宁芙典藏(爱莉希雅)"), _vs("秋林宁芙典藏(爱莉希雅)"),
  f'同为返场典藏，爱莉希雅比万圣露娜多 {ma["秋林宁芙典藏(爱莉希雅)"]["u"]-hm["亡灵花祭典藏(露娜)"]["u"]} 人；另一款黑天鹅反而跌，返场角色本身决定量'),
 ("增长", "节日累充 · 私密皮（$800 单款）", "— / 90 人领到 / —", "人数 +30%<br><span class=\"note\">vs 万圣两款 $600 共 69 人</span>",
  f"门槛提高、款数减半，领到人数反而多；累充 $700~799 一个人都没有、$800~999 有 {b89} 人（万圣同口径 {h89}），约 {push:.0f} 人被门槛推上来（未验证）；$600~699 停了 {_bn('黑五_100657', 600, 700)} 人"),
 ("持平", "黑五每日礼包", _act("黑五每日礼包"), _vs("黑五每日礼包"),
  f'S1 付费率 {pct(mw[("黑五每日礼包","S1")]["payrate"])}，S2/S3 回落到 {pct(mw[("黑五每日礼包","S2")]["payrate"])} / {pct(mw[("黑五每日礼包","S3")]["payrate"])}；买家数和万圣基本一样'),
 ("持平", "航海之路·罗盘连锁 / 存钱罐", f'{ma["航海之路·罗盘连锁"]["n"]+ma["航海之路·存钱罐"]["n"]:,} / — / <b>{usd(ma["航海之路·罗盘连锁"]["rev"]+ma["航海之路·存钱罐"]["rev"])}</b>',
  f'罗盘 {sg(_prev["航海之路·罗盘连锁"][0], thr=0.15)} / 存钱罐 {sg(_prev["航海之路·存钱罐"][0], thr=0.15)}', "大富翁里基本没掉的两件；存钱罐买家比万圣多 " + str(ma["航海之路·存钱罐"]["u"]-hm["航海之路·存钱罐"]["u"]) + " 人"),
 ("持平", "黑五预购 / 拜访礼包（黑五之约）", f'{ma["黑五预购"]["n"]+ma["黑五之约"]["n"]} / {ma["黑五预购"]["u"]+ma["黑五之约"]["u"]} / <b>{usd(ma["黑五预购"]["rev"]+ma["黑五之约"]["rev"])}</b>',
  f'预购 {sg(_prev["黑五预购"][0], thr=0.15)} / 拜访 {sg(_prev["黑五之约"][0], thr=0.15)}', f'预购 {ma["黑五预购"]["u"]} 人（万圣 {hm["万圣预购"]["u"]}），集中在 S1 买；拜访每天 1~4 个，多卖 3 天'),
 ("复用衰减", "大富翁 · 巡航通行证", _act("巡航通行证"), _vs("巡航通行证"),
  f'总额和万圣差不多，但付费率低：S1 {pct(mw[("巡航通行证","S1")]["payrate"])} vs 万圣 {pct(hw[("巡航通行证","S1")]["payrate"])}；P1 和福箱 W1 同期'),
 ("复用衰减", "大富翁 · 成就礼包 / 抽奖券", f'{ma["航海之路·成就礼包"]["n"]+ma["航海之路·抽奖券"]["n"]:,} / — / <b>{usd(ma["航海之路·成就礼包"]["rev"]+ma["航海之路·抽奖券"]["rev"])}</b>',
  f'成就 {sg(_prev["航海之路·成就礼包"][0], thr=0.15)} / 抽奖券 {sg(_prev["航海之路·抽奖券"][0], thr=0.15)}', f'大富翁 4 期 ARPU 平均 {sg(bavg_ar/havg_ar-1)}，主要掉在成就礼包；第 3 次复用'),
 ("复用衰减", "黑天鹅典藏（克里斯塔尔，返场 1）", _act("黑天鹅典藏(克里斯塔尔)"), _vs("黑天鹅典藏(克里斯塔尔)"), f'买家 {ma["黑天鹅典藏(克里斯塔尔)"]["u"]} vs 万圣哈妮 {hm["万圣魔女典藏(哈妮)"]["u"]}'),
 ("复用衰减", "许愿池", _act("许愿池"), _vs("许愿池"), f'付费率 {pct(mw[("许愿池","S1")]["payrate"])} vs 万圣 {pct(hw[("许愿池","S1")]["payrate"])}'),
 ("复用衰减", "限时抢购", _act("限时抢购"), _vs("限时抢购"),
  f'本次 1 期（万圣 2 期）；付费率 {pct(mw[("限时抢购","S1")]["payrate"])} vs 万圣 {pct(hw[("限时抢购","S1")]["payrate"])}'),
 ("转化偏低", "黑金至尊直购（外显）", _act("黑金至尊直购"), "新皮，无对照",
  f'开场就买完：S1 付费率 {pct(mw[("黑金至尊直购","S1")]["payrate"])} → S2 {pct(mw[("黑金至尊直购","S2")]["payrate"])} → S3 {pct(mw[("黑金至尊直购","S3")]["payrate"])}，后两段几乎没人买'),
 ("转化偏低", "黑五团购", _act("黑五团购"), "新模块，无对照", "只在最后 24h 开放购买，符合设计；收入小"),
 ("待观察", "港湾之夜 · 宴席", _act("港湾之夜·宴席"), "首届，无对照", "公会玩法，算不算节日收入待定"),
]
KC = {"新增爆发": UP, "新增稳定": UP, "增长": UP, "持平": "#666", "复用衰减": DN, "异常": DN, "转化偏低": "#e08a00", "待观察": "#666"}
put("card_rows", len(CARD))
tCard = table(["类别", "模块", "全节实绩（单 / 人 / 收入）", "较上次或基线变化", "关键解读"],
              [[f'<b style="color:{KC[k]}">{k}</b>', e(m), a, v, t] for k, m, a, v, t in CARD],
              f"全节窗口 11-13~12-07、93 服；「全节 ARPU」= 收入 ÷ 全节全游戏付费人数（黑五 {tot['payers']:,} / 万圣 {htot['payers']:,}），比的是同模块上一次（万圣）；变化 ≥ 15% 上色。"
              "新模块的基线写在单元格里。<b>不列已单独回归过的模块</b>：福箱三件、钓鱼、挖孔 + 挖孔通行证、双倍券、鉴藏册，见 <a href='#done'>已回归</a>。"
              "老虎机本次第六章做了整期回归，所以列入。")
OPT = [
 ("P0", "老虎机", f"触达 {pct(dgr['W3_老虎机']['reach'])}（其他玩法约 60%）；转过的人 {pct(dgd['le125_share'])} 停在免费币量；过 2500 门槛只有 {dgf['rank']['eligible_2500']} 人、前 20 人占 {pct(dgf['rank']['supreme_slot_rev_share'])}",
  "① 免费币转完那一刻给首档连锁的引导 / 折扣，接住「转完就走」的人；② 冲榜前 20 和 2500 门槛之间加中段阶段奖，给中R 一个够得着的目标；③ 开场加推送，前 33h 只收了整周 14%"),
 ("P0", "大富翁", f"4 期 ARPU 平均 {sg(bavg_ar/havg_ar-1)} vs 万圣，成就礼包 {sg(_prev['航海之路·成就礼包'][0], thr=0.15)}",
  "① 成就礼包第 3 次复用已明显疲软，下期换奖励内容或降低档位数，别原样复用；② 别让 P1 和福箱开场周完全重叠"),
 ("P1", "3735 特惠", f"{oa['b35']} 个买家只有 {oa['only35']} 人是新买家；海妖期付费率 {pct(sp['海妖期']['payrate'])}",
  "定位成大R / 超R 的深度位，不指望它拉宽；海妖期别和钓鱼、挖孔排同一周；英雄期效果最好，下期作主推期"),
 ("P1", "复用老模块", f"{sum(1 for _, x, _ in chgs if x <= -0.15)} 个复用模块比上次明显跌（≤ −15%）；福箱连锁三次连降（{usd(_tri[0][1],2)} → {usd(_tri[0][2],2)} → {usd(_tri[0][3],2)}）",
  "同一模块隔一个节日再用，或复用时换核心奖励；返场典藏选人气角色（爱莉希雅 +38%，黑天鹅 −33%）"),
 ("P1", "许愿池 / 限时抢购", f"许愿池付费率 {pct(mw[('许愿池','S1')]['payrate'])} vs 万圣 {pct(hw[('许愿池','S1')]['payrate'])}；限时抢购 {pct(mw[('限时抢购','S1')]['payrate'])} vs {pct(hw[('限时抢购','S1')]['payrate'])}",
  "对比万圣奖池 / 抢购商品，看是不是内容吸引力下降（未验证）"),
 ("P2", "黑金至尊直购", f"S1 之后几乎没人买（S3 付费率 {pct(mw[('黑金至尊直购','S3')]['payrate'])}）", "缩短售卖窗口，或后段加限时折扣 / 捆绑再推一次"),
 ("P2", "私密皮累充", f"$800 单款 90 人领到；$800~999 堆了 {b89} 人", "保留 $800 单款设计（12-08 用户定）；想再提门槛先看 $800~999 的人里有多少刚好卡线"),
 ("P2", "团购 / 宴席", f"团购 {usd(ma['黑五团购']['rev'])}，宴席 {usd(ma['港湾之夜·宴席']['rev'])}", "评估是否值得占排期位；宴席先定是否算节日收入"),
]
tOpt = table(["优先级", "方向", "问题（数据）", "优化方向"], [[p, e(m), q, e(s)] for p, m, q, s in OPT],
             "依据见上表和各章；标「未验证」的是推断，需要再取数确认。和第十二章「下期建议」的区别：这里按模块列，十二章是下期排期 / 设计类。")
SCARD = (f'<section id="card"><h2>零、模块成绩单（未单独回归的模块）</h2><p class="scope">窗口：全节 11-13 08:00 → 12-07 08:00；服段：93 服清单；对照：万圣同模块（102 服）。</p>'
         f'<div class="bigcon"><b>分化明显：新增的老虎机、3735、省省卡撑起增量，复用老模块大多在掉</b>——大富翁成就礼包、许愿池、黑天鹅典藏都比万圣低 30% 以上。</div>{tCard}</section>'
         f'<section id="opt"><h2>优化方向</h2>{tOpt}</section>')

nav = "".join(f'<a href="#{a}">{b}</a>' for a, b in [("card", "成绩单"), ("opt", "优化方向"), ("overview", "大盘"), ("line", "结构"), ("newold", "新老模块"), ("mono", "大富翁"), ("sp", "3735"), ("slot", "老虎机"), ("private", "私密皮"),
                                                      ("shelf", "中小模块"), ("done", "已回归"), ("design", "设计对账"), ("todo", "待补"), ("next", "建议")])
summary = (f'<div class="bigcon"><b>一句话：</b>黑五总节日流水 {usd(tot["frev"])}（24 天），日均节日流水 {usd(dfe("黑五"))}，比万圣 {sg(gr(dfe))}；日均全游戏流水 {usd(dal("黑五"))}，比万圣 {sg(gr(dal))}；周 ARPC {usd(fb["arpc"],1)}，比万圣 {sg(lift_h["arpc"])}、比周年 {sg(lift_a["arpc"])}，比万圣、周年都高；'
           f'增长来自节日包拉宽（节日买家率 {pct(fh["fpayrate"])} → {pct(fb["fpayrate"])}），主要靠新增付费点（特惠直购、双倍券、集卡册合计 {usd(new_rev)}），跟万圣同构的常规货架反而走低；大富翁每期 ARPU 比万圣低 {abs(bavg_ar/havg_ar-1)*100:.0f}%。'
           f'<a href="#overview">看大盘</a></div>')
doc = (f'<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>X3 黑五整体回归 FINAL</title><style>{CSS}</style></head><body>'
       f'<h1>X3 黑五节日整体回归（FINAL · 2026-12-08）</h1><p class="scope">内部复盘版 · 窗口 11-13 08:00 → 12-07 08:00（北京）· 93 服清单 · 对照万圣 / 周年</p>'
       f'<nav>{nav}</nav><p class="scope">颜色：<b style="color:{UP}">绿 ▲</b> = 比万圣同口径明显好，<b style="color:{DN}">红 ▼</b> = 明显差（付费率 / 占比差 ≥ 3 个点，金额 / ARPU / 人数差 ≥ 15%，涨跌幅 ≥ 5%；小模块 ARPU 差不足 $0.5、抢购档位差不足 5 人或 $200 不上色）；没颜色 = 差不多或没有对照。</p>{summary}{SCARD}{S0}{S1}{SNO}{S2}{S3}{SSL}{S4}{S5}{S6}{S7}{S8}</body></html>')
open(os.path.join(D, "X3黑五整体回归_FINAL.html"), "w", encoding="utf-8").write(doc)
json.dump(R, open(os.path.join(D, "rendered.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", len(doc))
