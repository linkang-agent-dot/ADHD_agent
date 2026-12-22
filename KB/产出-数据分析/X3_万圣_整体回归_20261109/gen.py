"""只读 gt.json / line_r.json / gradient.json（+ 周年整体回归的同名 json）渲染 X3万圣节整体回归_FINAL.html，并写 rendered.json 给 audit.py 核对。
运行：python gen.py（在本目录）"""
import json, os, html
D = os.path.dirname(os.path.abspath(__file__)); A_DIR = os.path.join(D, "..", "X3_周年庆_整体回归_20261008")
J = lambda p: json.load(open(p, encoding="utf-8"))
gt, lr, gd = J(os.path.join(D, "gt.json")), J(os.path.join(D, "line_r.json")), J(os.path.join(D, "gradient.json"))
A, Alr, Agd = J(os.path.join(A_DIR, "gt.json")), J(os.path.join(A_DIR, "line_r.json")), J(os.path.join(A_DIR, "gradient.json"))
esc = html.escape
def usd(v, d=0): return ("-" if v < 0 else "") + "$" + f"{abs(v):,.{d}f}"
def pct(v, d=1, sign=False): return f"{v*100:+.{d}f}%" if sign else f"{v*100:.{d}f}%"
R = {}  # rendered key numbers

# ---------------- 整体 ----------------
ph = {r["ph"] or "ALL": r for r in gt["phase"]}; aph = {r["ph"] or "ALL": r for r in A["phase"]}
tot = ph["ALL"]; atot = aph["ALL"]
R["fest_rev"] = tot["frev"]; R["all_rev"] = tot["rev"]; R["share"] = tot["frev"] / tot["rev"]; R["a_share"] = atot["frev"] / atot["rev"]
af = gt["arpc_final"]; f1, c1 = af["第一批"], af["交集服"]
R["arpc_hw"], R["arpc_an"], R["arpc_lift"] = f1["万圣"]["arpc"], f1["周年"]["arpc"], f1["lift"]["arpc"]
R["arpc_lift_common"], R["arpc_lift_3w"] = c1["lift"]["arpc"], f1["lift"]["arpc_3w"]
its = gt["arpu"]["its"]
R["arpu_eff"] = its["arpu"]["+海妖上新期"]["hw"]["eff"]; R["arpu_p"] = its["arpu"]["+海妖上新期"]["hw"]["p"]
R["payrate_eff"] = its["payrate"]["+海妖上新期"]["hw"]["eff"]; R["arppu_eff"] = its["arppu"]["+海妖上新期"]["hw"]["eff"]
R["nonfest_eff"] = its["nonfest"]["+海妖上新期"]["hw"]["eff"]; R["nonfest_p"] = its["nonfest"]["+海妖上新期"]["hw"]["p"]
R["dau_trend"] = its["dau"]["基础"]["trend_weekly"]
cw = gt["crowd2w"]["cats"]
nonf = {k: v for k, v in cw.items() if not k.startswith(("★", "☆"))}
R["crowd_nonfest"] = sum(v["diff"] for v in nonf.values()); R["crowd_nonfest1"] = sum(v["diff1"] for v in nonf.values())
R["crowd_fest"] = cw["★万圣节日包"]["fest"]
R["crowd_hero"] = cw["英雄系"]["diff"]; R["crowd_siren"] = cw["海妖"]["diff"]

# ---------------- 线 / 模块 ----------------
mw = gt["mod_window"]
def lrow(case_rows, rb=None):
    return next(r for r in case_rows if r["rb"] == rb)
def lstats(rows, rb=None):
    r = lrow(rows, rb); p = r["payers"] or 1
    return {"rev": r["rev"], "buyers": r["buyers"], "payers": r["payers"], "rate": r["buyers"] / p, "arpu": r["rev"] / p, "arppu": r["rev"] / r["buyers"] if r["buyers"] else 0}
HWC = lr["cases"]; ANC = Alr["cases"]
seg = {"福箱": (lstats(HWC["福箱·夜玫瑰(S1)"]["rows"]), lstats(ANC["开箱首轮"]["rows"]), 10, 10, "周年开箱首轮（P1 10 天）"),
       "猜酒杯": (lstats(HWC["猜酒杯(S2)"]["rows"]), lstats(ANC["挖孔"]["rows"]), 5, 7, "周年挖孔（P4 7 天，同为中段新形式）"),
       "弹珠": (lstats(HWC["弹珠·阿迪娜(S3)"]["rows"]), lstats(ANC["弹珠"]["rows"]), 7, 7, "周年弹珠（P2 7 天）")}
for k, (h, a, dh, da, _) in seg.items():
    R[f"{k}_rev"] = h["rev"]; R[f"{k}_rate"] = h["rate"]; R[f"{k}_arppu"] = h["arppu"]; R[f"{k}_arpu"] = h["arpu"]
# 弹珠第二对照 = 周年福箱第 2 期（开箱复开·柳柳池，09-21→09-28 7 天，同为「第二个大奖」位）
box2 = lstats(ANC["开箱复开"]["rows"])
R["弹珠_vs_box2_arpu"] = seg["弹珠"][0]["arpu"] / box2["arpu"] - 1
for _rb in ("超R", "大R", "中R"):
    R[f"弹珠_vs_box2_{_rb}"] = lstats(HWC["弹珠·阿迪娜(S3)"]["rows"], _rb)["arpu"] / lstats(ANC["开箱复开"]["rows"], _rb)["arpu"] - 1
# 主城皮投放方式：万圣预购（直购）vs 周年寻宝（抽奖）
PVT = gt["preorder_vs_treasure"]; PV, TV = PVT["万圣预购"], PVT["周年寻宝"]
def pvrow(c, rb=None):
    r = next(x for x in c["rows"] if x["rb"] == rb); p = r["payers"] or 1
    return {**r, "rate": r["buyers"] / p, "arpu": r["rev"] / p, "arppu": r["rev"] / r["buyers"] if r["buyers"] else 0}
pv_t, tv_t = pvrow(PV), pvrow(TV)
R["pre_rev"], R["tre_rev"] = pv_t["rev"], tv_t["rev"]; R["pre_x"] = pv_t["rev"] / tv_t["rev"]
R["pre_ppd"], R["tre_ppd"] = pv_t["rev"] / 82 / PV["days"], tv_t["rev"] / 96 / TV["days"]
for _rb in ("超R", "大R"): R[f"pre_x_{_rb}"] = pvrow(PV, _rb)["arpu"] / pvrow(TV, _rb)["arpu"]
# 砍英雄养成投放（周年 P0①：大富翁 / 集市的万能传奇信物 52003）
HRO = gt["hero_roi"]; HC = {k: v["channels"] for k, v in HRO["cases"].items()}; HF = {k: v["frev"] for k, v in HRO["cases"].items()}
CUT = ["大富翁关卡", "节日兑换（集市+纪念卡）", "节日礼包直给"]; GAMEC = "玩法关卡（挖孔/弹珠/猜酒杯）"
hq = lambda k, c: HC[k].get(c, {}).get("qty", 0)
for k in ("周年", "万圣"):
    R[f"h_cut_{k}"] = sum(hq(k, c) for c in CUT) / HF[k]; R[f"h_all_{k}"] = (sum(hq(k, c) for c in CUT) + hq(k, GAMEC)) / HF[k]
R["h_wine"] = HC["万圣"][GAMEC]["detail"].get("wine_cup_reward", 0)
R["h_crowd_an"] = -8.9  # 周年 P0① 方案第一节：英雄系（非节日包）每付费玩家每周 vs 节前两周
mono_an_pd = [(k, v["items"]["Item_52003"]["q"] / v["mono_rev"]) for k, v in HRO["mono_an"].items()]
mono_hw_pd = [(r["ph"], r["q52003"] / r["rev"]) for r in HRO["mono_hw"]]
_rt = {r["rb"]: r for r in gt["r_total"]}; _a22 = {r["rb"]: r for r in HRO["anniv22_r"]}
R["h_mid_rate"], R["h_mid_rate_a"] = _rt["中R"]["fbuyers"] / _rt["中R"]["payers"], _a22["中R"]["fbuyers"] / _a22["中R"]["payers"]
R["h_small_rate"], R["h_small_rate_a"] = _rt["小R"]["fbuyers"] / _rt["小R"]["payers"], _a22["小R"]["fbuyers"] / _a22["小R"]["payers"]
RB = ["超R", "大R", "中R", "小R"]
def rtable(hrows, arows, dh, da):
    out = []
    for rb in RB + ["非R", None]:
        h, a = lstats(hrows, rb), lstats(arows, rb)
        out.append((rb or "合计", h, a, h["arpu"] / dh * 7, a["arpu"] / da * 7))
    return out

# 大富翁 4 期
mono = sorted(gt["mono_phase"], key=lambda r: r["f"])
amono = {}
for r in A["mod_window"]:
    if A["mod_line"].get(r["md"]) == "大富翁线":
        x = amono.setdefault(r["ph"], ["9", "0"]); x[0] = min(x[0], r["f"]); x[1] = max(x[1], r["l"])
amp = {}
for r in A["mod_phase"]:
    if r["md"] and A["mod_line"].get(r["md"]) == "大富翁线": amp[r["ph"]] = amp.get(r["ph"], 0) + r["rev"]
from datetime import datetime
def days(f, l): return round((datetime.strptime(l[:16], "%Y-%m-%d %H:%M") - datetime.strptime(f[:16], "%Y-%m-%d %H:%M")).total_seconds() / 86400)
A_MONO = [(p, amp[p], days(*amono[p])) for p in ("P1", "P2", "P3", "P4")]
R["mono_total"] = sum(r["rev"] for r in mono)

# 模块总表（自身窗口）
mod_rows = sorted(mw, key=lambda r: (["S1", "S2", "S3"].index(r["ph"]), gt["mod_line"][r["md"]], -r["rev"]))
mall = {r["md"]: r for r in gt["mod_all"]}
line_all = {r["ln"] or "ALL": r for r in gt["line_all"]}

