# -*- coding: utf-8 -*-
"""生成 马戏节 vs 深海节 首周(D0-D6) 对比简报 —— 单文件自包含 HTML。"""
import json, os

B = r"C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/e8a77ce2-b352-480f-88f3-6ed3d4e973cd/scratchpad/"
OUTDIR = r"C:\ADHD_agent\KB\产出-数据分析\X3_马戏节_vs_深海节_D0-D2"
OUT = os.path.join(OUTDIR, "马戏节_vs_深海节_首周D0-D6_2026-08-07.html")

R = json.load(open(B + "report_data.json", encoding="utf-8"))
c59, c59h, D, dh, C87 = R["c59"], R["c59h"], R["deepsea"], R["deepsea_half"], R["circus87"]
FAM = R["fam_rows"]
HALF = R["half"]
cp, dp = c59["payers"], D["overall"]["payers"]

C_ARPU = c59["fest_rev"] / cp
D_ARPU = D["overall"]["fest_rev"] / dp
daily_c = c59h["daily"]
daily_d = D["daily"]

# ---------- 通用 SVG 帮手 ----------
S1, S1D = "#2a78d6", "#3987e5"      # 马戏节
S2, S2D = "#eb6834", "#d95926"      # 深海节
GOOD, CRIT = "#0ca30c", "#d03b3b"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def money(v, d=2):
    return f"${v:,.{d}f}"


# ---------- 图1：族级 节日付费玩家ARPU 分组横条 ----------
def chart_family_arpu():
    rows = [r for r in FAM if r["c_arpu"] > 0.001 or r["d_arpu"] > 0.001]
    rows = sorted(rows, key=lambda r: -max(r["c_arpu"], r["d_arpu"]))
    maxv = max(max(r["c_arpu"], r["d_arpu"]) for r in rows)
    rowh, barh, gap, padL, padR, padT = 52, 15, 2, 96, 78, 26
    W, H = 720, padT + rowh * len(rows) + 26
    # 条形只占绘图区的一部分，右侧留出「值标签 + Δ%」两段文字的位置，避免压字
    plotW = W - padL - padR - 62
    p = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="族级节日付费玩家ARPU对比" class="chart">']
    # 网格
    for t in range(0, int(maxv) + 3, 2):
        x = padL + t / maxv * plotW
        if x > padL + plotW + 1:
            break
        p.append(f'<line x1="{x:.1f}" y1="{padT-12}" x2="{x:.1f}" y2="{H-22}" class="grid"/>')
        p.append(f'<text x="{x:.1f}" y="{H-8}" class="tick" text-anchor="middle">${t}</text>')
    for i, r in enumerate(rows):
        y = padT + i * rowh
        cw = r["c_arpu"] / maxv * plotW
        dw = r["d_arpu"] / maxv * plotW
        p.append(f'<text x="{padL-10}" y="{y+barh+1}" class="axlabel" text-anchor="end">{esc(r["fam"])}</text>')
        for k, (val, w, col, nm) in enumerate((
                (r["c_arpu"], cw, "var(--s1)", "马戏节"), (r["d_arpu"], dw, "var(--s2)", "深海节"))):
            yy = y + k * (barh + gap)
            p.append(
                f'<g class="hb"><title>{esc(nm)} · {esc(r["fam"])}\nARPU {money(val)}\n'
                f'付费率 {(r["c_rate"] if k==0 else r["d_rate"]):.2%}\n'
                f'ARPPU {money(r["c_arppu"] if k==0 else r["d_arppu"])}\n'
                f'流水 {money(r["c_rev"] if k==0 else r["d_rev"],0)} · 买家 {r["c_buyers"] if k==0 else r["d_buyers"]}</title>'
                f'<rect x="{padL}" y="{yy}" width="{max(w,2):.1f}" height="{barh}" rx="4" fill="{col}"/>'
                f'<text x="{padL+max(w,2)+7:.1f}" y="{yy+barh-3}" class="vlab">{money(val)}</text></g>')
        chg = (r["c_arpu"] / r["d_arpu"] - 1) if r["d_arpu"] else None
        if chg is not None:
            cls = "up" if chg > 0.05 else ("down" if chg < -0.05 else "flat")
            sym = "▲" if chg > 0.05 else ("▼" if chg < -0.05 else "＝")
            p.append(f'<text x="{W-6}" y="{y+barh+1}" class="chg {cls}" text-anchor="end">{sym} {chg:+.0%}</text>')
        else:
            p.append(f'<text x="{W-6}" y="{y+barh+1}" class="chg down" text-anchor="end">▼ 未开</text>')
        if r["fam"] == "节日周卡":
            p.append(f'<text x="{padL}" y="{y+2*barh+gap+13}" class="tick">'
                     f'马戏周卡排在 W2（D7 起），首周本就为 0 —— 排期差异，不是卖不动</text>')
    p.append('</svg>')
    return "".join(p)


# ---------- 图2：ARPU 差额瀑布 ----------
def chart_delta():
    rows = sorted([r for r in FAM if abs(r["delta"]) > 0.005], key=lambda r: -r["delta"])
    m = max(abs(r["delta"]) for r in rows)
    rowh, barh, padT, padL = 30, 16, 30, 96
    W = 720
    H = padT + rowh * len(rows) + 40
    # 绘图区从 x0 起，给左侧族名 + 负向数值标签留够横向空间
    x0, x1 = 180, 690
    mid = (x0 + x1) / 2
    half = (x1 - x0) / 2
    p = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="族级ARPU差额" class="chart">']
    p.append(f'<line x1="{mid}" y1="{padT-10}" x2="{mid}" y2="{H-32}" class="axis"/>')
    for i, r in enumerate(rows):
        y = padT + i * rowh
        w = abs(r["delta"]) / m * half * 0.86
        pos = r["delta"] > 0
        x = mid if pos else mid - w
        col = GOOD if pos else CRIT
        p.append(f'<text x="{padL-10}" y="{y+barh-3}" class="axlabel" text-anchor="end">{esc(r["fam"])}</text>')
        p.append(f'<g class="hb"><title>{esc(r["fam"])} 对首周节日ARPU的净贡献 {r["delta"]:+.2f} 美元/付费玩家</title>'
                 f'<rect x="{x:.1f}" y="{y}" width="{max(w,2):.1f}" height="{barh}" rx="4" fill="{col}"/></g>')
        lx = x + w + 8 if pos else x - 8
        anc = "start" if pos else "end"
        sym = "▲" if pos else "▼"
        p.append(f'<text x="{lx:.1f}" y="{y+barh-3}" class="vlab {"up" if pos else "down"}" '
                 f'text-anchor="{anc}">{sym} {r["delta"]:+.2f}</text>')
    tot = sum(r["delta"] for r in rows)
    p.append(f'<text x="{mid}" y="{H-10}" class="tick" text-anchor="middle">'
             f'净额 {tot:+.2f} 美元/付费玩家（≈ 打平）</text>')
    p.append('</svg>')
    return "".join(p)


# ---------- 图3：逐日 节日付费玩家ARPU 折线 ----------
def chart_daily():
    cs = [d["fest_rev"] / d["payers"] for d in daily_c]
    ds = [d["fest_rev"] / d["payers"] for d in daily_d]
    W, H = 720, 260
    padL, padR, padT, padB = 46, 16, 22, 40
    pw, ph = W - padL - padR, H - padT - padB
    mx = max(max(cs), max(ds)) * 1.18

    def X(i):
        return padL + i / 6 * pw

    def Y(v):
        return padT + ph - v / mx * ph

    p = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="逐日节日付费玩家ARPU" class="chart">']
    for t in range(0, int(mx) + 5, 5):
        if t > mx:
            break
        p.append(f'<line x1="{padL}" y1="{Y(t):.1f}" x2="{W-padR}" y2="{Y(t):.1f}" class="grid"/>')
        p.append(f'<text x="{padL-8}" y="{Y(t)+4:.1f}" class="tick" text-anchor="end">${t}</text>')
    # 前后半周分隔
    xsplit = (X(3) + X(4)) / 2
    p.append(f'<line x1="{xsplit:.1f}" y1="{padT}" x2="{xsplit:.1f}" y2="{padT+ph}" class="split"/>')
    p.append(f'<text x="{xsplit-6:.1f}" y="{padT+10}" class="tick" text-anchor="end">前半周</text>')
    p.append(f'<text x="{xsplit+6:.1f}" y="{padT+10}" class="tick" text-anchor="start">后半周</text>')
    for i in range(7):
        p.append(f'<text x="{X(i):.1f}" y="{H-20}" class="tick" text-anchor="middle">D{i}</text>')
    for series, col, nm in ((ds, "var(--s2)", "深海节"), (cs, "var(--s1)", "马戏节")):
        d_ = " ".join(("M" if i == 0 else "L") + f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(series))
        p.append(f'<path d="{d_}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>')
    for i in range(7):
        for series, col, nm, raw in ((ds, "var(--s2)", "深海节", daily_d), (cs, "var(--s1)", "马戏节", daily_c)):
            p.append(f'<g class="hb"><title>{nm} D{i}（{raw[i]["d"]}）\n节日付费玩家ARPU {money(series[i])}\n'
                     f'节日流水 {money(raw[i]["fest_rev"],0)} · 付费人数 {raw[i]["payers"]}</title>'
                     f'<circle cx="{X(i):.1f}" cy="{Y(series[i]):.1f}" r="4.5" fill="{col}" '
                     f'stroke="var(--surface)" stroke-width="2"/>'
                     f'<circle cx="{X(i):.1f}" cy="{Y(series[i]):.1f}" r="11" fill="transparent"/></g>')
    p.append(f'<text x="{X(0)+6:.1f}" y="{Y(cs[0])+18:.1f}" class="dlab s1">马戏节</text>')
    p.append(f'<text x="{X(0)+6:.1f}" y="{Y(ds[0])-9:.1f}" class="dlab s2">深海节</text>')
    p.append('</svg>')
    return "".join(p)