# 外显
skins = {r["asset_id"]: r["u"] for r in gd["skins_uniq"]}
priv = {}
for r in gd["privskin_by_r"]: priv.setdefault(r["asset_id"], {})[r["rb"]] = r["u"]
R["priv1"], R["priv2"] = skins.get("Item_5304204", 0), skins.get("Item_5302205", 0)
s1sup = lrow(HWC["福箱·夜玫瑰(S1)"]["rows"], "超R")["payers"]; s3sup = lrow(HWC["弹珠·阿迪娜(S3)"]["rows"], "超R")["payers"]
R["priv1_sup_rate"] = priv["Item_5304204"].get("超R", 0) / lrow(HWC["节日整体(全节)"]["rows"], "超R")["payers"]
R["priv2_sup_rate"] = priv["Item_5302205"].get("超R", 0) / lrow(HWC["节日整体(全节)"]["rows"], "超R")["payers"]
pbr = {r["rb"]: r for r in gd["hw_pct_by_r"]}; apbr = {r["rb"]: r for r in Agd["anniv_pct_by_r"]}
R["sup_p50"], R["sup_p50_a"] = pbr["超R"]["p50"], apbr["超R"]["p50"]

# 节日周 ARPC
hw_w = f1["万圣"]["weeks"]; an_w = f1["周年"]["weeks"]

# ---------------- SVG ----------------
C_HW, C_AN, C_GRID = "var(--s1)", "var(--s2)", "var(--grid)"
def bars(groups, series, names, w=640, h=230, fmt=lambda v: usd(v, 1), ymax=None):
    """分组柱：groups=[label], series=[[v per group] per series]"""
    pl, pb, pt = 46, 28, 14; iw, ih = w - pl - 10, h - pb - pt
    vmax = ymax or max(v for s in series for v in s if v is not None) * 1.15 or 1
    gw = iw / len(groups); bw = min(26, (gw - 10) / len(series))
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for i in range(5):
        y = pt + ih - ih * i / 4; v = vmax * i / 4
        out.append(f'<line x1="{pl}" x2="{w-10}" y1="{y:.1f}" y2="{y:.1f}" stroke="{C_GRID}" stroke-width="1"/><text x="{pl-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{esc(fmt(v))}</text>')
    for gi, g in enumerate(groups):
        x0 = pl + gi * gw + (gw - bw * len(series) - 2 * (len(series) - 1)) / 2
        for si, s in enumerate(series):
            v = s[gi]
            if v is None: continue
            bh = ih * v / vmax; x = x0 + si * (bw + 2); y = pt + ih - bh
            col = [C_HW, C_AN, "var(--s3)"][si]
            out.append(f'<path d="M{x:.1f},{pt+ih:.1f} V{y+4:.1f} Q{x:.1f},{y:.1f} {x+4:.1f},{y:.1f} H{x+bw-4:.1f} Q{x+bw:.1f},{y:.1f} {x+bw:.1f},{y+4:.1f} V{pt+ih:.1f} Z" fill="{col}"><title>{esc(names[si])} · {esc(g)}：{esc(fmt(v))}</title></path>')
        out.append(f'<text x="{pl + gi*gw + gw/2:.1f}" y="{h-8}" class="ax" text-anchor="middle">{esc(g)}</text>')
    out.append("</svg>")
    leg = "".join(f'<span class="lg"><i style="background:{[C_HW, C_AN, "var(--s3)"][i]}"></i>{esc(n)}</span>' for i, n in enumerate(names))
    return f'<div class="legend">{leg}</div>' + "".join(out)
def line(xs, series, names, w=640, h=230, fmt=lambda v: f"${v:.2f}", shade=()):
    pl, pb, pt = 46, 28, 14; iw, ih = w - pl - 12, h - pb - pt
    allv = [v for s in series for v in s if v is not None]; vmin, vmax = min(allv) * 0.9, max(allv) * 1.08
    X = lambda i: pl + iw * i / (len(xs) - 1); Y = lambda v: pt + ih - ih * (v - vmin) / (vmax - vmin)
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for a, b, lab in shade:
        out.append(f'<rect x="{X(a):.1f}" y="{pt}" width="{X(b)-X(a):.1f}" height="{ih}" fill="var(--shade)"/><text x="{(X(a)+X(b))/2:.1f}" y="{pt+12}" class="ax" text-anchor="middle">{esc(lab)}</text>')
    for i in range(5):
        v = vmin + (vmax - vmin) * i / 4; y = Y(v)
        out.append(f'<line x1="{pl}" x2="{w-12}" y1="{y:.1f}" y2="{y:.1f}" stroke="{C_GRID}"/><text x="{pl-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{esc(fmt(v))}</text>')
    step = max(1, len(xs) // 8)
    for i, x in enumerate(xs):
        if i % step == 0: out.append(f'<text x="{X(i):.1f}" y="{h-8}" class="ax" text-anchor="middle">{esc(x)}</text>')
    for si, s in enumerate(series):
        col = [C_HW, C_AN][si]
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(s) if v is not None)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>')
        for i, v in enumerate(s):
            if v is not None: out.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" fill="{col}" stroke="var(--bg)" stroke-width="2"><title>{esc(names[si])} {esc(xs[i])}：{esc(fmt(v))}</title></circle>')
    out.append("</svg>")
    leg = "".join(f'<span class="lg"><i style="background:{[C_HW, C_AN][i]}"></i>{esc(n)}</span>' for i, n in enumerate(names)) if len(series) > 1 else ""
    return f'<div class="legend">{leg}</div>' + "".join(out)

# ---------------- HTML 片段 ----------------
# 判断配色（用户 11-09）：好 = 红（up）、坏 = 绿（dn）、中性 = 黑；只给先行句里的判断短语上色
import re as _re2
PAINT = [  # (短语, 颜色)；带 \d 的按正则，其余按字面
 (r"ARPC 比周年高 \d+%，三周没掉", "up"), (r"大盘真涨了：ARPU 比节前趋势高 \d+%", "up"), ("没抢走平时的收入", "up"),
 ("三段收入都没掉", "up"), ("超R 没多花", "dn"), (r"比周年开箱首轮少 \d+%", "dn"), ("买的人更多了", "up"), ("深度变差", "dn"),
 ("买的人不少", "up"), ("花得少", "dn"), (r"比周年弹珠多 \d+%，也比再开一轮福箱强", "up"), ("每天收得比周年快", "up"),
 ("砍信物投放有效，没伤付费", "up"), ("累充私密皮没拉动超R", "dn"), ("预购直购主城皮有效", "up"), ("扭蛋偏弱", "dn"),
 (r"\d+ 条达到", "up"), ("没做到的都是超R 花得不够多", "dn"),
 ("万圣三周都很稳", "up"), ("节日部分也是万圣更高，第三周没塌", "up"), ("万圣三周的 ARPU 都比周年最高的一周还高", "up"),
 ("节日还是明显带动了收入", "up"), ("少掉的钱主要在超R，其次是中R", "dn"), ("比挖孔多花一点", "up"),
 ("超R、大R 都翻了一倍多", "up"), ("猜酒杯关卡送的信物太多", "dn"), ("送的信物少了一半", "up"),
 ("得主就是冲榜那批人，不是被累充拉来的", "dn"), ("直售外显卖得动", "up"), ("各个 R 级都是预购比寻宝收得多", "up")]
def paint(t):
    for pat, c in PAINT: t = _re2.sub(pat if r"\d" in pat else _re2.escape(pat), lambda mm: f'<span class="{c}">{mm.group(0)}</span>', t)
    return t