# ---------- 表格 ----------
def fam_table():
    tr = []
    for r in FAM:
        if r["c_arpu"] < 0.001 and r["d_arpu"] < 0.001:
            continue
        chg = (r["c_arpu"] / r["d_arpu"] - 1) if r["d_arpu"] else None
        cls = "up" if (chg or 0) > 0.05 else ("down" if (chg or -1) < -0.05 else "flat")
        chgs = f"{chg:+.0%}" if chg is not None else "—"
        wk = " <span class='flagnote'>W2 才开</span>" if r["fam"] == "节日周卡" else ""
        tr.append(
            f"<tr><td class='nm'>{esc(r['fam'])}{wk}</td>"
            f"<td class='n'>{money(r['c_arpu'])}</td><td class='n dim'>{money(r['d_arpu'])}</td>"
            f"<td class='n {cls}'><b>{chgs}</b></td>"
            f"<td class='n'>{r['c_rate']:.2%}</td><td class='n dim'>{r['d_rate']:.2%}</td>"
            f"<td class='n'>{money(r['c_arppu'])}</td><td class='n dim'>{money(r['d_arppu'])}</td>"
            f"<td class='n'>{money(r['c_rev'],0)}</td><td class='n dim'>{money(r['d_rev'],0)}</td></tr>")
    tot_c = sum(r["c_arpu"] for r in FAM)
    tot_d = sum(r["d_arpu"] for r in FAM)
    tr.append(f"<tr class='tot'><td class='nm'>合计（节日大盘）</td>"
              f"<td class='n'>{money(tot_c)}</td><td class='n dim'>{money(tot_d)}</td>"
              f"<td class='n flat'><b>{tot_c/tot_d-1:+.1%}</b></td>"
              f"<td class='n'>{c59['fest_payers']/cp:.2%}</td><td class='n dim'>{D['overall']['fest_payers']/dp:.2%}</td>"
              f"<td class='n'>{money(c59['fest_rev']/c59['fest_payers'])}</td>"
              f"<td class='n dim'>{money(D['overall']['fest_rev']/D['overall']['fest_payers'])}</td>"
              f"<td class='n'>{money(c59['fest_rev'],0)}</td><td class='n dim'>{money(D['overall']['fest_rev'],0)}</td></tr>")
    return "".join(tr)


SUBPAIR = [
    ("开箱线", "开箱豪礼连锁", "转盘连锁"), ("开箱线", "门票锚点", "藏宝图锚点"),
    ("大富翁线", "大富翁成就礼包", "大富翁成就礼包"), ("大富翁线", "许愿池", "许愿池"),
    ("大富翁线", None, "大富翁罗盘连锁"),
    ("通行证线", "巡游通行证", "航海通行证"), ("通行证线", "福箱通行证", "深海通行证"),
]


def sub_table():
    tr = []
    last = None
    for fam, cn, dn in SUBPAIR:
        cv = c59h["subs_week"].get(cn, {"buyers": 0, "rev": 0.0}) if cn else {"buyers": 0, "rev": 0.0}
        dv = D["subs"].get(dn, {"buyers": 0, "rev": 0.0}) if dn else {"buyers": 0, "rev": 0.0}
        ca, da = cv["rev"] / cp, dv["rev"] / dp
        head = f"<td class='fam'>{esc(fam)}</td>" if fam != last else "<td class='fam'></td>"
        last = fam
        tr.append(
            f"<tr>{head}"
            f"<td class='nm'>{esc(cn) if cn else '<span class=miss>（无对应件）</span>'}</td>"
            f"<td class='n'>{money(ca)}</td>"
            f"<td class='n'>{(cv['buyers']/cp):.2%}</td>"
            f"<td class='n'>{money(cv['rev']/cv['buyers']) if cv['buyers'] else '—'}</td>"
            f"<td class='nm dim'>{esc(dn) if dn else '—'}</td>"
            f"<td class='n dim'>{money(da)}</td>"
            f"<td class='n dim'>{(dv['buyers']/dp):.2%}</td>"
            f"<td class='n dim'>{money(dv['rev']/dv['buyers']) if dv['buyers'] else '—'}</td></tr>")
    return "".join(tr)


def half_table():
    tr = []
    for h, lbl, win_c, win_d in (("H1", "前半周 D0–D3", "07-31~08-03", "07-03~07-06"),
                                 ("H2", "后半周 D4–D6", "08-04~08-06", "07-07~07-09")):
        x = HALF[h]
        chg = x["c_total"] / x["d_total"] - 1
        cls = "up" if chg > 0.05 else ("down" if chg < -0.05 else "flat")
        neg = sorted([r for r in x["rows"] if r["delta"] < 0], key=lambda r: r["delta"])[:2]
        note = " · ".join(f"{esc(r['fam'])} {r['delta']:+.2f}" for r in neg)
        tr.append(f"<tr><td class='nm'>{lbl}<div class='sub2'>马 {win_c} ｜ 深 {win_d}</div></td>"
                  f"<td class='n'>{money(x['c_total'])}</td>"
                  f"<td class='n dim'>{money(x['d_total'])}</td>"
                  f"<td class='n {cls}'><b>{chg:+.1%}</b></td>"
                  f"<td class='n sm'>{x['c_payers']:,} / <span class='dim'>{x['d_payers']:,}</span></td>"
                  f"<td class='dim sm'>失血前二：{note}</td></tr>")
    return "".join(tr)


KPI = [
    ("节日付费玩家ARPU", money(C_ARPU), money(D_ARPU), C_ARPU / D_ARPU - 1, "节日流水 ÷ 窗口去重总付费人数", True),
    ("节日渗透率", f"{c59['fest_payers']/cp:.1%}", f"{D['overall']['fest_payers']/dp:.1%}",
     (c59['fest_payers'] / cp) / (D['overall']['fest_payers'] / dp) - 1, "买过节日包的人 ÷ 总付费人数", False),
    ("节日 ARPPU", money(c59['fest_rev'] / c59['fest_payers']), money(D['overall']['fest_rev'] / D['overall']['fest_payers']),
     (c59['fest_rev'] / c59['fest_payers']) / (D['overall']['fest_rev'] / D['overall']['fest_payers']) - 1,
     "节日流水 ÷ 节日买家", False),
    ("总付费率", f"{cp/c59h['dau_uniq']:.2%}", f"{dp/D['dau_uniq']:.2%}",
     (cp / c59h['dau_uniq']) / (dp / D['dau_uniq']) - 1, "总付费人数 ÷ 窗口去重 DAU", False),
    ("节日占总流水", f"{c59['fest_rev']/c59['total_rev']:.1%}", f"{D['overall']['fest_rev']/D['overall']['total_rev']:.1%}",
     (c59['fest_rev'] / c59['total_rev']) / (D['overall']['fest_rev'] / D['overall']['total_rev']) - 1, "节日流水 ÷ 窗口总流水", False),
]


def kpi_cards():
    out = []
    for lab, cv, dv, chg, note, hero in KPI:
        cls = "up" if chg > 0.05 else ("down" if chg < -0.05 else "flat")
        sym = "▲" if chg > 0.05 else ("▼" if chg < -0.05 else "＝")
        out.append(f"<div class='kpi{' hero' if hero else ''}'><div class='klab'>{lab}</div>"
                   f"<div class='kval'>{cv}</div>"
                   f"<div class='kcmp'><span class='kdim'>深海 {dv}</span>"
                   f"<span class='chg {cls}'>{sym} {chg:+.1%}</span></div>"
                   f"<div class='knote'>{note}</div></div>")
    return "".join(out)


SW = c59h["subs_week"]
FAMD = {r["fam"]: r for r in FAM}
ANCHOR_REV = SW.get("门票锚点", {"rev": 0.0})["rev"]
H2_MONO = HALF["H2"]["rows"][[r["fam"] for r in HALF["H2"]["rows"]].index("大富翁线")]["delta"]

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>X3 马戏节 vs 深海节 · 首周 D0–D6 对比</title>
<style>
:root {{
  color-scheme: light;
  --page:#f9f9f7; --surface:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e; --muted:#898781;
  --grid:#e1e0d9; --axis:#c3c2b7; --ring:rgba(11,11,11,.10);
  --s1:{S1}; --s2:{S2}; --good:{GOOD}; --crit:{CRIT}; --goodtx:#006300;
  --warnbg:rgba(250,178,25,.10); --warnbd:rgba(250,178,25,.45);
}}
@media (prefers-color-scheme: dark) {{
  :root:where(:not([data-theme="light"])) {{
    color-scheme: dark;
    --page:#0d0d0d; --surface:#1a1a19; --ink:#fff; --ink2:#c3c2b7; --muted:#898781;
    --grid:#2c2c2a; --axis:#383835; --ring:rgba(255,255,255,.10);
    --s1:{S1D}; --s2:{S2D}; --goodtx:#0ca30c;
  }}
}}
:root[data-theme="dark"] {{
  color-scheme: dark;
  --page:#0d0d0d; --surface:#1a1a19; --ink:#fff; --ink2:#c3c2b7; --muted:#898781;
  --grid:#2c2c2a; --axis:#383835; --ring:rgba(255,255,255,.10);
  --s1:{S1D}; --s2:{S2D}; --goodtx:#0ca30c;
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:var(--page);color:var(--ink);
 font:15px/1.7 system-ui,-apple-system,"Segoe UI","PingFang SC",sans-serif;}}
.wrap{{max-width:1000px;margin:0 auto;padding:34px 22px 80px}}
h1{{font-size:25px;letter-spacing:.2px;margin-bottom:6px}}
h2{{font-size:17px;margin:38px 0 6px;padding-left:11px;border-left:3px solid var(--s1)}}
h3{{font-size:14px;color:var(--ink2);margin:20px 0 8px;font-weight:600}}
.sub{{color:var(--ink2);font-size:13px}}
.meta{{color:var(--muted);font-size:11.5px;border-bottom:1px solid var(--grid);
 padding-bottom:14px;margin-bottom:22px;line-height:1.85}}
.lead{{color:var(--ink2);font-size:13px;margin:0 0 12px}}
.verdict{{background:var(--surface);border:1px solid var(--ring);border-radius:12px;
 padding:18px 20px;margin:18px 0 8px;border-left:4px solid var(--s1)}}