def big(t, lead=None): return f'<div class="big">' + (f'<div class="lead">{paint(lead)}</div>' if lead else '') + f'{t}</div>'
def small(t, lead=None): return f'<div class="small">' + (f'<div class="lead">{paint(lead)}</div>' if lead else '') + f'{t}</div>'
def note(t): return f'<div class="note">{t}</div>'
def table(head, rows, cls=""):
    return (f'<table class="{cls}"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")
_tab_id = [0]
def tabs(views):
    _tab_id[0] += 1; k = _tab_id[0]
    btn = "".join(f'<button class="cap{" on" if i == 0 else ""}" onclick="sw({k},{i},this)">{esc(n)}</button>' for i, (n, _) in enumerate(views))
    body = "".join(f'<div class="view v{k}" style="display:{"block" if i == 0 else "none"}">{c}</div>' for i, (_, c) in enumerate(views))
    return f'<div class="caps">{btn}</div>{body}'
def src(a, b, c): return note(f"来源：①{a} ②{b} ③{c}")
def tri(h): return [usd(h["rev"]), f'{h["buyers"]:,}', pct(h["rate"]), usd(h["arpu"], 2), usd(h["arppu"])]

S = []
# ---- 头部 ----
S.append(f"""<header><h1>X3 万圣节整体回归</h1><div class="sub">2026-10-16 ~ 11-07 · 22 天三段（福箱 10 + 猜酒杯 5 + 弹珠 7）· 万圣 W1 102 服清单（10-19 合服后 82 个实例服）vs 周年 96 服 · 跑数 2026-11-09 · <b>FINAL</b></div><nav class="note">跳转：<a href="#s1">整体</a> · <a href="#s2">分段分R</a> · <a href="#s3">三段主玩法</a> · <a href="#s4">大富翁</a> · <a href="#s5">外显</a> · <a href="#s6">货架</a> · <a href="#s7">设计对账</a> · <a href="#s9">下期建议</a></nav></header>""")
S.append(big(f"🔒 一句话：<b class='up'>有提高。</b>节日期 ARPC <b>{usd(R['arpc_hw'],1)} vs 周年 {usd(R['arpc_an'],1)}（{pct(R['arpc_lift'],1,True)}）</b>，而且是净增、没挤掉非节日收入（<a href='#s1'>详见 1</a>）。"
             f"<br><span class='dn'>没做到的：超R 花得不够多</span>（福箱顶端、$800 私密皮）。下期方向：<b>新外显走新付费点</b>（<a href='#s7'>详见 7</a>）。"))
S.append(f"""<div class="kpis">
<div class="kpi"><div class="k">节日收入（22 天）</div><div class="v">{usd(R['fest_rev'])}</div><div class="d">10-08 粗估 $160k~215k <b class='up'>✔ 超上沿</b></div></div>
<div class="kpi"><div class="k">节日占大盘</div><div class="v">{pct(R['share'])}</div><div class="d">周年 {pct(R['a_share'])}（9 月目标 30%）</div></div>
<div class="kpi"><div class="k">🔒 节日期 ARPC</div><div class="v">{usd(R['arpc_hw'],1)}</div><div class="d">周年 {usd(R['arpc_an'],1)} · {pct(R['arpc_lift'],1,True)}</div></div>
<div class="kpi"><div class="k">大盘 ARPU vs 趋势</div><div class="v">{pct(R['arpu_eff'],0,True)}</div><div class="d">周年同口径 +19%（p&lt;0.001）</div></div></div>""")

# ---- 1 整体 ----
arpc_tab = table(["", "节日期 ARPC", "节日部分", "非节日", "其中海妖", "周均付费人数", "W1 / W2 / W3 / W4"],
                 [[f"{fn}（{v['n_servers']} 服）", usd(v["arpc"], 1), usd(v["fest"], 1), usd(v["nonfest"], 1), usd(v["siren"], 1), f"{v['payers']:,.0f}",
                   " / ".join(usd(x["arpc"], 1) for x in v["weeks"])] for sn in ("第一批", "交集服") for fn, v in af[sn].items() if fn in ("周年", "万圣")])
L1 = f1["lift"]
w_chart = bars(["W1", "W2", "W3", "W4"], [[x["fest"] for x in hw_w] + [None], [x["fest"] for x in an_w]], ["万圣 节日部分 ARPC", "周年 节日部分 ARPC"])
w_chart2 = bars(["W1", "W2", "W3", "W4"], [[x["arpc"] for x in hw_w] + [None], [x["arpc"] for x in an_w]], ["万圣 ARPC", "周年 ARPC"])
wk = gt["arpu"]["weekly"]
arpu_chart = line([w["start"][5:] for w in wk], [[w["arpu"] for w in wk]], ["102 服周均 ARPU"], fmt=lambda v: f"${v:.2f}",
                  shade=[(5, 9.43, "周年"), (11, 13.86, "万圣")])
its_rows = []
NM = {"arpu": "ARPU（流水/DAU）", "payrate": "付费率", "arppu": "ARPPU", "dau": "DAU", "rev": "大盘流水", "nonfest": "非节日流水"}
for y in ("arpu", "payrate", "arppu", "dau", "rev", "nonfest"):
    o = its[y]["+海妖上新期"]; b = its[y]["基础"]
    its_rows.append([NM[y], pct(o["trend_weekly"], 1, True), f'{pct(o["anniv"]["eff"],1,True)}（p={o["anniv"]["p"]:.3f}）',
                     f'<b>{pct(o["hw"]["eff"],1,True)}</b> [{pct(o["hw"]["ci"][0],0,True)}, {pct(o["hw"]["ci"][1],0,True)}]（p={o["hw"]["p"]:.3f}）',
                     f'{pct(b["hw"]["eff"],1,True)}（p={b["hw"]["p"]:.3f}）', f'{pct(o["hpost"]["eff"],1,True)}（p={o["hpost"]["p"]:.3f}）'])
crow = sorted(cw.items(), key=lambda kv: kv[1]["diff"])
crow_tab = table(["大类（dim_iap）", "节前 W-2", "节前 W-1", "万圣三周平均", "差 vs 两周", "差 vs W-1（纯空窗）", "万圣 W1/W2/W3"],
                 [[esc(t), usd(v["pre_weeks"][0], 2), usd(v["pre_weeks"][1], 2), usd(v["fest"], 2), f'{v["diff"]:+.2f}', f'{v["diff1"]:+.2f}', " / ".join(f"{x:.2f}" for x in v["weeks"])] for t, v in crow])
S.append(f"""<section id="s1"><h2>1 · 整体：ARPC、大盘、挤压</h2>
{big(lead=f"ARPC 比周年高 {pct(R['arpc_lift'],0)}，三周没掉。", t=f"🔒 节日期 ARPC {usd(R['arpc_hw'],1)} vs 周年 {usd(R['arpc_an'],1)} = <b>{pct(R['arpc_lift'],1,True)}</b>（交集 94 服 {pct(R['arpc_lift_common'],1,True)}；只比周年前 3 周 {pct(R['arpc_lift_3w'],1,True)}）。节日部分 {pct(L1['fest'],1,True)}、非节日 {pct(L1['nonfest'],1,True)}，两头都高；而且三周没有掉（W1/W2/W3 {pct(L1['w1'],1,True)} / {pct(L1['w2'],1,True)} / {pct(L1['w3'],1,True)}），周年是 W3 起掉。")}
{tabs([("ARPC 周对比", w_chart2 + small(lead="万圣三周都很稳，周年后两周掉了。", t=f"万圣三周 ARPC {' / '.join(usd(x['arpc'],1) for x in hw_w)}，几乎是平的；周年 W3、W4 掉到 $97.6 / $94.7。增长 = ARPPU×付费率×盘子：周均付费人数 万圣 {f1['万圣']['payers']:,.0f} vs 周年 {f1['周年']['payers']:,.0f}（盘子 -13%，导量在降），涨的是每个付费玩家花的钱。")),
       ("节日部分 ARPC", w_chart + small(lead="节日部分也是万圣更高，第三周没塌。", t=f"节日部分 ARPC：万圣 {' / '.join(usd(x['fest'],1) for x in hw_w)} vs 周年 {' / '.join(usd(x['fest'],1) for x in an_w)}。万圣 W2（猜酒杯 + 大富翁 P2/P3 + 哈妮/露娜典藏 + 福箱收尾）最高；周年 W3 开箱复开那周掉到 $24.8，万圣不复开、改弹珠后 W3 仍有 $32.0。")),
       ("明细表", arpc_tab)])}
{note("ARPC = 每周流水 ÷ 每周去重付费人数；万圣按放行时刻 10-16 15:46 起每 7 天切 3 整周，周年 09-04 08:00 起 4 周；节日期 ARPC = 各周平均。分母 = 该周该服段全游戏付费人数。")}
<h3>大盘：ARPU 和中断时间序列</h3>
{big(lead=f"大盘真涨了：ARPU 比节前趋势高 {pct(R['arpu_eff'],0)}。", t=f"万圣期 ARPU 比趋势高 <b>{pct(R['arpu_eff'],0,True)}</b>（95% CI {pct(its['arpu']['+海妖上新期']['hw']['ci'][0],0,True)}~{pct(its['arpu']['+海妖上新期']['hw']['ci'][1],0,True)}，p&lt;0.001），拆开看付费率 {pct(R['payrate_eff'],0,True)}、ARPPU {pct(R['arppu_eff'],0,True)} 都显著；周年同模型只有 ARPU +19%。非节日流水 {pct(R['nonfest_eff'],1,True)}（p={R['nonfest_p']:.2f}）= <b>没被挤掉</b>，周年是 -36% 显著替代。DAU 仍按每周约 {pct(R['dau_trend'],0)} 在掉，节日拉不动。")}
{tabs([("周 ARPU 走势", arpu_chart + small(lead="万圣三周的 ARPU 都比周年最高的一周还高。", t="周均 ARPU（流水 ÷ 日均 DAU ÷ 天数）：周年期 $2.58→$3.25、节后空窗 10-09 周跌到 $2.45；万圣三周 $3.70 / $3.70 / $3.68，比周年最高周还高约 14%，并且没有周年那样的逐周下滑。")),
       ("ITS 系数表", table(["指标", "趋势/周", "周年期效应", "万圣期效应（+海妖上新期）", "万圣（基础模型）", "万圣节后 2 天"], its_rows) +
        small(lead="扣掉海妖新品的影响，节日还是明显带动了收入。", t="「+海妖上新期」模型把斯库拉（08-20~09-03）和塞德娜（10-16~10-22）上新单独吸收，万圣首周的塞德娜不会算进节日效应。万圣节后只有 11-07~08 两天，节后系数仅参考（11-07 起有没有黑五预热 / 新品未核）。"))])}
{note("样本 = 102 服清单逐日（UTC 日）08-01~11-08；log(y) ~ 趋势 + 星期几 + 马戏期 + 周年期 + 周年节后 + 万圣期 + 万圣节后 [+ 海妖上新期]，Newey-West(7)。DAU = ods_user_login 当日去重；付费率 = 当日付费人数 ÷ DAU，ARPPU = 当日流水 ÷ 当日付费人数。")}
<h3>挤压：对比节前两周</h3>
{big(lead="没抢走平时的收入（周年抢走的是现在的约 5 倍）。", t=f"每个付费玩家每周：节日包 +{usd(R['crowd_fest'],1)}，非节日合计 {R['crowd_nonfest']:+.1f}（对纯空窗 W-1 {R['crowd_nonfest1']:+.1f}）。<b>挤压只有周年的约 1/6~1/4</b>（周年 -$29.5 : +$29.1）。被挤的主要是英雄系 {R['crowd_hero']:+.1f}、综合包；海妖因塞德娜上新反而 +{R['crowd_siren']:.1f}。")}
{tabs([("分大类表", crow_tab)])}
{note("ARPC 口径同上，周块按 10-16 15:46 对齐；W-2（10-02~10-09）含周年尾巴，周年节日包单列 ☆；★万圣节日包在节前的 $1.8 是跨节日复用包（存钱罐 / 许愿池 / 罗盘连锁 / 抽奖券）的常驻成交。")}
{src("周年整体回归 口径统一 §7-§8（ARPC / ITS / 挤压三套口径照搬）", "dev_festival@2d03ca25132 ActvOnline 100614 白名单（剔非节日包）", "compute_arpc_final.py / compute_arpu.py / compute_crowd2w.py，跑数 2026-11-09")}
</section>""")

# ---- 2 分段总览 + 分R ----
seg_rows = []
for k, lab, d in (("S1", "S1 福箱·夜玫瑰", 10), ("S2", "S2 猜酒杯", 5), ("S3", "S3 弹珠·阿迪娜", 7)):
    r = ph[k]; seg_rows.append([lab, f"{d} 天", usd(r["frev"]), usd(r["frev"] / d), f'{r["fbuyers"]:,}', f'{r["payers"]:,}', pct(r["fbuyers"] / r["payers"]), usd(r["frev"] / r["payers"], 2), usd(r["frev"] / r["fbuyers"]), pct(r["frev"] / r["rev"])])
seg_rows.append(["全节", "22 天", usd(tot["frev"]), usd(tot["frev"] / 22), f'{tot["fbuyers"]:,}', f'{tot["payers"]:,}', pct(tot["fbuyers"] / tot["payers"]), usd(tot["frev"] / tot["payers"], 2), usd(tot["frev"] / tot["fbuyers"]), pct(tot["frev"] / tot["rev"])])
arow = []
for k, lab, d in (("P1", "P1 开箱首轮", 10), ("P2", "P2 弹珠", 7), ("P3", "P3 开箱复开", 7), ("P4", "P4 挖孔/寻宝", 7)):
    r = aph[k]; arow.append([lab, f"{d} 天", usd(r["frev"]), usd(r["frev"] / d), f'{r["fbuyers"]:,}', f'{r["payers"]:,}', pct(r["fbuyers"] / r["payers"]), usd(r["frev"] / r["payers"], 2), usd(r["frev"] / r["fbuyers"]), pct(r["frev"] / r["rev"])])
HEAD = ["段", "天数", "节日收入", "日均", "节日买家", "付费人数（分母）", "付费率", "付费玩家 ARPU", "ARPPU", "节日占比"]
nt = lrow(HWC["节日整体(全节)"]["rows"])
r_rows = []
for rb in RB + ["非R"]:
    h = lstats(HWC["节日整体(全节)"]["rows"], rb)
    r_rows.append([rb, f'{h["payers"]:,}', f'{h["buyers"]:,}', pct(h["rate"]), usd(h["rev"]), pct(h["rev"] / nt["rev"]), usd(h["arpu"], 2), usd(h["arppu"]),
                   f'{usd(pbr[rb]["p50"])} / {usd(pbr[rb]["p50"]/22,1)}', f'{usd(apbr[rb]["p50"])} / {usd(apbr[rb]["p50"]/31,1)}'])
S.append(f"""<section id="s2"><h2>2 · 分段与分 R</h2>
{big(lead="三段收入都没掉；超R 没多花，多出来的钱来自大R / 中R。", t=f"三段节日日均：福箱 {usd(ph['S1']['frev']/10)} → 猜酒杯 {usd(ph['S2']['frev']/5)} → 弹珠 {usd(ph['S3']['frev']/7)}，中段没有塌（周年开箱复开段日均比首轮 -56%）。超R 每天节日花费中位 {usd(pbr['超R']['p50']/22,1)}，和周年 {usd(apbr['超R']['p50']/31,1)} 基本一样 —— <b>超R 没有花得更多，ARPC 的增量主要来自大R / 中R</b>。")}
{tabs([("万圣三段", table(HEAD, seg_rows)), ("周年四期（对照）", table(HEAD, arow)),
       ("分 R（全节）", table(["R级", "全游戏付费人数", "节日买家", "付费率", "节日收入", "收入占比", "付费玩家 ARPU", "ARPPU", "节日花费中位 / 每天（万圣 22 天）", "周年中位 / 每天（31 天）"], r_rows) +
        small(lead="超R、大R 几乎都买了，差别在每天花多少。", t="超R、大R 的节日买家覆盖率都在 85% 以上，宽度到顶；差别在每天花多少。大R 中位每天 $11.2 vs 周年 $6.9（+62%），中R $2.3 vs $1.6，超R 持平。合计 = 5 档相加 = 全节付费 2,844 人。"))])}
{note("窗口（北京）：S1 10-16 08:00→10-26 08:00 / S2 10-26 08:00→10-31 08:00 / S3 10-31 08:00→11-07 08:00；全节 10-16 08:00→11-07 08:00。周年对照 P1 09-04→09-14 / P2 →09-21 / P3 →09-28 / P4 →10-05（各 08:00）。服段：万圣 102 服清单 vs 周年 96 服。分母 = 该段 / 全节该服段全游戏付费人数（表中「付费人数（分母）」列；分 R 表为该 R 级付费人数）；R 级 = 10-15 快照，快照里没有的按累充兜底；「非R」= 快照里档位为非R、但节日期付过费的玩家。三段之间天数不同，跨段比日均和付费玩家 ARPU，不比期间付费率。S2/S3 服数 82 是合服后实例服。")}
{src("周年整体回归 gt.json phase / gradient.json", "日报模块映射 HW_OVERRIDE + 本案线归属 mod_line", "compute.py / compute_line_r.py / compute_gradient.py")}
</section>""")

# ---- 3 三段主玩法 ----
def seg_section(key, title, hname, verdict, extra_small, mods_note, alt=None, lead=None, small_lead=None):
    h, a, dh, da, alab = seg[key]
    case = {"福箱": ("福箱·夜玫瑰(S1)", "开箱首轮"), "猜酒杯": ("猜酒杯(S2)", "挖孔"), "弹珠": ("弹珠·阿迪娜(S3)", "弹珠")}[key]
    hw_w0, an_w0 = HWC[case[0]]["window"], ANC[case[1]]["window"]
    wl = lambda w: f"{w[0][5:16]}→{w[1][5:16]}"
    comp = table(["", "窗口（北京）", "服段", "天数", "收入", "日均", "买家", "付费人数（分母）", "付费率", "付费玩家 ARPU", "折 7 天 ARPU", "ARPPU"],
                 [[f"万圣 {hname}", wl(hw_w0), "102 服清单", dh] + [usd(h["rev"]), usd(h["rev"] / dh), f'{h["buyers"]:,}', f'{h["payers"]:,}', pct(h["rate"]), usd(h["arpu"], 2), usd(h["arpu"] / dh * 7, 2), usd(h["arppu"])],
                  [alab, wl(an_w0), "周年 96 服", da] + [usd(a["rev"]), usd(a["rev"] / da), f'{a["buyers"]:,}', f'{a["payers"]:,}', pct(a["rate"]), usd(a["arpu"], 2), usd(a["arpu"] / da * 7, 2), usd(a["arppu"])]])
    if alt:  # (周年 line_r case 名, 标签, 天数, 小结)
        ac = ANC[alt[0]]; x = lstats(ac["rows"]); comp = comp.replace("</tbody>", "<tr>" + "".join(f"<td>{c}</td>" for c in [alt[1], wl(ac["window"]), "周年 96 服", alt[2], usd(x["rev"]), usd(x["rev"] / alt[2]), f'{x["buyers"]:,}', f'{x["payers"]:,}', pct(x["rate"]), usd(x["arpu"], 2), usd(x["arpu"] / alt[2] * 7, 2), usd(x["arppu"])]) + "</tr></tbody>", 1)
    rt = rtable(HWC[case[0]]["rows"], ANC[case[1]]["rows"], dh, da)
    rtab = table(["R级", "万圣 收入", "万圣 买家/分母", "万圣 付费率", "万圣 ARPPU", "万圣 折7天ARPU", f"{alab.split('（')[0]} 收入", "买家/分母", "付费率", "ARPPU", "折7天ARPU"],
                 [[rb, usd(h["rev"]), f'{h["buyers"]}/{h["payers"]}', pct(h["rate"]), usd(h["arppu"]), usd(hw7, 2), usd(a["rev"]), f'{a["buyers"]}/{a["payers"]}', pct(a["rate"]), usd(a["arppu"]), usd(an7, 2)] for rb, h, a, hw7, an7 in rt])
    ch = bars(RB, [[x[3] for x in rt[:4]], [x[4] for x in rt[:4]]], [f"万圣{key}", alab.split("（")[0]], fmt=lambda v: usd(v, 1))
    mods = [r for r in mod_rows if gt["mod_line"][r["md"]] == {"福箱": "福箱线", "猜酒杯": "猜酒杯线", "弹珠": "弹珠线"}[key]]
    mt = table(["模块", "自身窗口", "收入", "买家", "窗口付费人数", "付费率", "付费玩家 ARPU", "ARPPU", "单人最高"],
               [[esc(r["md"]), f'{r["f"][5:]}~{r["l"][5:]}', usd(r["rev"]), r["u"], f'{r["payers"]:,}', pct(r["payrate"]), usd(r["arpu"], 2), usd(r["arppu"]), usd(mall[r["md"]]["maxu"])] for r in mods])
    vt = [("vs 周年同位", comp), ("分 R 折 7 天 ARPU", ch + small(extra_small, small_lead)), ("分 R 明细", rtab)]
    if alt:
        art = rtable(HWC[case[0]]["rows"], ANC[alt[0]]["rows"], dh, alt[2]); an = alt[1].split("（")[0]
        ch3 = bars(RB, [[x[3] for x in rt[:4]], [x[4] for x in art[:4]], [x[4] for x in rt[:4]]], [f"万圣{key}", an, alab.split("（")[0]], fmt=lambda v: usd(v, 1))
        rtab2 = table(["R级", "万圣 收入", "万圣 买家/分母", "万圣 付费率", "万圣 ARPPU", "万圣 折7天ARPU", f"{an} 收入", "买家/分母", "付费率", "ARPPU", "折7天ARPU", "万圣 vs 它"],
                      [[rb, usd(h["rev"]), f'{h["buyers"]}/{h["payers"]}', pct(h["rate"]), usd(h["arppu"]), usd(hw7, 2), usd(a["rev"]), f'{a["buyers"]}/{a["payers"]}', pct(a["rate"]), usd(a["arppu"]), usd(an7, 2), pct(hw7 / an7 - 1, 0, True) if an7 else "-"] for rb, h, a, hw7, an7 in art])
        vt.append((f"vs {an}", ch3 + small(alt[3], "超R 还是更爱开箱，大R / 中R 更爱弹珠。") + rtab2))
    return f"""<h3>{title}</h3>{big(verdict, lead)}
{tabs(vt + [("模块拆分（自身窗口）", mt + note(mods_note))])}
{note(f"窗口：万圣 {wl(hw_w0)}（{dh} 天）vs {alab}：{wl(an_w0)}（{da} 天）。服段：万圣 102 服清单 vs 周年 96 服（服数不同，只比率指标；绝对值看日均）。分母 = 该段该服段全游戏付费人数（分 R 表为该 R 级付费人数，R 级 = 该段开始前一天快照）；分 R 表 5 档（含非R）相加 = 合计行；周年侧分母取周年案 line_r.json（剔测试号 2105947）" + ("，比第 2 章周年 P1 分期表（gt.json phase）少 1 人（2,756 vs 2,757）" if key == "福箱" else "") + "。模块拆分用模块自身窗口分母。折 7 天 ARPU = 付费玩家 ARPU ÷ 天数 × 7。" + (f"第二对照 {alt[1]}：{wl(ANC[alt[0]]['window'])}（{alt[2]} 天），周年 96 服，分母 / R 级同口径（快照 {ANC[alt[0]]['asof']}），福箱线 = 周年案 line_r.json 开箱复开包（比 10-26 福箱 FINAL 的池2 $26,636 少，那份按 UTC 日 + 94 服 + 含福箱 BP，口径不同不混用）。" if alt else "") + ("☠ 两边天数不同（5 天 vs 7 天），期间付费率偏向 7 天一侧，跨窗只比折 7 天 ARPU 和日均，付费率仅作参考。" if dh != da else ""))}"""
S.append('<section id="s3"><h2>3 · 三段主玩法</h2>' + note("本章服段：万圣 W1 102 服清单（10-19 后 82 实例服）vs 周年 96 服；各小节窗口见每节表内「窗口」列和节末注。"))
f_h, f_a = seg["福箱"][0], seg["福箱"][1]
S.append(seg_section("福箱", "S1 福箱·夜玫瑰（10 天）", "福箱线",
    f"福箱线 {usd(f_h['rev'])}，比周年开箱首轮 {usd(f_a['rev'])} 少 {pct(1-f_h['rev']/f_a['rev'],0)}；付费率 {pct(f_h['rate'])} 比周年 {pct(f_a['rate'])} 更宽，ARPPU {usd(f_h['arppu'])} vs {usd(f_a['arppu'])} 变浅。<b>买的人更多了，但深度变差</b>：福箱花 $1,500+ 的人 12→3（10-26 FINAL）。",
    "折 7 天 ARPU：超R 比周年首轮低 19%、中R 低 32%，大R 接近（-7%），小R 更高但基数小 ⇒ 少掉的钱主要在超R 顶端，其次是中R。本服榜前 3 送传说皮把门槛降到约 $400（目标 <b class='up'>✔</b>），但「更多服有人冲」没做到（有人过门槛的服占比 39.6%→33.3%）。",
    "通行证 / 钥匙锚点 / 连锁都从 10-16 15:46 放行起卖；单人最高 = 全节该模块单人累计花费。",
    small_lead="少掉的钱主要在超R，其次是中R。", lead=f"比周年开箱首轮少 {pct(1-f_h['rev']/f_a['rev'],0)}：买的人更多了，但深度变差。"))
c_h, c_a = seg["猜酒杯"][0], seg["猜酒杯"][1]
S.append(seg_section("猜酒杯", "S2 猜酒杯（5 天，新形式）", "猜酒杯线",
    f"猜酒杯线 5 天 {usd(c_h['rev'])}（日均 {usd(c_h['rev']/5)}），日均和周年挖孔 {usd(c_a['rev']/7)} 相当；付费率 {pct(c_h['rate'])}、ARPPU {usd(c_h['arppu'])}。<b>设计想补中段深度，实际是中等宽度、中等深度</b>：没到 P2 那种 $99.99 顶档占大头的形态（单人最高 {usd(mall['船长的酒窖(猜酒杯)']['maxu'])}）。",
    "折 7 天 ARPU：猜酒杯超R 和周年挖孔持平，大R 高 69%，合计高 37% ⇒ 比挖孔深，但超R 没被拉起来（单人最高才五百多美元）。第 50 关送赛米拉皮 16 人拿到（得主节日花费中位约 $1.6k，见外显付费面 README）。",
    "猜酒杯 10-21 曾暂下，10-26 重开；朗姆酒券锚点和通行证是 10-20 / 10-23 补进的包。",
    lead="和周年挖孔差不多：买的人不少，但花得少。", small_lead="比挖孔多花一点，但超R 没多花。"))
b_h, b_a = seg["弹珠"][0], seg["弹珠"][1]
S.append(seg_section("弹珠", "S3 弹珠·阿迪娜（7 天）", "弹珠线",
    f"弹珠线 {usd(b_h['rev'])} vs 周年弹珠 {usd(b_a['rev'])}（{pct(b_h['rev']/b_a['rev']-1,0,True)}，服更少还多）；付费率 {pct(b_h['rate'])} vs {pct(b_a['rate'])} 略窄，ARPPU {usd(b_h['arppu'])} vs {usd(b_a['arppu'])} 翻倍。<b>阿迪娜至尊进高价连锁 + 跨服榜，把弹珠从「拉宽」变成了能收钱的收尾段</b>。对照周年福箱第 2 期（开箱复开，同为「第二个大奖」、同 7 天）：弹珠 {usd(b_h['rev'])} vs {usd(box2['rev'])}，付费率 {pct(b_h['rate'])} vs {pct(box2['rate'])} 宽很多，付费玩家 ARPU {pct(R['弹珠_vs_box2_arpu'],0,True)}；<b>超R 仍偏开箱（{pct(R['弹珠_vs_box2_超R'],0,True)}），大R / 中R 明显偏弹珠（{pct(R['弹珠_vs_box2_大R'],0,True)} / {pct(R['弹珠_vs_box2_中R'],0,True)}）</b> ⇒ 第二大奖换弹珠这步是对的。",
    "折 7 天 ARPU：超R、大R 都是周年弹珠的约 2.2~2.3 倍，中R +34%，小R 持平略低。前两日快照里「超R 差在 $300+」的问题在全窗口里被收尾冲榜补上了一部分（跨服至尊榜 20 人）。",
    "星光集结含 820029 喝彩礼包（周年包复用，X3NEW-3985 补白名单）。阿迪娜弹弹乐锚点 130096-100 不在累充白名单里，买了不涨累充（配置问题，已在日报标注）。",
    alt=("开箱复开", "周年福箱第2期（开箱复开·柳柳池 7 天）", 7,
         f"弹珠 vs 周年福箱第 2 期，折 7 天 ARPU：超R {pct(R['弹珠_vs_box2_超R'],0,True)}（两边超R ARPPU 都约 $300，差在开箱超R 买的人更多：{pct(lstats(ANC['开箱复开']['rows'],'超R')['rate'],0)} vs {pct(lstats(HWC['弹珠·阿迪娜(S3)']['rows'],'超R')['rate'],0)}）；大R {pct(R['弹珠_vs_box2_大R'],0,True)}、中R {pct(R['弹珠_vs_box2_中R'],0,True)}，付费率都高约一半。和 11-02 前两日快照结论一致（超R 偏开箱、大R 以下偏弹珠），全窗口下合计弹珠反超 {pct(R['弹珠_vs_box2_arpu'],0,True)}。"),
    small_lead="超R、大R 都翻了一倍多。", lead=f"比周年弹珠多 {pct(b_h['rev']/b_a['rev']-1,0)}，也比再开一轮福箱强。"))
S.append(src("福箱 FINAL `X3_万圣_福箱对比周年两期_20261026`、弹珠前两日 `X3_万圣弹珠_前两日对比周年_20261102`、周年 line_r.json", "dev_festival@2d03ca25132 Pack / 日报 HW_OVERRIDE", "compute_line_r.py（各段开始前一天 R 级快照）/ compute_window.py") + "</section>")

# ---- 4 贯穿：大富翁 ----
mono_ch = bars(["P1", "P2", "P3", "P4"], [[r["rev"] / days(r["f"], r["l"]) for r in mono], [v / d for _, v, d in A_MONO]], ["万圣 大富翁线 日均", "周年 大富翁线 日均"], fmt=lambda v: usd(v))
mono_tab = table(["期", "窗口", "天", "收入", "日均", "买家", "窗口付费人数", "付费率", "付费玩家 ARPU", "ARPPU"],
                 [[esc(r["ph"]), f'{r["f"][5:]}~{r["l"][5:]}', days(r["f"], r["l"]), usd(r["rev"]), usd(r["rev"] / days(r["f"], r["l"])), r["u"], f'{r["payers"]:,}', pct(r["payrate"]), usd(r["arpu"], 2), usd(r["arppu"])] for r in mono])
amono_tab = table(["周年期", "窗口", "天", "收入", "日均", "买家", "窗口付费人数（分母）", "付费率", "付费玩家 ARPU", "ARPPU"],
                  [[r["ph"], f'{r["f"][5:]}~{r["l"][5:]}', days(r["f"], r["l"]), usd(r["rev"]), usd(r["rev"] / days(r["f"], r["l"])), r["u"], f'{r["payers"]:,}', pct(r["u"] / r["payers"]), usd(r["rev"] / r["payers"], 2), usd(r["rev"] / r["u"])] for r in gt["anniv_mono"]])
S.append(f"""<section id="s4"><h2>4 · 贯穿：大富翁 4 期</h2>
{big(lead="大富翁基本维持，每天收得比周年快。", t=f"大富翁线全节 {usd(R['mono_total'])}；4 期日均 {' / '.join(usd(r['rev']/days(r['f'],r['l'])) for r in mono)}，前三期都高于周年各期（周年 $3.2k~$4.4k / 天），P4 阿迪娜和弹珠收尾同期，回落到周年水平。付费率 27%~32%，和周年 27%~38% 同一水平；每期付费玩家 ARPU $10~12 也和周年（每期 7 天）相当，但万圣每期只有 4~5 天 ⇒ <b>每天收得更快，每期换英雄 + 纪念卡的「堆料」没有出现衰减</b>（达到目的）。")}
{tabs([("日均 vs 周年", mono_ch), ("万圣 4 期明细", mono_tab), ("周年 4 期（对照）", amono_tab)])}
{note("大富翁线 = 巡航通行证 + 成就礼包 + 抽奖券 + 罗盘连锁 + 存钱罐；期按北京 08:00 分界，分母 = 该期首末成交之间该服段全游戏付费人数（万圣 102 服清单 / 周年 96 服）。周年按其分期内大富翁线首末成交算窗口（P2 只开 5 天）。")}
{src("周年整体回归 README 大富翁四期 / gt.json mod_phase", "大富翁 4 期 AO 102811-102814（`X3_万圣大富翁4期`）", "compute_window.py mono_phase")}
<h3>砍英雄养成投放：大富翁 / 集市的万能传奇信物（周年 P0①）</h3>
{big(lead="砍信物投放有效，没伤付费。", t=f"砍的那几项（大富翁关卡 + 节日集市 + 节日礼包直给）每 $1 节日流水给的万能传奇信物 {R['h_cut_周年']:.2f} → <b>{R['h_cut_万圣']:.2f} 个</b>（目标 ≤0.4 <b class='up'>✔</b>）；英雄线挤压从周年每付费玩家每周 {R['h_crowd_an']:+.1f} 收窄到 <b>{R['crowd_hero']:+.1f}</b>；ARPC 照样 {pct(R['arpc_lift'],1,True)}，中R / 小R 节日付费率和周年同天数基本持平（{pct(R['h_mid_rate'],0)} vs {pct(R['h_mid_rate_a'],0)} / {pct(R['h_small_rate'],0)} vs {pct(R['h_small_rate_a'],0)}）⇒ 砍了没伤付费。"
     f"<br>☠ <b>新口子</b>：猜酒杯关卡奖新发了 {R['h_wine']:,} 个信物（≈ {R['h_wine']/HF['万圣']:.2f} 个/$），算上玩法关卡整体是 {R['h_all_万圣']:.2f} 个/$，反而比周年 {R['h_all_周年']:.2f} 高。下期新玩法的关卡奖也要按 0.4 锚线配。")}
{tabs([("52003 按渠道 · 每 $ 个数", table(["渠道", "周年 数量", "周年 每$", "万圣 数量", "万圣 每$", "这次砍没砍"],
        [[esc(c), f"{hq('周年', c):,}", f"{hq('周年', c)/HF['周年']:.3f}", f"{hq('万圣', c):,}", f"{hq('万圣', c)/HF['万圣']:.3f}", "✂ 砍" if c in CUT[:2] else ("新玩法，没按锚线配" if c == GAMEC else "—")]
         for c in CUT + [GAMEC, "参考·活动奖励（含大富翁阶段奖/累充，分不开）", "参考·邮件（榜奖等，模板混用）", "参考·BP", "其他（常驻等）"]])
        + small(lead="猜酒杯关卡送的信物太多。", t=f"玩法关卡明细：周年 挖孔 {HC['周年'][GAMEC]['detail'].get('dig_keys_reward',0):,} + 弹珠 {HC['周年'][GAMEC]['detail'].get('actv_marble_task_reward',0):,}；万圣 猜酒杯 {R['h_wine']:,} + 弹珠 {HC['万圣'][GAMEC]['detail'].get('actv_marble_task_reward',0):,}。大富翁阶段奖（MR !3067 全通 65→30）记在 activity_reward 里、和累充等分不开，只能看合计（每$ {hq('周年','参考·活动奖励（含大富翁阶段奖/累充，分不开）')/HF['周年']:.2f} → {hq('万圣','参考·活动奖励（含大富翁阶段奖/累充，分不开）')/HF['万圣']:.2f}）。")),
       ("大富翁每期：信物 ÷ 大富翁线流水", bars(["第1期", "第2期", "第3期", "第4期"], [[v for _, v in mono_hw_pd], [v for _, v in mono_an_pd]], ["万圣", "周年"], fmt=lambda v: f"{v:.2f}")
        + small(lead="大富翁按收入算，送的信物少了一半。", t=f"万圣 {' / '.join(f'{v:.2f}' for _, v in mono_hw_pd)} vs 周年 {' / '.join(f'{v:.2f}' for _, v in mono_an_pd)} 个/$：大约砍掉一半，但单看大富翁仍高于 0.4 锚线（锚线按全节日流水定，大富翁是主要发放点）。")),
       ("中小R 节日付费率", table(["R级", "万圣 节日买家/付费人数", "付费率", "周年前 22 天 节日买家/付费人数", "付费率"],
        [[rb, f"{_rt[rb]['fbuyers']}/{_rt[rb]['payers']}", pct(_rt[rb]['fbuyers']/_rt[rb]['payers']), f"{_a22[rb]['fbuyers']}/{_a22[rb]['payers']}", pct(_a22[rb]['fbuyers']/_a22[rb]['payers'])] for rb in RB]))])}
{note(f"窗口：周年 09-04 08:00→10-05 08:00（96 服）/ 万圣 10-16 08:00→11-07 08:00（102 服清单）；每 $ = 该渠道 52003 获得量 ÷ 全节节日流水（周年 {usd(HF['周年'])} / 万圣 {usd(HF['万圣'])}）。砍的项 = 周年方案 #1 大富翁阶段奖 / #2 罗盘供给（都体现在大富翁关卡 + 活动奖励）、#4 集市英雄兑换位。周年方案里的 0.61 只算大富翁 + 挖孔 + 集市 + 礼包，这里两节日用同一条 SQL 重算（周年 = {R['h_all_周年']:.2f}，含弹珠）。英雄系挤压口径同第 1 章（每付费玩家每周 vs 节前两周，剔节日包）。中小R 付费率分母 = 该 R 级全游戏付费人数，周年截前 22 天对齐天数，R 级 = 开始前一天快照。")}
{src("周年 `英雄ROI摊平/P0①_节日英雄养成ROI平衡方案_20261008.md`（方案 + 第四节验证标准）、`h_voyage.json`", "MR !3067 大富翁阶段奖 Reward 6 行", "compute_hero_roi.py（52003 渠道 / 大富翁每期 / 周年前 22 天分 R）")}
</section>""")

# ---- 5 外显 / 累充 ----
sk_rows = []
for aid, nm in gd["skin_names"].items():
    ch = [f'{r["reason_id"]}{(" " + r["reason_sub_id"]) if r["reason_sub_id"] else ""}：{r["u"]}' for r in gd["skins"] if r["asset_id"] == aid]
    sk_rows.append([esc(nm), aid, skins.get(aid, 0), esc("；".join(ch))])
pv = table(["", "超R", "大R", "中R", "小R", "合计"], [[n] + [priv[a].get(rb, 0) for rb in RB] + [skins.get(a, 0)] for n, a in (("夜玫瑰「玫瑰私语」挚礼 1 期", "Item_5304204"), ("阿迪娜「午夜猎痕」挚礼 2 期", "Item_5302205"))])
direct = [m for m in ("万圣魔女典藏(哈妮)", "亡灵花祭典藏(露娜)", "万圣预购", "万圣之约")]
dt = table(["直售外显", "收入", "买家", "全节付费人数（分母）", "付费率", "付费玩家 ARPU", "ARPPU"], [[esc(m), usd(mall[m]["rev"]), mall[m]["u"], f'{tot["payers"]:,}', pct(mall[m]["u"] / tot["payers"]), usd(mall[m]["rev"] / tot["payers"], 2), usd(mall[m]["rev"] / mall[m]["u"])] for m in direct])
pvt_rows = []
for rb in RB + ["非R", None]:
    a, b = pvrow(PV, rb), pvrow(TV, rb)
    pvt_rows.append([rb or "合计", usd(a["rev"]), f'{a["buyers"]}/{a["payers"]:,}', pct(a["rate"]), usd(a["arpu"], 2), usd(a["arppu"]), a["skin_payers"],
                     usd(b["rev"]), f'{b["buyers"]}/{b["payers"]:,}', pct(b["rate"]), usd(b["arpu"], 2), usd(b["arppu"]), b["skin_payers"]])
pvt_tab = table(["R级", "预购 收入", "买家/分母", "付费率", "付费玩家 ARPU", "ARPPU", "拿到皮", "寻宝 收入", "买家/分母", "付费率", "付费玩家 ARPU", "ARPPU", "拿到皮"], pvt_rows)
pvt_ch = bars(RB, [[pvrow(PV, rb)["arpu"] for rb in RB], [pvrow(TV, rb)["arpu"] for rb in RB]], ["万圣预购（直购 $99.99）", "周年寻宝（抽奖）"], fmt=lambda v: usd(v, 1))
S.append(f"""<section id="s5"><h2>5 · 外显：累充私密皮、直售、榜单</h2>
{big(lead="累充私密皮没拉动超R；预购直购主城皮有效。", t=f"节日总累充两档 $800 私密皮：夜玫瑰 {R['priv1']} 人、阿迪娜 {R['priv2']} 人，两档都拿 {gd['privskin_both'][0]['n']} 人。超R 达成率 {pct(R['priv1_sup_rate'],0)} / {pct(R['priv2_sup_rate'],0)}，<b>低于设计的约 45%</b>，第 2 期更低（弹珠段超R 节日花费集中在榜上）。直售外显 4 件合计 {usd(sum(mall[m]['rev'] for m in direct))}。<br><b>主城皮从抽奖改直购（预购）是有效的</b>：预购 {pv_t['buyers']} 份 {usd(pv_t['rev'])}，是周年寻宝（抽奖，内圈大奖 = 主城皮）整条线 {usd(tv_t['rev'])} 的 {R['pre_x']:.1f} 倍，每服每天 {usd(R['pre_ppd'],2)} vs {usd(R['tre_ppd'],2)}；拿到主城皮的 {pv_t['skin_payers']} 个付费玩家每人都付了 $99.99，寻宝只送出 {TV['skin_total']} 份、皮肤没变成购买理由。超R / 大R 付费玩家 ARPU 是寻宝的 {R['pre_x_超R']:.1f} / {R['pre_x_大R']:.1f} 倍。")}
{tabs([("私密皮得主 × R级", pv + small(lead="得主就是冲榜那批人，不是被累充拉来的。", t="R 级 = 10-15 快照；超R 达成率分母 = 全节节日期超R 付费人数 72。夜玫瑰期（10-16~10-26）正好压着福箱冲榜，得主大头是福箱本服榜那批人（10-26 FINAL：36 人里 35 人同时是本服榜前 3）；阿迪娜期超R 只 12 人。")),
       ("直售外显", dt + small(lead="直售外显卖得动，主要买家是头部。", t="哈妮 / 露娜典藏都是三档阶梯 $49.99，各有 20 余人买满三档（外显付费面 README）；预购和门头都是 $99.99 限购 1，预购买家 2/3 是超R/大R（预购 README，阶段性）。")),
       ("主城皮：预购 vs 周年寻宝", pvt_ch + small(lead="各个 R 级都是预购比寻宝收得多。", t=f"超R、大R 在主城皮上的付费玩家 ARPU 预购都明显更高；中R 也更高（{usd(pvrow(PV,'中R')['arpu'],2)} vs {usd(pvrow(TV,'中R')['arpu'],2)}）。寻宝付费率更高（{pct(tv_t['rate'])} vs {pct(pv_t['rate'])}）但都是 $5~25 的小额门票（ARPPU {usd(tv_t['arppu'])}）。☠ 两边窗口不同（预购 {PV['days']:.1f} 天 vs 寻宝 {TV['days']:.1f} 天），按每服每天看预购约 {R['pre_ppd']/R['tre_ppd']:.1f} 倍；预购 $99.99 包里另有钻石 50000 + 信物 30，不全是皮肤的钱。马戏寻宝（内圈狂欢剧场）三周 $5.9k / 36 人拿皮、11 人没花钱，同样是送出去的（主城皮投放对比 10-08 FINAL）。") + pvt_tab),
       ("全部外显获得", table(["外显", "道具", "获得人数", "渠道（reason：人数）"], sk_rows) + small(lead="至尊皮只给了榜前 20；月蚀猎装多出来的是补发。", t="月蚀猎装 igame 99999 的 108 人 = 11-07 弹珠本服榜 2033 漏发后的补发；至尊两件各 20 人 = 福箱 / 弹珠全服（跨服）榜前 20。"))])}
{note(f"主城皮对比：万圣预购 19400（南瓜灯岬 81001）窗口 = 审批放行 {PV['window'][0][5:16]} → {PV['window'][1][5:16]}，102 服清单，R 级 {PV['asof']} 快照；周年寻宝 = 寻宝豪礼 81341-349 + 门票特惠 81323-325 + 寻宝券锚点 130079-083（内圈大奖星辉蛋糕城 81157），{TV['window'][0][5:16]} → {TV['window'][1][5:16]}，周年 96 服，R 级 {TV['asof']} 快照。分母 = 窗口该服段全游戏付费人数；「拿到皮」= 窗口付费玩家里获得该主城皮的人（预购另有 {PV['skin_total']-pv_t['skin_payers']} 人从其他渠道拿到南瓜灯岬；寻宝共送出 {TV['skin_total']} 份，{TV['skin_total']-tv_t['skin_payers']} 人不在窗口付费玩家里）。每服每天：万圣按 82 实例服。")}
{note("获得 = ods_user_asset change_type='1'，102 服清单，10-16 08:00 起到 11-09 08:00（含补发）；人数按人去重。挚礼门槛 ActvTask Count 8000 = $800（10-12 由 $600 改，$20 档删除），累充白名单含部分非节日包，得主不一定节日花费 ≥$800。")}
{src("外显付费面 README（ID 清单）、累充超R转化 README", "ActvTask 65004/65002、Reward 66058/66056、Rank 2029-2033", "compute_gradient.py / compute_preorder.py")}
</section>""")

# ---- 6 货架 ----
shelf = [r for r in mod_rows if gt["mod_line"][r["md"]] == "货架"]
st = table(["模块", "段", "自身窗口", "收入", "买家", "窗口付费人数", "付费率", "付费玩家 ARPU", "ARPPU"],
           [[esc(r["md"]), r["ph"], f'{r["f"][5:]}~{r["l"][5:]}', usd(r["rev"]), r["u"], f'{r["payers"]:,}', pct(r["payrate"]), usd(r["arpu"], 2), usd(r["arppu"])] for r in shelf])
S.append(f"""<section id="s6"><h2>6 · 货架：每日礼包 / 限时抢购 / 许愿池 / 扭蛋</h2>
{big(lead="货架基本持平，扭蛋偏弱。", t=f"每日礼包 22 天 {usd(mall['万圣每日礼包']['rev'])}（周年 31 天 {usd(17540)}），段1 付费率 24% 最高、段2 只有 15%（提单排期 10-14 备注段2 内容是占位、同段1，最终上线内容未核）。许愿池 {usd(mall['许愿池']['rev'])}（只排了一次）；扭蛋只开一次 {usd(mall['万圣扭蛋机']['rev'])}，和周年两次合计 $5.8k 比也偏弱。")}
{tabs([("模块明细（自身窗口）", st)])}
{note("自身窗口 = 该模块在该段首末成交；分母 = 同窗 102 服清单全游戏付费人数。")}
{src("周年 gt.json mod_all（每日 $17.5k / 许愿池 $5.7k / 扭蛋 $5.8k）", "提单排期 103013 占位备注", "compute_window.py / compute_part.py")}
</section>""")

# ---- 7 设计对账 ----
s1d, s3d = ph["S1"]["frev"] / 10, ph["S3"]["frev"] / 7
OK, PART, MISS = "✅ 达到", "🟡 部分达到", "❌ 没达到"
# (#, 改动, 设计预期=拿什么判, 实际, 判定, 为什么 / 下期)
DESIGN = [
 ("2", "福箱删「5000 次累计送传说皮」→ 改「本服榜前 3 送传说皮」",
  "① 拿皮门槛降到约 $400；② 更多服有人冲（有人过门槛的服占比上升）",
  "① 2500~4999 次（约 $400）的人 9→21 ✅；② 有人过门槛的服 39.6%→33.3% ❌；福箱花到 ≥$400 的付费玩家占比 1.9%→1.6%，$1,500+ 12→3 人",
  PART, "门槛降了，但只是让本来要冲 5000 次的头部提前停手、少花钱，没把 $100~400 中段往上拉；102 服里只有 2 个服真有人抢名次。下期中段要给看得见的确定台阶（花到多少必得），别用排名。"),
 ("3", "新增节日总累充两期，各送 $800 私密皮",
  "超R 约 45% 能拿到（超R 付费标准额度）",
  f"夜玫瑰 {R['priv1']} 人 / 阿迪娜 {R['priv2']} 人；超R 达成 {pct(R['priv1_sup_rate'],0)} / {pct(R['priv2_sup_rate'],0)}",
  MISS, "两期都低于 45%，第 2 期还不到预期的四成。原因：新投放放进累充没意义——累充只是给本来就会花的人发奖（得主几乎全是福箱榜前 3），拉不出新付费；和「全节累充整体效果测不出」一致。用户 11-09 定：本轮放累充是让玩家先体验私密皮的过渡，私密皮会再上一轮，之后做进新付费点。"),
 ("4", "新增预购连锁（$99.99 主城 + 免费档）",
  "主城皮从抽奖（周年寻宝内圈大奖）改成直购，卖得比抽奖多",
  f"预购 {pv_t['buyers']} 份 {usd(pv_t['rev'])} vs 周年寻宝整条线 {usd(tv_t['rev'])}（{R['pre_x']:.1f} 倍，每服每天约 {R['pre_ppd']/R['tre_ppd']:.1f} 倍）；超R / 大R ARPU 是寻宝的 {R['pre_x_超R']:.1f} / {R['pre_x_大R']:.1f} 倍；拿到皮的付费玩家每人都付了 $99.99",
  OK, "有效：抽奖把皮肤送出去（寻宝 11 份），直购把皮肤变成了购买理由。短板是单档一次性（ARPPU 封顶 $100），下期可加档。"),
 ("5", "新增猜酒杯（段 2，5 天）",
  "补中段付费深度：参照周年 P2 弹珠 $99.99 顶档收入占 69% 那种形态",
  f"猜酒杯线 {usd(c_h['rev'])}，日均 ≈ 周年挖孔；付费率 {pct(c_h['rate'])} 不错，但 ARPPU 只有 {usd(c_h['arppu'])}（福箱 {usd(f_h['arppu'])} / 弹珠 {usd(b_h['arppu'])}），单人最高 {usd(mall['船长的酒窖(猜酒杯)']['maxu'])}",
  MISS, "宽度有了，设计要的深度没有：没有能直接花大钱的档，奖励卡在第 50 关。下期加高价直达档。"),
 ("6", "弹珠：阿迪娜至尊进高价连锁 + 本服/跨服榜；星光复用周年内容",
  "撑住收尾：弹珠线收入和深度高于周年弹珠",
  f"弹珠线 {usd(b_h['rev'])} vs 周年弹珠 {usd(b_a['rev'])}（{pct(b_h['rev']/b_a['rev']-1,0,True)}，服更少）；ARPPU {usd(b_h['arppu'])} vs {usd(b_a['arppu'])}；比周年福箱第 2 期（开箱复开）付费玩家 ARPU {pct(R['弹珠_vs_box2_arpu'],0,True)}（超R {pct(R['弹珠_vs_box2_超R'],0,True)}）",
  OK, "高价连锁 + 跨服榜把弹珠从拉宽变成了能收钱的段。短板是本服榜 2033 漏发（已补发）。"),
 ("7", "大富翁 4 期（5/5/4/5 天），每期一英雄 + 纪念卡；典藏阶梯同窗",
  "贯穿收入稳定、每期不衰减，日均不低于周年各期",
  f"4 期日均 {' / '.join(usd(r['rev']/days(r['f'],r['l'])) for r in mono)}（周年各期 $3.2k~$4.4k）；付费率 27%~32%",
  OK, "前三期都高于周年，P4 回落到周年水平（和弹珠收尾同期被分流，未验证）。每期换英雄的堆料没衰减。"),
 ("8", "砍大富翁 / 集市的万能传奇信物投放（周年 P0① 英雄养成 ROI 摊平：大富翁阶段奖全通 65→30、罗盘按周年后两周量配、集市英雄兑换位减半）",
  "① 英雄线挤压比周年（每付费玩家每周 -$8.9）收窄；② 节日给的信物每 $1 ≤0.4 个；③ ARPC 不掉；④ 中小R 节日付费率不降",
  f"① {R['h_crowd_an']:+.1f} → {R['crowd_hero']:+.1f} ✅；② 砍的几项 {R['h_cut_周年']:.2f} → {R['h_cut_万圣']:.2f} ✅（大富翁信物 {hq('周年','大富翁关卡'):,} → {hq('万圣','大富翁关卡'):,}）；③ ARPC {pct(R['arpc_lift'],1,True)} ✅；④ 中R {pct(R['h_mid_rate'],0)} vs {pct(R['h_mid_rate_a'],0)}、小R {pct(R['h_small_rate'],0)} vs {pct(R['h_small_rate_a'],0)} ✅",
  OK, f"有效：砍了没伤付费，英雄线挤压收窄约一半。漏口是新玩法：猜酒杯关卡奖新发 {R['h_wine']:,} 个信物，算上它整体 {R['h_all_万圣']:.2f} 个/$ 反而高于周年。下期新玩法关卡奖也按 0.4 锚线配。"),
 ("10", "整节收入粗估 $160k~215k",
  "节日收入落在粗估区间内",
  f"{usd(R['fest_rev'])}",
  OK, "超过上沿约 3%。"),
]
DESIGN = [(str(i + 1),) + d[1:] for i, d in enumerate(DESIGN)]  # 11-09 用户删：节奏 3 段（节日本身强弱问题）/ 砍弱模块 / 门头酒馆
cnt = {k: sum(1 for d in DESIGN if d[4] == k) for k in (OK, PART, MISS)}
R["design_cnt"] = [cnt[OK], cnt[PART], cnt[MISS]]
def _mark(t):  # 表内 ✅/❌ 换成按配色的 ✔/✘（好红坏绿）
    return t.replace("✅", '<b class="up">✔</b>').replace("❌", '<b class="dn">✘</b>')
def _cell(v):
    c = {"✅": "var(--up)", "🟡": "var(--text)", "❌": "var(--dn)", "⛔": "var(--dn)"}[v[0]]
    return f'<b style="color:{c};white-space:nowrap">{v.split(" ", 1)[1]}</b>'
S.append(f"""<section id="s7"><h2>7 · 设计对账（用户 11-09 确认的改动）</h2>
{big(lead=f"{len(DESIGN)} 条里 {cnt[OK]} 条达到；没做到的都是超R 花得不够多。", t=f"{len(DESIGN)} 条里 <b>{cnt[OK]} 条达到</b>（弹珠收尾、大富翁、砍信物投放、预购卖主城皮、收入超粗估）、<b>{cnt[PART]} 条部分达到</b>（福箱本服榜）、<b>{cnt[MISS]} 条没达到</b>（$800 私密皮超R 达成率、猜酒杯拉深度）。"
     f"<br><b>结论（用户 11-09 定）</b>：① 新投放放进累充没意义，要新开付费点——私密皮本轮放累充是过渡体验，会再上一轮，之后做进新付费点；② 第二期上新形式 + 延缓衰减有一定效果，但有限；③ 老的大富翁效果基本维持；④ <b>主要付费增长方向 = 新的外显付费点</b>（预购主城皮直购 vs 抽奖 {R['pre_x']:.1f} 倍就是例子）。")}
{table(["#", "改动（vs 周年）", "设计预期（拿什么判）", "实际", "达到了吗", "为什么 / 下期怎么办"], [[d[0], d[1], d[2], _mark(d[3]), _cell(d[4]), d[5]] for d in DESIGN], "wrap dz")}
{note("判定规则：预期有数字的按数字判（全过 = 达到，过一半 = 部分，没过 = 没达到）。3 段 vs 4 段的节奏不列入对账（用户 11-09：段数多少是节日本身强弱问题，不是设计改动的效果）。")}
{src("万圣三周排期与评估_20261008 / 排期变更通知_20261010 / iGame 提单排期_20261014；福箱 FINAL 10-26（门槛 / 过线服占比）", "ActvOnline / ActvTask / Rank 配置", "compute_part.py 参与口径 + 各模块数")}
</section>""")

# ---- 8 待补 / 建议 / 附录 ----
S.append(f"""<section id="s9"><h2>8 · 下期建议</h2>
{table(["优先级", "建议", "依据"], [
 ["P0", "第二个大奖继续走弹珠（高价连锁 + 跨服榜），不再开一轮福箱", f"弹珠线 ARPPU 是周年弹珠的约 2 倍，付费玩家 ARPU 比周年福箱第 2 期 {pct(R['弹珠_vs_box2_arpu'],0,True)}（超R 仍偏开箱 {pct(R['弹珠_vs_box2_超R'],0,True)}）"],
 ["P0", "超R 顶端补去处：福箱段加 $1,500+ 的目标（如全服榜前 20 至尊皮之外再给一档累计开箱大奖）", "福箱 $1,500+ 人数 12→3；超R 每天花费中位和周年持平，增量全在大R/中R"],
 ["P0", "主要增长方向 = 新开外显付费点：新外显走直购 / 新付费点，不塞进累充或抽奖", f"预购主城皮直购 {usd(pv_t['rev'])} = 周年寻宝抽主城皮 {R['pre_x']:.1f} 倍；累充 $800 私密皮超R 达成 {pct(R['priv1_sup_rate'],0)} / {pct(R['priv2_sup_rate'],0)}，拉不出新付费"],
 ["P1", "新玩法关卡奖的万能传奇信物按 0.4 个/$ 锚线配（砍大富翁 / 集市的做法保留）", f"猜酒杯关卡奖新发 {R['h_wine']:,} 个，整体 {R['h_all_万圣']:.2f} 个/$ 高于周年；砍的几项已降到 {R['h_cut_万圣']:.2f}"],
 ["P1", "私密皮再上一轮（本轮累充是过渡体验），之后做进新付费点", "用户 11-09 定"],
 ["P1", "中段新形式（猜酒杯）加高价档 / 关卡大奖要可付费直达，别只靠 50 关", f"猜酒杯 ARPPU {usd(c_h['arppu'])}，单人最高 {usd(mall['船长的酒窖(猜酒杯)']['maxu'])}"],
 ["P2", "预购保留直购主城皮，改成多档（不止一张 $99.99 门票）", f"直购有效（vs 抽奖 {R['pre_x']:.1f} 倍），但 ARPPU 封顶 $100"],
 ["P2", "每日礼包段2 内容别用占位", "段2 付费率 15% vs 段1 24%"]], "wrap sg")}
</section>""")
S.append(f"""<section><h2>附录 · 口径</h2>
<ul><li>服段：万圣 W1 102 服清单（10-19 有 20 服合服，之后 82 实例服；每服每天类指标按 82）；对照周年 96 服；交集 94 服做稳健性。远航赛不算节日收入。</li>
<li>窗口：节日全窗 10-16 08:00 → 11-07 08:00（北京）；S1 10-16~10-26 / S2 10-26~10-31 / S3 10-31~11-07（08:00 分界）；ARPC 周块按放行时刻 10-16 15:46 起 3 整周。</li>
<li>收入 = sum(pay_price)，pay_status=1 且 actual_charge&gt;0。分母 = 该窗该服段全游戏付费人数；模块表用模块自身窗口分母。</li>
<li>节日包 = dev_festival@2d03ca25132 的 100614 累充白名单 + 强制并入，剔除白名单里混入的 74 个非节日包（$3,746），820029 归星光集结；共 {len(gt['pack_module'])} 包。开放扫描 {gt['open_scan_total_skus']:,} 个在售 SKU，无漏圈。</li>
<li>R 级 = dl_user_rlevel_all_info 开始前一天快照 + 累充兜底（≥1500 / 500 / 50）。</li>
<li>完整口径：同目录 口径统一.md。</li></ul></section>""")

CSS = """
:root{--bg:#fcfcfb;--card:#ffffff;--text:#0b0b0b;--muted:#52514e;--grid:#e4e3df;--shade:rgba(42,120,214,.07);--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--big:#fff6e5;--bigb:#eda100;--sm:#eaf2fc;--smb:#2a78d6;--line:#e4e3df;--good:#0f8a5f;--warn:#a86400;--bad:#c4314b;--up:#c8102e;--dn:#0f8a5f}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#1a1a19;--card:#222221;--text:#f0efec;--muted:#c3c2b7;--grid:#3a3936;--shade:rgba(57,135,229,.12);--s1:#3987e5;--s2:#d95926;--s3:#199e70;--big:#2e2716;--bigb:#c98500;--sm:#18263a;--smb:#3987e5;--line:#3a3936;--good:#3ccf95;--warn:#f0a830;--bad:#f06a7f;--up:#ff6b7f;--dn:#3ccf95}}
:root[data-theme="dark"]{--bg:#1a1a19;--card:#222221;--text:#f0efec;--muted:#c3c2b7;--grid:#3a3936;--shade:rgba(57,135,229,.12);--s1:#3987e5;--s2:#d95926;--s3:#199e70;--big:#2e2716;--bigb:#c98500;--sm:#18263a;--smb:#3987e5;--line:#3a3936;--good:#3ccf95;--warn:#f0a830;--bad:#f06a7f;--up:#ff6b7f;--dn:#3ccf95}
body{background:var(--bg);color:var(--text);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;margin:0;padding:16px}
main{max-width:1080px;margin:0 auto}h1{margin:0 0 4px;font-size:24px}h2{font-size:19px;margin:28px 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}h3{font-size:16px;margin:20px 0 8px}
.sub{color:var(--muted);font-size:13px}.big{background:var(--big);border-left:4px solid var(--bigb);padding:10px 14px;margin:10px 0;border-radius:6px}
.small{background:var(--sm);border-left:3px solid var(--smb);padding:8px 12px;margin:8px 0;border-radius:6px;font-size:13px}.note{color:var(--muted);font-size:12px;margin:6px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:12px 0}.kpi{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}
.kpi .k{color:var(--muted);font-size:12px}.kpi .v{font-size:24px;font-weight:600}.kpi .d{font-size:12px;color:var(--muted)}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:13px;display:block;overflow-x:auto}th,td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left;white-space:nowrap}th{color:var(--muted);font-weight:600}
.up{color:var(--up)}.dn{color:var(--dn)}.big .lead{font-weight:700;font-size:15.5px;margin-bottom:6px}table.wrap{display:table;table-layout:fixed}table.wrap td,table.wrap th{white-space:normal;vertical-align:top;line-height:1.5}table.sg th:nth-child(1){width:7%}table.sg th:nth-child(2){width:46%}table.dz th:nth-child(1){width:3%}table.dz th:nth-child(2){width:17%}table.dz th:nth-child(3){width:17%}table.dz th:nth-child(4){width:28%}table.dz th:nth-child(5){width:8%}table.dz th:nth-child(6){width:27%}details.dd{margin:6px 0 14px;border:1px solid var(--line);border-radius:8px;padding:4px 12px;background:var(--card)}details.dd>summary{cursor:pointer;color:var(--muted);font-size:13px;padding:4px 0}details.dd[open]>summary{margin-bottom:6px}.caps{margin:8px 0;display:flex;flex-wrap:wrap;gap:6px}.cap{border:1px solid var(--line);background:var(--card);color:var(--text);border-radius:999px;padding:3px 12px;cursor:pointer;font-size:12px}.cap.on{background:var(--s1);color:#fff;border-color:var(--s1)}
.chart{width:100%;max-width:680px;height:auto;display:block}.ax{font-size:10px;fill:var(--muted)}.legend{font-size:12px;color:var(--muted);margin:4px 0}.lg{margin-right:14px}.lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:middle}
section{margin-bottom:8px}ul{padding-left:20px}"""
JS = "function sw(k,i,b){document.querySelectorAll('.v'+k).forEach((e,j)=>e.style.display=j==i?'block':'none');b.parentNode.querySelectorAll('.cap').forEach(x=>x.classList.remove('on'));b.classList.add('on')}"
# 两层阅读：一眼只看黄框结论 + KPI；图表 / 明细表 / 口径注 / 来源收进「展开详细数据」（用户 11-09）
import re as _re
def fold(h):
    out, i = [], 0
    while True:
        j = h.find('<div class="caps">', i)
        if j < 0: out.append(h[i:]); break
        ends = [x for x in (h.find("<h3>", j), h.find("</section>", j), h.find('<div class="big">', j)) if x >= 0]
        k = min(ends) if ends else len(h)
        out.append(h[i:j] + '<details class="dd"><summary>展开详细数据（图表 / 明细 / 口径）</summary>' + h[j:k] + "</details>"); i = k
    return "".join(out)
S = [fold(x) for x in S]
doc = f'<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 万圣节整体回归</title><style>{CSS}</style></head><body><main>{"".join(S)}</main><script>{JS}</script></body></html>'
open(os.path.join(D, "X3万圣节整体回归_FINAL.html"), "w", encoding="utf-8").write(doc)
json.dump(R, open(os.path.join(D, "rendered.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in R.items()})