.verdict .vh{{font-size:18px;font-weight:700;margin-bottom:8px;line-height:1.5}}
.verdict p{{font-size:14px;color:var(--ink2);margin-top:8px}}
.verdict b{{color:var(--ink)}}
.kgrid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:12px;margin:16px 0}}
.kpi{{background:var(--surface);border:1px solid var(--ring);border-radius:10px;padding:14px 15px}}
.kpi.hero{{border-color:var(--s1);border-width:1.5px}}
.klab{{font-size:11.5px;color:var(--muted);letter-spacing:.3px}}
.kval{{font-size:26px;font-weight:800;margin:2px 0 1px;letter-spacing:-.5px}}
.kcmp{{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:12px}}
.kdim{{color:var(--muted)}}
.knote{{font-size:10.5px;color:var(--muted);margin-top:7px;padding-top:6px;border-top:1px dashed var(--grid)}}
.card{{background:var(--surface);border:1px solid var(--ring);border-radius:12px;padding:18px 20px;margin:12px 0}}
.legend{{display:flex;gap:18px;font-size:12px;color:var(--ink2);margin-bottom:6px;flex-wrap:wrap}}
.legend i{{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;vertical-align:-1px}}
.chart{{display:block;overflow:visible}}
.chart .grid{{stroke:var(--grid);stroke-width:1}}
.chart .axis{{stroke:var(--axis);stroke-width:1}}
.chart .split{{stroke:var(--axis);stroke-width:1;stroke-dasharray:3 4}}
.chart .tick{{fill:var(--muted);font-size:10.5px;font-variant-numeric:tabular-nums}}
.chart .axlabel{{fill:var(--ink2);font-size:12px}}
.chart .vlab{{fill:var(--ink2);font-size:11.5px;font-variant-numeric:tabular-nums}}
.chart .dlab{{font-size:11.5px;font-weight:700}}
.chart .dlab.s1{{fill:var(--s1)}} .chart .dlab.s2{{fill:var(--s2)}}
.chart .chg{{font-size:12px;font-weight:700;font-variant-numeric:tabular-nums}}
.hb{{cursor:default}} .hb:hover rect,.hb:hover circle{{opacity:.82}}
.up{{color:var(--goodtx);fill:var(--goodtx)}}
.down{{color:var(--crit);fill:var(--crit)}}
.flat{{color:var(--muted);fill:var(--muted)}}
.tblwrap{{overflow-x:auto;border:1px solid var(--ring);border-radius:10px;background:var(--surface)}}
table{{width:100%;border-collapse:collapse;font-size:13px;min-width:640px}}
th{{background:transparent;color:var(--muted);font-size:11px;font-weight:600;text-align:right;
 padding:10px 12px;border-bottom:1px solid var(--grid);white-space:nowrap}}
th.l,td.nm,td.fam{{text-align:left}}
td{{padding:9px 12px;border-bottom:1px solid var(--grid);text-align:right;
 font-variant-numeric:tabular-nums}}
tr:last-child td{{border-bottom:none}}
td.nm{{font-weight:600}} td.fam{{color:var(--muted);font-size:12px}}
td.dim{{color:var(--muted)}} td.sm{{font-size:11.5px}}
tr.tot td{{border-top:2px solid var(--axis);font-weight:700;background:rgba(42,120,214,.05)}}
.miss{{color:var(--crit);font-weight:600}}
.finding{{font-size:13.5px;line-height:1.8;color:var(--ink2);margin:10px 0 4px;
 padding:9px 13px;background:var(--surface);border:1px solid var(--ring);border-radius:8px}}
.finding b{{color:var(--ink)}}
.sub2{{font-size:10.5px;color:var(--muted);font-weight:400;margin-top:2px}}
.flagnote{{font-size:10px;color:var(--muted);border:1px solid var(--grid);border-radius:4px;
 padding:1px 5px;margin-left:5px;font-weight:400;white-space:nowrap}}
a{{color:var(--s1);text-decoration:none;border-bottom:1px solid currentColor}}
a:hover{{opacity:.75}}
h2{{scroll-margin-top:16px}}
.note{{background:var(--warnbg);border:1px solid var(--warnbd);border-radius:9px;
 padding:12px 15px;margin:14px 0;font-size:13px;line-height:1.8}}
.note b{{color:var(--ink)}}
ul{{margin:8px 0 8px 20px;font-size:13.5px;color:var(--ink2)}}
li{{margin:5px 0}} li b{{color:var(--ink)}}
.foot{{color:var(--muted);font-size:11.5px;margin-top:34px;padding-top:14px;border-top:1px solid var(--grid);line-height:1.9}}
</style></head><body><div class="wrap">

<h1>X3 马戏节 vs 深海节 · 首周 D0–D6 对比</h1>
<div class="sub">马戏节 D0 = 2026-07-31 ｜ 深海节 D0 = 2026-07-03 ｜ 均取上线后 7 个完整 UTC 日</div>
<div class="meta">
<b>主口径 = 共同 SRV59 服段</b>（1170–2010，两期都部署过的 D35+ 老服）——两侧服段完全一致，绝对值与比率均可比。
马戏实际铺 87 服（1170–2290），其中 28 个新增服另计，见文末「实际盘子」。<br>
收入 = <code>ods_user_order</code> USD 口径（usd 取 actual_charge，其余取 pay_price）；节日流水 = 各自累充白名单圈定的礼包全集。
生成于 2026-08-07。
</div>

<div class="verdict">
  <div class="vh">🟡 同口径下首周<b>基本打平</b>：节日付费玩家ARPU <b>{money(C_ARPU)}</b> vs 深海 <b>{money(D_ARPU)}</b>（{C_ARPU/D_ARPU-1:+.1%}）</div>
  <p>但结构发生了<b>大挪移</b>：<b><a href="#sec-fam">开箱线</a></b>接管深海的转盘线并放大到 2.6 倍（+{FAMD['开箱线']['delta']:.2f}/人），
  <b>存钱罐</b>加档后 ARPPU 翻倍，两者合力补平了<b><a href="#sec-tbl">通行证线</a></b>（{FAMD['通行证线']['delta']:+.2f}）和
  <b><a href="#sec-conc">大富翁线</a></b>（{FAMD['大富翁线']['delta']:+.2f}）的失血。</p>
  <p>真正的问题在<b><a href="#sec-daily">后半周</a></b>：D0–D3 还领先 {HALF['H1']['c_total']/HALF['H1']['d_total']-1:+.1%}（此处两段各用自身分母，见 §③），D4–D6 掉到 {HALF['H2']['c_total']/HALF['H2']['d_total']-1:+.1%}——
  而这个缺口<b>几乎全部由大富翁线一条造成</b>（{H2_MONO:+.2f}，其余七项<b>合计</b> {(HALF["H2"]["c_total"]-HALF["H2"]["d_total"])-H2_MONO:+.2f}，其中装饰 −0.40 / 拜访 −0.29 / 周卡 −0.28 也是负的，只是量级小）。</p>
</div>

<div class="kgrid">{kpi_cards()}</div>

<div class="note">
⚠️ <b>与每日日报口径的差异，请以本报告为准。</b>日报头条写的是 <b>−10%</b>，那是「马戏 87 服 vs 深海 59 服」的读数；
把马戏也限回共同的 59 服后是 <b>{C_ARPU/D_ARPU-1:+.1%}</b>。差额来自新增的 28 个服（2020–2290，服龄更浅），
它们把节日付费玩家ARPU 稀释了 {(C87['overall']['fest_rev']/C87['overall']['payers'])/C_ARPU-1:.1%}。
<b>两个数都对，但回答的是不同问题</b>：−10% 是「这次实际赚到多少」，{C_ARPU/D_ARPU-1:+.1%} 是「这套设计比深海好还是差」。本报告回答后者。
</div>

<h2 id="sec-fam">① 模块族对比 · 付费玩家ARPU</h2>
<p class="lead">按用户指定口径合族：<b>开箱线</b> = 开箱豪礼连锁 + 门票锚点（对位深海转盘连锁 + 藏宝图锚点）；
<b>大富翁线</b> = 成就礼包 + 许愿池 + 罗盘礼包；<b>通行证线</b> = 两条 BP 合并。族内买家在库里去重，一人买两档只算一人。</p>
<p class="finding">🟡 <b>八个族里 3 升 4 降 1 未开，但升的幅度大过降的</b>：开箱线 +159% 一条就顶回了通行证线 −19% 与大富翁线 −49% 的大半，合计仅差 −0.2%。</p>
<div class="card">
  <div class="legend"><span><i style="background:var(--s1)"></i>马戏节</span><span><i style="background:var(--s2)"></i>深海节</span>
  <span class="kdim">条形长度 = 节日付费玩家ARPU（美元／窗口去重付费玩家）· 悬停看付费率与 ARPPU</span></div>
  {chart_family_arpu()}
</div>

<h3>谁在补血、谁在失血（对首周节日ARPU 的净贡献）</h3>
<p class="finding">🟢 <b>补血 +$4.90 / 失血 −$4.96，净额 −$0.06。</b>补血几乎全靠开箱线一条（+$3.84，占补血额 78%）；失血集中在大富翁线（−$3.05）与通行证线（−$1.65），两条占失血额 95%。</p>
<div class="card">
  <div class="legend"><span><i style="background:{GOOD}"></i>▲ 相对深海净增</span><span><i style="background:{CRIT}"></i>▼ 相对深海净减</span></div>
  {chart_delta()}
</div>

<h2 id="sec-tbl">② 三件套明细（ARPU / 付费率 / ARPPU）</h2>
<p class="lead">付费率 = 该族去重买家 ÷ 窗口去重总付费人数（{cp} / {dp} 人）；ARPU 同分母；ARPPU = 族流水 ÷ 族买家。</p>
<p class="finding">🟡 <b>看「付费率 vs ARPPU 哪一列在动」就能判病因</b>：通行证线 ARPPU 几乎相同、只有付费率掉 → 宽度问题；大富翁线两列同时掉、ARPPU 掉得更狠 → 深度问题；开箱线与存钱罐两列都升或深度大升 → 加档奏效。</p>
<div class="tblwrap"><table>
<thead><tr><th class="l">模块族</th>
<th>马戏 ARPU</th><th>深海 ARPU</th><th>Δ%</th>
<th>马戏付费率</th><th>深海付费率</th>
<th>马戏 ARPPU</th><th>深海 ARPPU</th>
<th>马戏流水</th><th>深海流水</th></tr></thead>
<tbody>{fam_table()}</tbody></table></div>

<h3>族内逐件对位</h3>
<p class="finding">🔴 <b>两个结构性缺件</b>：马戏大富翁线<b>没有</b>对位深海「罗盘连锁」的付费件（深海该件 $1.19/人）；反过来马戏「门票锚点」$2.00/人，而深海同位的「藏宝图锚点」<b>整周 $0</b>。一增一减基本抵消，但缺件是可补的，零收入件是要查的。</p>
<div class="tblwrap"><table>
<thead><tr><th class="l">族</th><th class="l">马戏付费件</th><th>ARPU</th><th>付费率</th><th>ARPPU</th>
<th class="l">深海对位件</th><th>ARPU</th><th>付费率</th><th>ARPPU</th></tr></thead>
<tbody>{sub_table()}</tbody></table></div>

<h2 id="sec-daily">③ 逐日走势与前后半周</h2>
<p class="finding">🔴 <b>马戏是「开局弱、中段强、尾段塌」，深海是「开局爆、之后走平」。</b>D0 马戏 $13.33 vs 深海 $18.21（双 BP 首日没打出深海的量），D1–D4 反超，D5–D6 掉到 $5.38/$6.33 而深海还稳在 $7.99/$8.28 —— <b>缺口全部产生在后半周</b>。</p>
<div class="card">
  <div class="legend"><span><i style="background:var(--s1)"></i>马戏节</span><span><i style="background:var(--s2)"></i>深海节</span>
  <span class="kdim">纵轴 = 当日节日流水 ÷ 当日付费人数</span></div>
  {chart_daily()}
</div>
<p class="lead"><b>⚠️ 本表分母与 §② 不同。</b>这里每行用的是<b>该半周自身</b>的去重付费人数（马戏 {HALF["H1"]["c_payers"]:,} / {HALF["H2"]["c_payers"]:,}，深海 {HALF["H1"]["d_payers"]:,} / {HALF["H2"]["d_payers"]:,}），不是全周的 {cp:,} / {dp:,}。因此<b>前半周 + 后半周 ≠ 全周</b>（{money(HALF["H1"]["c_total"])} + {money(HALF["H2"]["c_total"])} ≠ {money(C_ARPU)}），两段只在各自内部做横向比较。</p>
<div class="tblwrap"><table>
<thead><tr><th class="l">窗口</th><th>马戏节日ARPU</th><th>深海节日ARPU</th><th>Δ%</th><th>付费人数 马/深</th><th class="l">备注</th></tr></thead>
<tbody>{half_table()}</tbody></table></div>

<h2 id="sec-conc">④ 结论与建议</h2>
<ul>
<li><b>开箱线是本期最成功的改造</b>：付费率 {FAMD['开箱线']['c_rate']:.2%} vs 深海 {FAMD['开箱线']['d_rate']:.2%}，
ARPPU {money(FAMD['开箱线']['c_arppu'])} vs {money(FAMD['开箱线']['d_arppu'])}，
<b>宽度和深度同时上涨</b>。其中门票锚点从深海同位的<b>全程 $0 变成 ${ANCHOR_REV:,.0f}</b> —— 这是从零激活的一条新增变现线，建议沉淀为常规配方。</li>
<li><b>大富翁线是唯一需要立刻处理的失血点</b>：ARPU {money(FAMD['大富翁线']['c_arpu'])} vs {money(FAMD['大富翁线']['d_arpu'])}（−49%），
且后半周独自吃掉全部缺口。两个具体原因：①<b>少配了一个付费件</b>——深海有「大富翁罗盘连锁」贡献 {money(D['subs']['大富翁罗盘连锁']['rev']/dp)}/人，马戏无对应件；
②<b>成就礼包深档卖不动</b>——ARPPU {money(c59h['subs_week']['大富翁成就礼包']['rev']/c59h['subs_week']['大富翁成就礼包']['buyers'])} vs 深海 {money(D['subs']['大富翁成就礼包']['rev']/D['subs']['大富翁成就礼包']['buyers'])}，
人来了（付费率仅小幅落后）但只买浅档。与运营 D3/D6 现场判断一致：<b>纪念卡没被玩家认知成核心投放点，深档缺承接物</b>。</li>
<li><b>通行证线是渗透率问题，不是定价问题</b>：ARPPU 两侧几乎相同（{money(FAMD['通行证线']['c_arppu'])} vs {money(FAMD['通行证线']['d_arppu'])}），
差距全在付费率（{FAMD['通行证线']['c_rate']:.2%} vs {FAMD['通行证线']['d_rate']:.2%}）。
两条 BP 的档位结构没问题，是<b>买的人少了</b>——查入口曝光 / 首日引导，而不是调价。</li>
<li><b>存钱罐加档验证成功</b>：付费率反而降了（{FAMD['存钱罐']['c_rate']:.2%} vs {FAMD['存钱罐']['d_rate']:.2%}），
但 ARPPU 从 {money(FAMD['存钱罐']['d_arppu'])} 涨到 {money(FAMD['存钱罐']['c_arppu'])}，净 ARPU +43%。<b>少人买、买更深</b>的加档路线成立。</li>
<li><b>节日周卡首周为 0 是排期选择</b>（马戏排在 W2 / D7 起），深海首周有 {money(D['families']['节日周卡']['rev']/dp)}/人。不是失败，但记账时要扣掉这 −$0.17 再看净差。</li>
</ul>

<h2 id="sec-real">⑤ 实际盘子（马戏 87 服，非对比口径）</h2>
<p class="lead">上面全部用共同 59 服做历史数据对比。马戏本期实际部署 87 服，真实产出如下——这组数只跟自己比，不与深海做历史数据对比。</p>
<p class="finding">🟡 <b>87 服比 59 服子集低 9.4%，是服段稀释不是设计退步</b>：新增的 28 个服（2020–2290）服龄更浅，把节日付费玩家ARPU 从 $23.65 拉到 $21.42。</p>
<div class="tblwrap"><table>
<thead><tr><th class="l">口径</th><th>付费人数</th><th>总流水</th><th>节日流水</th><th>节日付费玩家ARPU</th><th>节日占比</th></tr></thead>
<tbody>
<tr><td class="nm">马戏 · 87 服（实际）</td><td class="n">{C87['overall']['payers']:,}</td>
<td class="n">{money(C87['overall']['total_rev'],0)}</td><td class="n">{money(C87['overall']['fest_rev'],0)}</td>
<td class="n">{money(C87['overall']['fest_rev']/C87['overall']['payers'])}</td>
<td class="n">{C87['overall']['fest_rev']/C87['overall']['total_rev']:.1%}</td></tr>
<tr><td class="nm">马戏 · 59 服子集（对比用）</td><td class="n">{cp:,}</td>
<td class="n">{money(c59['total_rev'],0)}</td><td class="n">{money(c59['fest_rev'],0)}</td>
<td class="n">{money(C_ARPU)}</td><td class="n">{c59['fest_rev']/c59['total_rev']:.1%}</td></tr>
<tr><td class="nm dim">深海 · 59 服</td><td class="n dim">{dp:,}</td>
<td class="n dim">{money(D['overall']['total_rev'],0)}</td><td class="n dim">{money(D['overall']['fest_rev'],0)}</td>
<td class="n dim">{money(D_ARPU)}</td><td class="n dim">{D['overall']['fest_rev']/D['overall']['total_rev']:.1%}</td></tr>
</tbody></table></div>
<p class="lead" style="margin-top:10px">相对上线前 7 日基线，马戏 59 服总流水 <b class="up">{c59['total_rev']/c59h['baseline_agg']['total_rev']-1:+.1%}</b>
（基线 07-24~07-30，双节全关的干净空窗）。深海的同口径拉升不可用——它的上线前 7 日正好是世界杯 D0–D6，基线被抬高，算出来是 {D['overall']['total_rev']/D['baseline_agg']['total_rev']-1:+.1%}，无意义。</p>

<div class="note">
<b>解读边界（三条）。</b>
① 深海节首周全程与<b>世界杯并行</b>（世界杯 06-26～07-20），马戏首周无并行节日 —— 所以「总流水 / 综合ARPU / 相对基线拉升」三个指标两期<b>不可直接做历史数据对比</b>，
本报告的结论只建立在<b>节日白名单口径</b>（各自累充白名单圈定的礼包全集）之上。<br>
② 付费率均以<b>付费玩家</b>为基底（不是活跃），跨期可比；n&lt;30 的小模块（拜访 15/21 人、装饰 17/29 人）波动大，只看方向不看幅度。<br>
③ 本报告是首周切片，<b>不是节日收官回归</b>。马戏 W2（扭蛋机 / 拓荒者之城 / 星光巡演 / 周卡 / 寻宝线）D7 才开，全貌须等 D13 收官后重跑。
</div>

<div class="foot">
数据源：Datain <code>TRINO_HF · v1090.ods_user_order / ods_user_login</code>。收入 USD 口径 = usd 取 <code>actual_charge</code>，其余取 <code>pay_price</code>（TOKEN 的 actual_charge 是 USD×100，不可直接汇总）。<br>
UTC 日切（北京 created_at − 8h），两节日均 UTC 00:00 开场，D0 对齐。窗口时间上界：马戏 &lt; 2026-08-14 08:00、深海 &lt; 2026-07-17 08:00（北京），用于隔离跨节日复用包（许愿池 1002001 / 周卡 2026101-104）。<br>
口径与可复现参数见同目录 <code>数据口径统一.md</code> 与 <code>input_data_首周.json</code>。
</div>
</div></body></html>
"""

os.makedirs(OUTDIR, exist_ok=True)
tmp = OUT + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    f.write(HTML)
os.replace(tmp, OUT)
print("written", OUT, len(HTML))
